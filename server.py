"""DealFlow HTTP server and JSON API (Python standard library only)."""

from __future__ import annotations

import json
import mimetypes
import os
import threading
import uuid
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from data.companies import get_initial_companies
from engine.analytics import get_timeframe_analytics, merge_similar_matches
from engine.benchmarks import run_benchmarks
from engine.chatbot import MODE_INFO, get_mode_suggestions, respond_to_chat
from engine.intake import parse_plain_language
from engine.matcher import find_matches
from engine.trust import compute_trust_score

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

BUSINESS_MODEL = {
    "pricing_tiers": [
        {
            "name": "Starter (Free)",
            "price": "₹0 / month",
            "target": "First-time buyers & SMEs",
            "features": [
                "Plain-language need & capacity intake",
                "Verified company profile + Trust Score breakdown",
                "Unlimited qualified search & hard-requirement filtering",
                "Up to 5 connection introductions per month",
            ],
        },
        {
            "name": "Growth Pro",
            "price": "₹2,499 / month",
            "target": "Active suppliers, contract manufacturers & growing buyers",
            "features": [
                "Unlimited connection requests & priority capacity alerts",
                "Two-way complementary opportunity radar",
                "Deal Room workspace (samples, quotes, PO milestones)",
                "Verified GST/FSSAI/ISO document badge boosting Trust Score",
            ],
        },
        {
            "name": "Enterprise & Cluster",
            "price": "₹9,999 / month",
            "target": "Mid-market plants, distributors & multi-site groups",
            "features": [
                "Multi-plant capacity calendar & automated reorder triggers",
                "Dedicated buyer-supplier onboarding & compliance audit",
                "Custom ERP / procurement webhook export",
                "Regional category exclusivity analytics",
            ],
        },
    ],
    "who_pays": (
        "Freemium two-sided model: Posting needs, verifying hard requirements, and browsing matches "
        "is 100% free for buyers so demand stays dense. Suppliers, contract manufacturers, and high-volume "
        "procurement teams upgrade to Growth Pro for unlimited outbound introductions, verified trust badges, "
        "priority alerts when spare capacity matches new demand, and structured Deal Rooms."
    ),
    "first_500_gtm": [
        "1. Industrial Cluster Anchoring: Onboard 150 SMEs in 3 dense belts (Pithampur/Indore–Bhopal food & packaging, Vadodara–Ahmedabad films/solar, Pune–Nagpur SaaS/FMCG) via local chambers & DIC associations.",
        "2. Invite-Your-Counterparty Loop: Every connection request to an off-platform vendor generates a pre-filled Match Rationale link showing why they matched—converting 30%+ of invited suppliers into verified profiles.",
        "3. Zero-Form Plain-Language Onboarding: Business owners paste a 2-sentence WhatsApp/email requirement and get qualified matches in under 45 seconds without filling long directory forms.",
    ],
    "retention_hooks": [
        "Deal Room & Sample Tracking: Move seamlessly from intro -> sample batch -> quote comparison -> contract active.",
        "Capacity & Reorder Calendar: Automatic monthly reminders for recurring orders (e.g., 20,000 pouches/month) and idle line alerts.",
        "Verified Trade Reviews: Completed deliveries earn verified reviews that raise a company's public Trust Score and search rank.",
    ],
}


class DealFlowStore:
    """Thread-safe in-memory state for the DealFlow demo."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self.companies: list[dict[str, Any]] = get_initial_companies()
            self.active_company_id: str = "c001"  # Sharma Foods
            self.requests: list[dict[str, Any]] = [
                {
                    "id": "req_seed_1",
                    "from_company_id": "c015",
                    "from_company_name": "Betwa Bites D2C",
                    "from_city": "Bhopal, Madhya Pradesh",
                    "to_company_id": "c001",
                    "to_company_name": "Sharma Foods",
                    "to_city": "Bhopal, Madhya Pradesh",
                    "direction": "needs_your_offer",
                    "match_score": 93,
                    "matched_summary": "Your Offer: Contract manufacturing of namkeen and snacks ↔ Their Need: Namkeen contract manufacturing partner",
                    "passed_requirements": [
                        "Delivery Region: Madhya Pradesh",
                        "Certifications: FSSAI verified",
                        "MOQ: 500 kg ≤ 1,500 kg/month",
                    ],
                    "why_matched": (
                        "Betwa Bites D2C needs 1,500 kg/month of FSSAI-compliant fried namkeen in Bhopal, "
                        "fitting well within Sharma Foods' 8,000 kg/month spare line capacity."
                    ),
                    "message": (
                        "Hello Sharma Foods team,\n\nWe are Betwa Bites D2C in Bhopal. DealFlow matched us because "
                        "we need 1.5 tonnes/month of FSSAI-compliant fried namkeen manufacturing and you have spare "
                        "line capacity nearby. Could we schedule a tasting batch?\n\nBest regards,\nBetwa Bites D2C"
                    ),
                    "status": "pending",
                    "reply_note": "",
                    "created_at": "2026-12-11T14:20:00",
                }
            ]
            self.deals: list[dict[str, Any]] = [
                {
                    "id": "deal_seed_1",
                    "company_a_id": "c001",
                    "company_a_name": "Sharma Foods",
                    "company_b_id": "c005",
                    "company_b_name": "Vindhya Logistics",
                    "title": "Central India Part-Truckload Snack Dispatch",
                    "category": "Logistics & Freight",
                    "stage": "Active Contract",
                    "monthly_value_inr": 42000,
                    "next_milestone": "Monthly dispatch schedule & POD review (15 Dec)",
                    "reorder_cycle": "Monthly",
                    "updated_at": "2026-12-10T10:15:00",
                }
            ]

    def _by_id(self, cid: str) -> dict[str, Any] | None:
        for c in self.companies:
            if c["id"] == cid:
                return c
        return None

    def get_bootstrap(self) -> dict[str, Any]:
        with self._lock:
            active = self._by_id(self.active_company_id) or self.companies[0]
            enriched_companies = []
            for c in self.companies:
                cc = dict(c)
                cc["trust"] = compute_trust_score(c)
                enriched_companies.append(cc)

            match_res = find_matches(active, self.companies, filters={"direction": "all"})

            sent_reqs = [r for r in self.requests if r["from_company_id"] == active["id"]]
            recv_reqs = [r for r in self.requests if r["to_company_id"] == active["id"]]
            active_deals = [
                d
                for d in self.deals
                if d["company_a_id"] == active["id"] or d["company_b_id"] == active["id"]
            ]

            industries = sorted({c["industry"] for c in self.companies})
            states = sorted({c["state"] for c in self.companies})
            sizes = sorted({c.get("size_tier", "") for c in self.companies if c.get("size_tier")})
            certs = sorted({cert for c in self.companies for cert in c.get("certifications", [])})

            return {
                "active_company": {**active, "trust": compute_trust_score(active)},
                "companies": enriched_companies,
                "initial_matches": match_res,
                "mode_info": MODE_INFO,
                "mode_suggestions": get_mode_suggestions(active, "all", match_res),
                "analytics": {
                    "week": get_timeframe_analytics(active, active_deals, "week"),
                    "month": get_timeframe_analytics(active, active_deals, "month"),
                    "year": get_timeframe_analytics(active, active_deals, "year"),
                },
                "requests": {
                    "sent": sent_reqs,
                    "received": recv_reqs,
                    "all": list(self.requests),
                },
                "deals": active_deals,
                "filter_options": {
                    "industries": industries,
                    "states": states,
                    "sizes": sizes,
                    "certifications": certs,
                },
                "business_model": BUSINESS_MODEL,
            }

    def switch_active_company(self, company_id: str) -> dict[str, Any]:
        with self._lock:
            if not self._by_id(company_id):
                raise ValueError(f"Unknown company id: {company_id}")
            self.active_company_id = company_id
        return self.get_bootstrap()

    def update_active_company(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            active = self._by_id(self.active_company_id)
            if not active:
                raise ValueError("Active company not found")
            for field in ("name", "industry", "city", "state", "summary"):
                if field in payload and payload[field] is not None:
                    active[field] = str(payload[field]).strip()
            if "employees" in payload and payload["employees"] is not None:
                emp = int(payload["employees"])
                active["employees"] = emp
                active["size_tier"] = (
                    "Micro (1-19)" if emp < 20 else "Small (20-99)" if emp < 100 else "Medium (100-249)" if emp < 250 else "Mid-Market (250+)"
                )
            if "years_active" in payload and payload["years_active"] is not None:
                active["years_active"] = int(payload["years_active"])
            if "certifications" in payload and isinstance(payload["certifications"], list):
                active["certifications"] = [str(x).strip() for x in payload["certifications"] if str(x).strip()]
            if "roles" in payload and isinstance(payload["roles"], list):
                active["roles"] = [str(x).strip() for x in payload["roles"] if str(x).strip()]
            if "needs" in payload and isinstance(payload["needs"], list):
                active["needs"] = payload["needs"]
            if "offers" in payload and isinstance(payload["offers"], list):
                active["offers"] = payload["offers"]
        return self.get_bootstrap()

    def run_match_search(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            active = self._by_id(self.active_company_id) or self.companies[0]
            override_need = payload.get("need")
            override_offer = payload.get("offer")
            filters = payload.get("filters") or {}
            include_company_needs = payload.get("include_company_needs", True)
            return find_matches(
                active,
                self.companies,
                override_need=override_need,
                override_offer=override_offer,
                filters=filters,
                include_company_needs=include_company_needs,
            )

    def create_request(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            active = self._by_id(self.active_company_id) or self.companies[0]
            to_id = payload.get("to_company_id")
            target = self._by_id(to_id)
            if not target:
                raise ValueError("Target company not found")

            req = {
                "id": f"req_{uuid.uuid4().hex[:8]}",
                "from_company_id": active["id"],
                "from_company_name": active["name"],
                "from_city": f"{active['city']}, {active['state']}",
                "to_company_id": target["id"],
                "to_company_name": target["name"],
                "to_city": f"{target['city']}, {target['state']}",
                "direction": payload.get("direction", "fulfills_need"),
                "match_score": int(payload.get("match_score", 90)),
                "matched_summary": payload.get("matched_summary", ""),
                "passed_requirements": payload.get("passed_requirements", []),
                "why_matched": payload.get("why_matched", ""),
                "message": payload.get("message", "").strip(),
                "status": "pending",
                "reply_note": "",
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
            self.requests.insert(0, req)
            return {"request": req, "bootstrap": self.get_bootstrap()}

    def respond_request(self, req_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            req = next((r for r in self.requests if r["id"] == req_id), None)
            if not req:
                raise ValueError("Connection request not found")
            action = payload.get("action", "accept")
            reply = (payload.get("reply_note") or "").strip()
            req["reply_note"] = reply
            if action == "accept":
                req["status"] = "accepted"
                # Create a Deal Room entry if not already present for this request
                existing = next((d for d in self.deals if d.get("source_request_id") == req_id), None)
                if not existing:
                    self.deals.insert(
                        0,
                        {
                            "id": f"deal_{uuid.uuid4().hex[:8]}",
                            "source_request_id": req_id,
                            "company_a_id": req["from_company_id"],
                            "company_a_name": req["from_company_name"],
                            "company_b_id": req["to_company_id"],
                            "company_b_name": req["to_company_name"],
                            "title": req.get("matched_summary") or f"{req['from_company_name']} ↔ {req['to_company_name']}",
                            "category": "Matched Partnership",
                            "stage": "Sample & Quote",
                            "monthly_value_inr": 65000,
                            "next_milestone": "Share spec sheet & sample dispatch date",
                            "reorder_cycle": "Monthly",
                            "updated_at": datetime.now().isoformat(timespec="seconds"),
                        },
                    )
            elif action == "decline":
                req["status"] = "declined"
            return {"request": req, "bootstrap": self.get_bootstrap()}

    def update_deal_stage(self, deal_id: str, stage: str, milestone: str | None = None) -> dict[str, Any]:
        with self._lock:
            deal = next((d for d in self.deals if d["id"] == deal_id), None)
            if not deal:
                raise ValueError("Deal not found")
            deal["stage"] = stage
            if milestone is not None:
                deal["next_milestone"] = milestone
            deal["updated_at"] = datetime.now().isoformat(timespec="seconds")
            return {"deal": deal, "bootstrap": self.get_bootstrap()}


STORE = DealFlowStore()


class DealFlowHandler(BaseHTTPRequestHandler):
    """Serve static frontend assets and DealFlow JSON API endpoints."""

    def log_message(self, format: str, *args: Any) -> None:
        return  # Keep stdout clean

    def _send_json(self, data: Any, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/bootstrap":
            self._send_json(STORE.get_bootstrap())
            return
        if path == "/api/benchmarks":
            with STORE._lock:
                comps = list(STORE.companies)
            self._send_json(run_benchmarks(comps))
            return
        if path == "/api/analytics":
            qs = parse_qs(parsed.query)
            tf = (qs.get("timeframe") or ["month"])[0]
            with STORE._lock:
                active = STORE._by_id(STORE.active_company_id) or STORE.companies[0]
                active_deals = [
                    d for d in STORE.deals if d["company_a_id"] == active["id"] or d["company_b_id"] == active["id"]
                ]
            self._send_json(get_timeframe_analytics(active, active_deals, tf))
            return

        # Serve static files
        rel = "index.html" if path == "/" else path.lstrip("/")
        target = (STATIC_DIR / rel).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            target = STATIC_DIR / "index.html"

        mime, _ = mimetypes.guess_type(str(target))
        content = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            payload = self._read_json()
            if path == "/api/intake/parse":
                self._send_json(parse_plain_language(payload.get("text", "")))
            elif path == "/api/chat":
                with STORE._lock:
                    active = STORE._by_id(STORE.active_company_id) or STORE.companies[0]
                    comps = list(STORE.companies)
                self._send_json(
                    respond_to_chat(
                        payload.get("message", ""),
                        active,
                        comps,
                        mode=payload.get("mode", "all"),
                    )
                )
            elif path == "/api/chat/suggestions":
                with STORE._lock:
                    active = STORE._by_id(STORE.active_company_id) or STORE.companies[0]
                    comps = list(STORE.companies)
                mode = payload.get("mode", "all")
                direction = MODE_INFO.get(mode, MODE_INFO["all"])["direction"]
                mres = find_matches(active, comps, filters={"direction": direction})
                self._send_json(
                    {
                        "suggestions": get_mode_suggestions(active, mode, mres),
                        "matches": mres,
                    }
                )
            elif path == "/api/matches":
                self._send_json(STORE.run_match_search(payload))
            elif path == "/api/merge-similar":
                with STORE._lock:
                    active = STORE._by_id(STORE.active_company_id) or STORE.companies[0]
                    comps = list(STORE.companies)
                matches = payload.get("matches")
                if matches is None:
                    matches = find_matches(active, comps, filters=payload.get("filters") or {}).get("qualified_matches", [])
                self._send_json(merge_similar_matches(matches, comps))
            elif path == "/api/company/switch":
                self._send_json(STORE.switch_active_company(payload.get("company_id", "c001")))
            elif path == "/api/company/update":
                self._send_json(STORE.update_active_company(payload))
            elif path == "/api/requests":
                self._send_json(STORE.create_request(payload), status=201)
            elif path.startswith("/api/requests/") and path.endswith("/respond"):
                req_id = path.split("/")[3]
                self._send_json(STORE.respond_request(req_id, payload))
            elif path.startswith("/api/deals/") and path.endswith("/stage"):
                deal_id = path.split("/")[3]
                self._send_json(
                    STORE.update_deal_stage(
                        deal_id,
                        payload.get("stage", "Sample & Quote"),
                        payload.get("next_milestone"),
                    )
                )
            elif path == "/api/demo/reset":
                STORE.reset()
                self._send_json(STORE.get_bootstrap())
            else:
                self._send_json({"error": "Not found"}, status=404)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=400)
        except Exception as exc:
            self._send_json({"error": f"Server error: {exc}"}, status=500)


def run_server(host: str = "127.0.0.1", port: int = 8080) -> None:
    httpd = ThreadingHTTPServer((host, port), DealFlowHandler)
    print(f"DealFlow server running at http://{host}:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    run_server(port=port)
