"""Mode-aware DealFlow AI Suggestion Chatbot backed by the live matching & intake engines."""

from __future__ import annotations

from typing import Any

from engine.intake import parse_plain_language
from engine.matcher import find_matches
from engine.trust import compute_trust_score

MODE_INFO: dict[str, dict[str, str]] = {
    "all": {
        "label": "Balanced Mode",
        "direction": "all",
        "subtitle": "Showing suppliers for your needs, buyers for your spare capacity, and two-way fits.",
    },
    "buyer": {
        "label": "Buyer Mode",
        "direction": "suppliers",
        "subtitle": "Sourcing qualified suppliers that pass 100% of delivery, certification, and MOQ rules.",
    },
    "seller": {
        "label": "Seller Mode",
        "direction": "buyers",
        "subtitle": "Monetizing your products & spare line capacity by matching verified buyers.",
    },
    "collaborator": {
        "label": "Collaborator Mode",
        "direction": "two_way",
        "subtitle": "Finding mutual two-way partnerships, co-packing allies, and distribution synergies.",
    },
}


def get_mode_suggestions(
    active_company: dict[str, Any],
    mode: str,
    match_result: dict[str, Any],
) -> dict[str, Any]:
    """Generate proactive chatbot greeting, tip, and clickable suggestion chips for the active mode."""
    m_key = mode if mode in MODE_INFO else "all"
    qual = match_result.get("qualified_matches", [])
    excl = match_result.get("excluded_candidates", [])
    suppliers = [x for x in qual if x["match_direction"] in ("fulfills_need", "two_way")]
    buyers = [x for x in qual if x["match_direction"] in ("needs_your_offer", "two_way")]

    if m_key == "buyer":
        top = suppliers[0] if suppliers else (qual[0] if qual else None)
        tip = (
            f"In Buyer Mode for {active_company['name']}: {len(suppliers)} qualified supplier(s) passed every hard rule"
            + (f", led by {top['company_name']} ({top['match_score']}%)." if top else ".")
        )
        chips = [
            f"Why is {top['company_name']} ranked #1?" if top else "Show top supplier matches",
            f"Why were {len(excl)} suppliers excluded?",
            "Find 20,000 food-safe printed pouches in Madhya Pradesh",
            f"Draft an intro to {top['company_name']}" if top else "Draft supplier intro",
        ]
    elif m_key == "seller":
        top_b = buyers[0] if buyers else (qual[0] if qual else None)
        tip = (
            f"In Seller Mode for {active_company['name']}: {len(buyers)} verified buyer(s) match your spare capacity"
            + (f", starting with {top_b['company_name']} ({top_b['match_score']}%)." if top_b else ".")
        )
        chips = [
            "Who needs my spare production capacity?",
            f"Draft an outreach pitch to {top_b['company_name']}" if top_b else "Draft capacity pitch",
            "How can we improve our Trust Score?",
            "Switch to Collaborator Mode",
        ]
    elif m_key == "collaborator":
        tip = (
            f"In Collaborator Mode: DealFlow highlights two-way mutual fits and complementary partnerships "
            f"(like D2C brands needing co-packing + offering retail reach)."
        )
        chips = [
            "Find complementary & co-packing partners",
            "Who needs my spare capacity AND offers distribution?",
            "Switch to Buyer Mode",
            "Explain our Trust Score breakdown",
        ]
    else:
        top_s = suppliers[0] if suppliers else None
        top_b = buyers[0] if buyers else None
        tip = (
            f"Balanced Mode active for {active_company['name']}: "
            f"{len(suppliers)} supplier fit(s) and {len(buyers)} capacity buyer(s) ready."
        )
        chips = [
            f"Why is {top_s['company_name']} #1?" if top_s else "Show my top matches",
            f"Why were {len(excl)} companies excluded?" if excl else "Check hard requirements",
            f"Who needs my capacity? ({top_b['company_name']})" if top_b else "Who needs my capacity?",
            "We need 15,000 food-grade pouches in Maharashtra",
        ]

    return {
        "mode": m_key,
        "mode_label": MODE_INFO[m_key]["label"],
        "proactive_tip": tip,
        "chips": chips,
    }


def respond_to_chat(
    message: str,
    active_company: dict[str, Any],
    all_companies: list[dict[str, Any]],
    mode: str = "all",
) -> dict[str, Any]:
    """Handle natural-language queries and plain-language requests inside the DealFlow suggestion chatbot."""
    raw = (message or "").strip()
    low = raw.lower()
    m_key = mode if mode in MODE_INFO else "all"
    direction_filter = MODE_INFO[m_key]["direction"]

    # Mode switching commands
    for candidate_mode in ("buyer", "seller", "collaborator", "all"):
        if f"switch to {candidate_mode}" in low or (f"{candidate_mode} mode" in low and len(low.split()) <= 5):
            base_res = find_matches(active_company, all_companies, filters={"direction": MODE_INFO[candidate_mode]["direction"]})
            sugg = get_mode_suggestions(active_company, candidate_mode, base_res)
            return {
                "reply": f"Switched to **{MODE_INFO[candidate_mode]['label']}**. {sugg['proactive_tip']}",
                "switch_mode": candidate_mode,
                "matches": _summarize_matches(base_res["qualified_matches"][:3]),
                "suggested_actions": [
                    {"label": "View Matching List", "action": "navigate", "target": "matches"},
                ],
                "followup_chips": sugg["chips"],
            }

    # Run baseline match for current company & mode
    base_res = find_matches(active_company, all_companies, filters={"direction": direction_filter})
    all_res = find_matches(active_company, all_companies, filters={"direction": "all"})

    # 1. Excluded companies explanation
    if any(w in low for w in ["exclude", "excluded", "coastal", "fail", "failed", "rejected", "missing"]):
        excl = all_res["excluded_candidates"]
        if not excl:
            return {
                "reply": f"No candidates were excluded on hard requirements for {active_company['name']}'s current profile.",
                "matches": [],
                "suggested_actions": [{"label": "Open Find Matches", "action": "navigate", "target": "matches"}],
                "followup_chips": ["Show top matches", "Switch to Buyer Mode"],
            }
        lines = [
            f"**{len(excl)} candidate(s)** matched the capability category but were **strictly excluded** before ranking because they failed hard rules:"
        ]
        for ex in excl[:4]:
            reasons = "; ".join(f"{fc['rule']} ({fc['detail']})" for fc in ex["failed_checks"])
            lines.append(f"• **{ex['company_name']}** ({ex['city']}, {ex['state']}): {reasons}")
        return {
            "reply": "\n".join(lines),
            "matches": [],
            "suggested_actions": [
                {"label": "Inspect All Excluded Companies", "action": "show_excluded"},
            ],
            "followup_chips": [
                "Why is #1 ranked first?",
                "Who needs my spare capacity?",
                "Switch to Seller Mode",
            ],
        }

    # 2. Capacity buyers / Seller pitch
    if any(w in low for w in ["capacity", "who needs", "buyer", "sell", "contract mfg", "contract manufacturing", "pitch"]):
        buyer_res = find_matches(active_company, all_companies, filters={"direction": "buyers"})
        buyers = buyer_res["qualified_matches"]
        if not buyers:
            return {
                "reply": f"No qualified buyers matched {active_company['name']}'s listed offers yet. You can add or update your spare capacity under **My Company**.",
                "matches": [],
                "suggested_actions": [{"label": "Edit My Company Offers", "action": "navigate", "target": "company"}],
                "followup_chips": ["Switch to Buyer Mode", "What is our Trust Score?"],
            }
        top_b = buyers[0]
        lines = [f"Found **{len(buyers)} qualified buyer(s)** that pass every hard requirement for {active_company['name']}'s offers:"]
        for b in buyers[:3]:
            lines.append(f"• **#{b['rank']} {b['company_name']}** ({b['city']}, {b['state']}) — **{b['match_score']}%**: {b['fit_reasons'][0]}")
        return {
            "reply": "\n".join(lines),
            "matches": _summarize_matches(buyers[:3]),
            "suggested_actions": [
                {"label": f"Draft Intro to {top_b['company_name']}", "action": "connect", "company_id": top_b["company_id"]},
                {"label": "Open Seller Matches", "action": "filter_direction", "direction": "buyers"},
            ],
            "followup_chips": [
                f"Why is {top_b['company_name']} a good fit?",
                "Why were some companies excluded?",
                "Switch to Collaborator Mode",
            ],
        }

    # 3. Collaborator / Complementary partners
    if any(w in low for w in ["collaborat", "complement", "co-pack", "partner", "two-way", "two way", "mutual"]):
        qual = all_res["qualified_matches"]
        two_way = [m for m in qual if m["match_direction"] == "two_way"]
        complementary = two_way or [m for m in qual if m["score_breakdown"].get("two_way_bonus", 0) > 0] or qual[:3]
        lines = [f"Top **collaborator & complementary opportunities** for {active_company['name']}:"]
        for m in complementary[:3]:
            lines.append(f"• **{m['company_name']}** ({m['city']}) — **{m['match_score']}%**: {m['fit_reasons'][0]}")
        top_c = complementary[0] if complementary else None
        actions = [{"label": "View in Collaborator Mode", "action": "switch_mode", "mode": "collaborator"}]
        if top_c:
            actions.insert(0, {"label": f"Connect with {top_c['company_name']}", "action": "connect", "company_id": top_c["company_id"]})
        return {
            "reply": "\n".join(lines),
            "matches": _summarize_matches(complementary[:3]),
            "suggested_actions": actions,
            "followup_chips": ["Who needs my spare capacity?", "Why is #1 ranked first?"],
        }

    # 4. Draft intro request
    if any(w in low for w in ["draft", "intro", "connect", "message"]):
        qual = base_res["qualified_matches"] or all_res["qualified_matches"]
        # Check if user named a specific company
        target = next((m for m in qual if m["company_name"].lower() in low), None) or (qual[0] if qual else None)
        if target:
            return {
                "reply": (
                    f"I've prepared an editable introduction to **{target['company_name']}** ({target['match_score']}% match), "
                    f"attaching all passed requirement checks so they immediately see why DealFlow matched you."
                ),
                "matches": _summarize_matches([target]),
                "suggested_actions": [
                    {"label": f"Open Editable Intro to {target['company_name']}", "action": "connect", "company_id": target["company_id"]},
                ],
                "followup_chips": ["Show top 3 matches", "Why were some companies excluded?"],
            }

    # 5. Trust score explanation
    if "trust" in low or "verify" in low or "score breakdown" in low:
        trust = compute_trust_score(active_company)
        lines = [f"**{active_company['name']} Trust Score: {trust['score']}/100 ({trust['tier']})**"]
        for sig in trust["signals"]:
            lines.append(f"• {sig['label']}: **{sig['score']}/{sig['max']}** — {sig['detail']}")
        return {
            "reply": "\n".join(lines),
            "matches": [],
            "suggested_actions": [{"label": "Edit Profile & Certifications", "action": "navigate", "target": "company"}],
            "followup_chips": ["Show top matches", "Switch to Seller Mode"],
        }

    # 6. Why #1 / ranked first / compare top
    if any(w in low for w in ["why", "#1", "first", "rank", "compare", "top"]):
        qual = base_res["qualified_matches"] or all_res["qualified_matches"]
        if qual:
            top1 = qual[0]
            lines = [f"**Why #{1} {top1['company_name']} ({top1['match_score']}%) is ranked first:**", top1["rank_explanation"]]
            for r in top1["fit_reasons"][:3]:
                lines.append(f"• {r}")
            if len(qual) > 1:
                lines.append(f"\nRunner-up: **#2 {qual[1]['company_name']}** ({qual[1]['match_score']}%) in {qual[1]['city']}, {qual[1]['state']}.")
            return {
                "reply": "\n".join(lines),
                "matches": _summarize_matches(qual[:3]),
                "suggested_actions": [
                    {"label": f"Inspect {top1['company_name']}", "action": "view_match", "company_id": top1["company_id"]},
                    {"label": f"Connect with {top1['company_name']}", "action": "connect", "company_id": top1["company_id"]},
                ],
                "followup_chips": [
                    f"Draft an intro to {top1['company_name']}",
                    "Why were some companies excluded?",
                    "Who needs my spare capacity?",
                ],
            }

    # 7. Plain-language procurement / capability query (try parsing user text!)
    parsed = parse_plain_language(raw)
    if parsed.get("need") and parsed["need"].get("category") != "general_b2b":
        need = parsed["need"]
        res = find_matches(
            active_company,
            all_companies,
            override_need=need,
            override_offer=parsed.get("offer"),
            filters={"direction": "suppliers"},
            include_company_needs=False,
        )
        qual = res["qualified_matches"]
        excl = res["excluded_candidates"]
        certs_txt = ", ".join(need.get("required_certifications") or []) or "None"
        reg_txt = need.get("delivery_region") or "Any region"
        lines = [
            f"Parsed your request as **{need['title']}** (Qty: {need.get('quantity') or 'Flexible'}, Region: **{reg_txt}**, Certs: **{certs_txt}**).",
            f"Found **{len(qual)} qualified match(es)** and excluded **{len(excl)}** non-compliant candidate(s).",
        ]
        for m in qual[:3]:
            lines.append(f"• **#{m['rank']} {m['company_name']}** ({m['city']}, {m['state']}) — **{m['match_score']}%**")
        actions = [
            {"label": "Apply & Open in Matcher", "action": "apply_parsed", "parsed": parsed, "search_result": res},
        ]
        if qual:
            actions.append({"label": f"Connect with {qual[0]['company_name']}", "action": "connect", "company_id": qual[0]["company_id"]})
        if excl:
            actions.append({"label": f"See {len(excl)} Excluded", "action": "show_excluded"})
        return {
            "reply": "\n".join(lines),
            "parsed_intake": parsed,
            "matches": _summarize_matches(qual[:3]),
            "suggested_actions": actions,
            "followup_chips": [
                f"Why is {qual[0]['company_name']} #1?" if qual else "Broaden delivery region",
                f"Why were {len(excl)} suppliers excluded?" if excl else "Show my capacity buyers",
            ],
        }

    # Fallback helpful suggestion response
    qual = base_res["qualified_matches"]
    top = qual[0] if qual else None
    return {
        "reply": (
            f"I'm your **DealFlow Advisor** in **{MODE_INFO[m_key]['label']}**. You can describe any need in plain English "
            f"(e.g. *\"We need 20,000 food-safe pouches in MP\"*), ask why a supplier ranked #1 or was excluded, or switch modes."
        ),
        "matches": _summarize_matches(qual[:2]),
        "suggested_actions": (
            [{"label": f"View Top Match ({top['company_name']})", "action": "view_match", "company_id": top["company_id"]}]
            if top
            else []
        ),
        "followup_chips": get_mode_suggestions(active_company, m_key, base_res)["chips"],
    }


def _summarize_matches(matches: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "company_id": m["company_id"],
            "company_name": m["company_name"],
            "match_score": m["match_score"],
            "rank": m["rank"],
            "city": m["city"],
            "state": m["state"],
            "direction": m["match_direction"],
            "reason": m["fit_reasons"][0] if m.get("fit_reasons") else "",
        }
        for m in matches
    ]
