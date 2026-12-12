"""Two-way capability-to-need B2B matching engine with strict hard-requirement gates."""

from __future__ import annotations

import time
from typing import Any

from engine.trust import compute_trust_score

# Related category compatibility beyond exact equality
COMPATIBLE_CATEGORIES: dict[str, set[str]] = {
    "printed_food_pouches": {"printed_food_pouches"},
    "contract_manufacturing_snacks": {"contract_manufacturing_snacks"},
    "bopp_pet_films": {"bopp_pet_films"},
    "corrugated_boxes": {"corrugated_boxes"},
    "fleet_tracking_saas": {"fleet_tracking_saas"},
    "ambient_freight_logistics": {"ambient_freight_logistics", "cold_chain_logistics"},
    "cold_chain_logistics": {"cold_chain_logistics"},
    "industrial_solar_epc": {"industrial_solar_epc"},
    "fmcg_retail_distribution": {"fmcg_retail_distribution", "d2c_snack_distribution"},
    "d2c_snack_distribution": {"d2c_snack_distribution", "fmcg_retail_distribution"},
    "packaged_snack_supply": {"packaged_snack_supply", "contract_manufacturing_snacks"},
    "food_ingredients_spices": {"food_ingredients_spices"},
    "printing_inks": {"printing_inks"},
    "kraft_paper_raw": {"kraft_paper_raw"},
    "saas_reseller_partner": {"saas_reseller_partner"},
}

CATEGORY_KEYWORDS: dict[str, set[str]] = {
    "printed_food_pouches": {"pouch", "pouches", "laminate", "sachet", "printed", "flexible", "wrapper", "barrier"},
    "contract_manufacturing_snacks": {"contract", "manufacturing", "namkeen", "snack", "snacks", "fried", "co-pack", "copack"},
    "bopp_pet_films": {"bopp", "pet", "film", "films", "cpp", "roll"},
    "corrugated_boxes": {"corrugated", "carton", "cartons", "box", "boxes", "3-ply", "5-ply"},
    "fleet_tracking_saas": {"fleet", "gps", "tracking", "route", "telematics", "vehicle", "software"},
    "ambient_freight_logistics": {"freight", "truckload", "ptl", "logistics", "transport", "cargo"},
    "cold_chain_logistics": {"cold", "reefer", "refrigerated", "chilled", "frozen"},
    "industrial_solar_epc": {"solar", "rooftop", "kw", "mw", "epc"},
    "fmcg_retail_distribution": {"fmcg", "distribution", "distributor", "retail", "kirana", "outlets"},
    "d2c_snack_distribution": {"d2c", "brand", "co-branded", "snack", "distribution"},
    "packaged_snack_supply": {"snack", "namkeen", "brands", "skus", "packaged"},
    "food_ingredients_spices": {"besan", "spice", "masala", "seasoning", "flour", "oil"},
    "printing_inks": {"ink", "inks", "rotogravure", "solvent"},
}

STATE_NEIGHBORS: dict[str, set[str]] = {
    "Madhya Pradesh": {"Maharashtra", "Gujarat", "Rajasthan", "Chhattisgarh", "Uttar Pradesh"},
    "Maharashtra": {"Madhya Pradesh", "Gujarat", "Karnataka", "Telangana", "Chhattisgarh", "Goa"},
    "Gujarat": {"Madhya Pradesh", "Maharashtra", "Rajasthan"},
    "Telangana": {"Andhra Pradesh", "Maharashtra", "Karnataka", "Chhattisgarh"},
    "Tamil Nadu": {"Karnataka", "Kerala", "Andhra Pradesh"},
    "Karnataka": {"Tamil Nadu", "Maharashtra", "Telangana", "Kerala", "Andhra Pradesh"},
    "Rajasthan": {"Madhya Pradesh", "Gujarat", "Uttar Pradesh", "Haryana", "Delhi", "Punjab"},
    "Uttar Pradesh": {"Madhya Pradesh", "Delhi", "Haryana", "Rajasthan", "Bihar"},
    "Chhattisgarh": {"Madhya Pradesh", "Maharashtra", "Telangana", "Odisha"},
    "Punjab": {"Haryana", "Rajasthan", "Delhi"},
    "Haryana": {"Punjab", "Delhi", "Rajasthan", "Uttar Pradesh"},
    "Delhi": {"Haryana", "Uttar Pradesh", "Rajasthan", "Punjab"},
}


def _normalize_qty(value: float | int | None, unit: str | None) -> tuple[float | None, str]:
    if value is None:
        return None, ""
    u = (unit or "").strip().lower()
    v = float(value)
    if u in ("tonne", "tonnes", "ton", "tons", "mt"):
        return v * 1000.0, "kg_or_tonne"
    if u in ("kg", "kgs", "kilogram", "kilograms"):
        return v, "kg_or_tonne"
    if u in ("unit", "units", "pouch", "pouches", "sachet", "sachets"):
        return v, "units"
    if u in ("box", "boxes", "carton", "cartons"):
        return v, "boxes"
    if u in ("kw",):
        return v, "kw"
    if u in ("mw",):
        return v * 1000.0, "kw"
    if u in ("vehicle", "vehicles", "truck", "trucks"):
        return v, "vehicles"
    return v, u


def _tokens(text: str) -> set[str]:
    cleaned = "".join(ch.lower() if ch.isalnum() or ch in ("-", " ") else " " for ch in (text or ""))
    stop = {"and", "or", "the", "for", "with", "per", "month", "need", "needs", "looking", "across", "in", "of", "to", "a", "an"}
    return {t for t in cleaned.split() if len(t) > 1 and t not in stop}


def _capability_relevance(need: dict[str, Any], offer: dict[str, Any]) -> tuple[float, str]:
    """Return (0.0-1.0 relevance score, explanation) strictly from need-to-offer fit."""
    n_cat = (need.get("category") or "").strip()
    o_cat = (offer.get("category") or "").strip()

    # Special case: a snack manufacturer (contract_manufacturing_snacks) can also supply packaged snack SKUs
    # if they hold FSSAI and offer snacks!
    if n_cat and o_cat:
        if n_cat == o_cat:
            return 1.0, f"Direct capability match ({o_cat.replace('_', ' ')})"
        if o_cat in COMPATIBLE_CATEGORIES.get(n_cat, set()):
            return 0.85, f"Compatible capability ({o_cat.replace('_', ' ')} serves {n_cat.replace('_', ' ')})"
        # If both have explicit non-matching specific categories, check token overlap carefully
        # so packaging doesn't match solar EPC
        if n_cat != "general_b2b" and o_cat != "general_b2b":
            return 0.0, ""

    n_toks = _tokens(f"{need.get('title', '')} {need.get('description', '')}")
    o_toks = _tokens(f"{offer.get('title', '')} {offer.get('description', '')}")
    if not n_toks or not o_toks:
        return 0.0, ""
    overlap = n_toks & o_toks
    ratio = len(overlap) / max(1, min(len(n_toks), len(o_toks)))
    if ratio >= 0.30 and len(overlap) >= 2:
        return min(0.9, 0.55 + ratio * 0.4), f"Keyword & capability overlap ({', '.join(sorted(overlap)[:4])})"
    return 0.0, ""


def evaluate_hard_requirements(
    need: dict[str, Any],
    offer: dict[str, Any],
    supplier: dict[str, Any],
) -> tuple[bool, list[dict[str, str]], list[dict[str, str]]]:
    """
    Strictly check Delivery Region, Required Certifications, and Minimum/Capacity Quantity.
    Returns (passed_all, passed_checks, failed_checks).
    """
    passed_checks: list[dict[str, str]] = []
    failed_checks: list[dict[str, str]] = []

    # 1. Delivery Region Check
    req_region = (need.get("delivery_region") or "").strip()
    served = [r.strip() for r in (offer.get("regions_served") or []) if r]
    served_lower = {r.lower() for r in served}
    if req_region:
        if req_region.lower() == "pan india":
            passed_checks.append(
                {"rule": "Delivery Region", "status": "pass", "detail": f"Serves {', '.join(served) or 'listed regions'}"}
            )
        elif req_region.lower() in served_lower or "pan india" in served_lower:
            passed_checks.append(
                {
                    "rule": "Delivery Region",
                    "status": "pass",
                    "detail": f"Delivers to {req_region} (serves: {', '.join(served)})",
                }
            )
        else:
            failed_checks.append(
                {
                    "rule": "Delivery Region",
                    "status": "fail",
                    "detail": f"Requires delivery in {req_region}, but supplier only serves {', '.join(served) or 'unspecified regions'}",
                }
            )
    else:
        passed_checks.append(
            {"rule": "Delivery Region", "status": "pass", "detail": f"No regional restriction (serves {', '.join(served) or 'Pan India'})"}
        )

    # 2. Required Certifications Check
    req_certs = [c.strip() for c in (need.get("required_certifications") or []) if c and c.strip()]
    avail_certs = {c.strip().lower(): c.strip() for c in (offer.get("certifications") or []) + (supplier.get("certifications") or []) if c}
    if req_certs:
        missing = [rc for rc in req_certs if rc.lower() not in avail_certs]
        if missing:
            have_str = ", ".join(avail_certs.values()) if avail_certs else "None"
            failed_checks.append(
                {
                    "rule": "Certifications",
                    "status": "fail",
                    "detail": f"Missing required {', '.join(missing)} certification (has: {have_str})",
                }
            )
        else:
            passed_checks.append(
                {
                    "rule": "Certifications",
                    "status": "pass",
                    "detail": f"Verified {', '.join(req_certs)} compliant",
                }
            )
    else:
        passed_checks.append(
            {
                "rule": "Certifications",
                "status": "pass",
                "detail": f"No mandatory cert required (holds: {', '.join(avail_certs.values()) or 'Standard registration'})",
            }
        )

    # 3. Minimum Order Quantity & Capacity Check
    n_qty, n_unit_norm = _normalize_qty(need.get("quantity_value"), need.get("quantity_unit"))
    o_moq, o_unit_norm = _normalize_qty(offer.get("min_order_value"), offer.get("min_order_unit"))
    o_cap, o_cap_unit = _normalize_qty(offer.get("max_capacity_value"), offer.get("max_capacity_unit"))

    if n_qty is not None and o_moq is not None and n_unit_norm and o_unit_norm and n_unit_norm == o_unit_norm:
        if o_moq > n_qty:
            failed_checks.append(
                {
                    "rule": "Minimum Quantity (MOQ)",
                    "status": "fail",
                    "detail": f"Supplier MOQ ({offer.get('min_order') or int(o_moq)}) exceeds your required quantity ({need.get('quantity') or int(n_qty)})",
                }
            )
        elif o_cap is not None and o_cap_unit == n_unit_norm and o_cap < n_qty:
            failed_checks.append(
                {
                    "rule": "Available Capacity",
                    "status": "fail",
                    "detail": f"Supplier max capacity ({int(o_cap):,}) is below your required quantity ({int(n_qty):,})",
                }
            )
        else:
            moq_label = offer.get("min_order") or f"{int(o_moq):,}"
            qty_label = need.get("quantity") or f"{int(n_qty):,}"
            passed_checks.append(
                {
                    "rule": "Minimum Quantity (MOQ)",
                    "status": "pass",
                    "detail": f"MOQ {moq_label} fits your {qty_label} requirement",
                }
            )
    else:
        passed_checks.append(
            {
                "rule": "Minimum Quantity (MOQ)",
                "status": "pass",
                "detail": f"MOQ {offer.get('min_order') or 'flexible'} compatible with request",
            }
        )

    return len(failed_checks) == 0, passed_checks, failed_checks


def _budget_overlap_score(need: dict[str, Any], offer: dict[str, Any]) -> tuple[float, str]:
    """Compute 0.0-1.0 commercial fit between buyer budget and supplier pricing."""
    # Check monthly fleet/SaaS budget vs per-vehicle pricing
    b_month = need.get("budget_inr_per_month")
    p_veh = offer.get("price_inr_per_vehicle_per_month")
    if b_month and p_veh and need.get("quantity_value"):
        qty = float(need["quantity_value"])
        est_min = p_veh[0] * qty
        est_max = p_veh[1] * qty
        b_min, b_max = b_month[0], b_month[1]
        if est_min <= b_max and est_max >= b_min:
            return 1.0, f"Estimated ₹{int(est_min):,}–₹{int(est_max):,}/mo fits ₹{int(b_min):,}–₹{int(b_max):,}/mo budget"
        if est_min <= b_max * 1.15:
            return 0.65, f"Pricing slightly near ceiling (starts ~₹{int(est_min):,}/mo vs ₹{int(b_max):,}/mo)"
        return 0.2, f"Pricing ₹{int(est_min):,}+/mo exceeds ₹{int(b_max):,}/mo budget"

    # Check per-unit budget
    b_unit = need.get("budget_inr_per_unit")
    if not b_unit and need.get("budget_max") is not None:
        b_min = float(need.get("budget_min") or 0)
        b_max = float(need["budget_max"])
        if need.get("budget_type") == "per_month" and p_veh and need.get("quantity_value"):
            qty = float(need["quantity_value"])
            est_min = p_veh[0] * qty
            if est_min <= b_max:
                return 0.95, f"Estimated ₹{int(est_min):,}/mo fits your ₹{int(b_max):,}/mo ceiling"
            return 0.25, f"Exceeds monthly budget ceiling"
        b_unit = [b_min, b_max]

    p_unit = offer.get("price_inr_per_unit")
    if b_unit and p_unit:
        b_min, b_max = float(b_unit[0]), float(b_unit[1])
        p_min, p_max = float(p_unit[0]), float(p_unit[1])
        if p_min <= b_max and p_max >= b_min:
            overlap_low = max(b_min, p_min)
            overlap_high = min(b_max, p_max)
            span = max(0.01, b_max - b_min)
            overlap_ratio = (overlap_high - overlap_low) / span
            score = min(1.0, 0.72 + 0.28 * min(1.0, overlap_ratio))
            return score, f"Price range ₹{p_min:g}–₹{p_max:g} overlaps your ₹{b_min:g}–₹{b_max:g} budget"
        if p_min <= b_max * 1.15:
            return 0.55, f"Starts at ₹{p_min:g}, slightly above your ₹{b_max:g} target"
        return 0.25, f"Quoted ₹{p_min:g}–₹{p_max:g} is above your ₹{b_min:g}–₹{b_max:g} budget"

    return 0.75, "Commercial terms open for quote confirmation"


def _proximity_bonus(company_a: dict[str, Any], company_b: dict[str, Any]) -> tuple[float, str]:
    if company_a.get("city") and company_a.get("city") == company_b.get("city"):
        return 1.0, f"Same city ({company_b['city']}) — fastest turnaround & lowest freight"
    if company_a.get("state") and company_a.get("state") == company_b.get("state"):
        return 0.85, f"Same state ({company_b['state']}) — low transit time & freight cost"
    if company_b.get("state") in STATE_NEIGHBORS.get(company_a.get("state", ""), set()):
        return 0.55, f"Adjacent state ({company_b['city']}, {company_b['state']})"
    return 0.25, f"Out-of-state dispatch from {company_b['city']}, {company_b['state']}"


def _apply_candidate_filters(candidate: dict[str, Any], filters: dict[str, Any]) -> bool:
    if not filters:
        return True
    state_f = (filters.get("location") or "").strip()
    if state_f and state_f.lower() != "all":
        served = {r.lower() for o in candidate.get("offers", []) for r in o.get("regions_served", [])}
        if candidate.get("state", "").lower() != state_f.lower() and state_f.lower() not in served and "pan india" not in served:
            return False

    ind_f = (filters.get("industry") or "").strip()
    if ind_f and ind_f.lower() != "all":
        if candidate.get("industry", "").lower() != ind_f.lower():
            return False

    size_f = (filters.get("size") or "").strip()
    if size_f and size_f.lower() != "all":
        if candidate.get("size_tier", "").lower() != size_f.lower():
            return False

    cert_f = (filters.get("certification") or "").strip()
    if cert_f and cert_f.lower() != "all":
        all_certs = {c.lower() for c in candidate.get("certifications", [])}
        if cert_f.lower() not in all_certs:
            return False

    budget_max_f = filters.get("budget_max")
    if budget_max_f is not None and str(budget_max_f).strip() != "":
        try:
            bcap = float(budget_max_f)
            prices = [o.get("price_inr_per_unit", [0])[0] for o in candidate.get("offers", []) if o.get("price_inr_per_unit")]
            if prices and min(prices) > bcap:
                return False
        except (ValueError, TypeError):
            pass

    return True


def _build_suggested_intro(
    active: dict[str, Any],
    candidate: dict[str, Any],
    direction: str,
    matched_pairs: list[dict[str, str]],
    passed_checks: list[dict[str, str]],
) -> str:
    pair = matched_pairs[0]
    passed_summary = ", ".join(c["rule"] for c in passed_checks[:3])
    if direction == "two_way":
        return (
            f"Hello {candidate['name']} team,\n\n"
            f"We are {active['name']} based in {active['city']}, {active['state']}. "
            f"DealFlow highlighted a two-way fit between our businesses ({pair['your_side']} ↔ {pair['their_side']}), "
            f"and our teams could also collaborate on complementary requirements.\n\n"
            f"All key requirements ({passed_summary}) align cleanly. Could we share specifications and pricing this week?\n\n"
            f"Best regards,\n{active['name']} Procurement & Partnerships"
        )
    if direction == "needs_your_offer":
        return (
            f"Hello {candidate['name']} team,\n\n"
            f"We are {active['name']} ({active['city']}, {active['state']}). "
            f"We noticed your requirement for \"{pair['their_side']}\" and we have active capacity for \"{pair['your_side']}\".\n\n"
            f"We meet your {passed_summary} requirements and would love to discuss sample batches and commercial terms.\n\n"
            f"Best regards,\n{active['name']}"
        )
    return (
        f"Hello {candidate['name']} team,\n\n"
        f"We are {active['name']} based in {active['city']}, {active['state']}. "
        f"We are looking for \"{pair['your_side']}\" and DealFlow matched us with your \"{pair['their_side']}\" capability "
        f"after verifying {passed_summary}.\n\n"
        f"Could you share your latest MOQ lead times and unit pricing for our requirement?\n\n"
        f"Best regards,\n{active['name']}"
    )


def find_matches(
    active_company: dict[str, Any],
    all_companies: list[dict[str, Any]],
    override_need: dict[str, Any] | None = None,
    override_offer: dict[str, Any] | None = None,
    filters: dict[str, Any] | None = None,
    include_company_needs: bool = True,
) -> dict[str, Any]:
    """
    Match needs <-> capabilities across the network.
    Enforces strict hard requirements BEFORE scoring and returns both qualified and excluded candidates.
    """
    t0 = time.perf_counter()
    filters = filters or {}
    direction_filter = (filters.get("direction") or "all").lower()

    active_needs: list[dict[str, Any]] = []
    if override_need and (override_need.get("title") or override_need.get("category")):
        active_needs.append(override_need)
        if include_company_needs:
            for n in active_company.get("needs", []):
                if n.get("category") != override_need.get("category"):
                    active_needs.append(n)
    else:
        active_needs = list(active_company.get("needs", []))

    active_offers: list[dict[str, Any]] = list(active_company.get("offers", []))
    if override_offer and (override_offer.get("title") or override_offer.get("category")):
        # Prepend or replace matching category
        active_offers = [override_offer] + [
            o for o in active_offers if o.get("category") != override_offer.get("category")
        ]

    qualified: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []

    for cand in all_companies:
        if cand["id"] == active_company["id"]:
            continue

        trust = compute_trust_score(cand)

        # Evaluate Forward Fit: Candidate offers -> Active needs
        forward_best: dict[str, Any] | None = None
        forward_failed_records: list[dict[str, Any]] = []

        for need in active_needs:
            for offer in cand.get("offers", []):
                rel, rel_desc = _capability_relevance(need, offer)
                if rel <= 0:
                    continue
                passed, passed_checks, failed_checks = evaluate_hard_requirements(need, offer, cand)
                if not passed:
                    forward_failed_records.append(
                        {
                            "direction": "fulfills_need",
                            "your_side": need.get("title", ""),
                            "their_side": offer.get("title", ""),
                            "failed_checks": failed_checks,
                            "passed_checks": passed_checks,
                        }
                    )
                    continue
                budget_sc, budget_desc = _budget_overlap_score(need, offer)
                prox_sc, prox_desc = _proximity_bonus(active_company, cand)
                cap_pts = round(rel * 38)
                comm_pts = round(budget_sc * 20)
                req_pts = 18  # Passed all strict hard rules
                trust_pts = round((trust["score"] / 100.0) * 14)
                prox_pts = round(prox_sc * 10)
                score = min(98, cap_pts + comm_pts + req_pts + trust_pts + prox_pts)

                if forward_best is None or score > forward_best["score"]:
                    forward_best = {
                        "score": score,
                        "need": need,
                        "offer": offer,
                        "rel_desc": rel_desc,
                        "budget_desc": budget_desc,
                        "prox_desc": prox_desc,
                        "passed_checks": passed_checks,
                        "breakdown": {
                            "capability_fit": cap_pts,
                            "commercial_fit": comm_pts,
                            "hard_requirements": req_pts,
                            "trust_score": trust_pts,
                            "logistics_proximity": prox_pts,
                            "two_way_bonus": 0,
                        },
                    }

        # Evaluate Reverse Fit: Active offers -> Candidate needs
        reverse_best: dict[str, Any] | None = None
        reverse_failed_records: list[dict[str, Any]] = []

        for offer in active_offers:
            for c_need in cand.get("needs", []):
                rel, rel_desc = _capability_relevance(c_need, offer)
                if rel <= 0:
                    continue
                passed, passed_checks, failed_checks = evaluate_hard_requirements(c_need, offer, active_company)
                if not passed:
                    reverse_failed_records.append(
                        {
                            "direction": "needs_your_offer",
                            "your_side": offer.get("title", ""),
                            "their_side": c_need.get("title", ""),
                            "failed_checks": failed_checks,
                            "passed_checks": passed_checks,
                        }
                    )
                    continue
                budget_sc, budget_desc = _budget_overlap_score(c_need, offer)
                prox_sc, prox_desc = _proximity_bonus(active_company, cand)
                cap_pts = round(rel * 36)
                comm_pts = round(budget_sc * 18)
                req_pts = 18
                trust_pts = round((trust["score"] / 100.0) * 14)
                prox_pts = round(prox_sc * 10)
                score = min(96, cap_pts + comm_pts + req_pts + trust_pts + prox_pts)

                if reverse_best is None or score > reverse_best["score"]:
                    reverse_best = {
                        "score": score,
                        "need": c_need,
                        "offer": offer,
                        "rel_desc": rel_desc,
                        "budget_desc": budget_desc,
                        "prox_desc": prox_desc,
                        "passed_checks": passed_checks,
                        "breakdown": {
                            "capability_fit": cap_pts,
                            "commercial_fit": comm_pts,
                            "hard_requirements": req_pts,
                            "trust_score": trust_pts,
                            "logistics_proximity": prox_pts,
                            "two_way_bonus": 0,
                        },
                    }

        # Did candidate fail hard requirements without ANY qualifying path?
        if forward_best is None and reverse_best is None:
            if forward_failed_records or reverse_failed_records:
                rec = (forward_failed_records + reverse_failed_records)[0]
                excluded.append(
                    {
                        "company_id": cand["id"],
                        "company_name": cand["name"],
                        "city": cand["city"],
                        "state": cand["state"],
                        "industry": cand["industry"],
                        "certifications": cand.get("certifications", []),
                        "trust_score": trust["score"],
                        "attempted_pair": f"{rec['your_side']} ↔ {rec['their_side']}",
                        "failed_checks": rec["failed_checks"],
                        "passed_checks": rec["passed_checks"],
                    }
                )
            continue

        # Determine match direction & combined score
        matched_pairs: list[dict[str, str]] = []
        fit_reasons: list[str] = []
        all_checks: list[dict[str, str]] = []

        # Also detect complementary partnership synergy on reverse matches
        # (e.g., Malwa Crunch / Betwa Bites need contract manufacturing AND offer D2C / retail reach)
        complementary_offer_bonus = 0
        complementary_note = ""
        if reverse_best and cand.get("offers"):
            for co in cand["offers"]:
                if co.get("category") in ("d2c_snack_distribution", "fmcg_retail_distribution", "food_ingredients_spices"):
                    complementary_offer_bonus = 6
                    complementary_note = f"Complementary upside: {cand['name']} also offers \"{co['title']}\"."
                    break

        if forward_best and reverse_best:
            direction = "two_way"
            two_way_bonus = 14
            base_score = round(0.55 * forward_best["score"] + 0.45 * reverse_best["score"])
            final_score = min(99, base_score + two_way_bonus)
            breakdown = dict(forward_best["breakdown"])
            breakdown["two_way_bonus"] = two_way_bonus
            matched_pairs.append(
                {
                    "direction": "They supply you",
                    "your_side": forward_best["need"].get("title", ""),
                    "their_side": forward_best["offer"].get("title", ""),
                    "detail": forward_best["rel_desc"],
                }
            )
            matched_pairs.append(
                {
                    "direction": "You supply them",
                    "your_side": reverse_best["offer"].get("title", ""),
                    "their_side": reverse_best["need"].get("title", ""),
                    "detail": reverse_best["rel_desc"],
                }
            )
            all_checks = forward_best["passed_checks"]
            fit_reasons = [
                f"Two-way mutual fit: {forward_best['offer']['title']} meets your need AND they need {reverse_best['need']['title']}.",
                forward_best["budget_desc"],
                forward_best["prox_desc"],
                f"Trust Score {trust['score']}/100 ({trust['tier']}).",
            ]
        elif forward_best:
            direction = "fulfills_need"
            final_score = forward_best["score"]
            breakdown = dict(forward_best["breakdown"])
            matched_pairs.append(
                {
                    "direction": "They supply you",
                    "your_side": forward_best["need"].get("title", ""),
                    "their_side": forward_best["offer"].get("title", ""),
                    "detail": forward_best["rel_desc"],
                }
            )
            all_checks = forward_best["passed_checks"]
            fit_reasons = [
                f"{forward_best['rel_desc']}: \"{forward_best['offer']['title']}\" directly matches \"{forward_best['need']['title']}\".",
                forward_best["budget_desc"],
                forward_best["prox_desc"],
                f"Trust Score {trust['score']}/100 ({trust['tier']}) — {cand['years_active']} yrs active, {round(cand['response_rate']*100)}% reply rate.",
            ]
        else:
            assert reverse_best is not None
            direction = "needs_your_offer"
            final_score = min(97, reverse_best["score"] + complementary_offer_bonus)
            breakdown = dict(reverse_best["breakdown"])
            breakdown["two_way_bonus"] = complementary_offer_bonus
            matched_pairs.append(
                {
                    "direction": "Needs your capacity",
                    "your_side": reverse_best["offer"].get("title", ""),
                    "their_side": reverse_best["need"].get("title", ""),
                    "detail": reverse_best["rel_desc"],
                }
            )
            all_checks = reverse_best["passed_checks"]
            fit_reasons = [
                f"Capacity buyer: {cand['name']} needs \"{reverse_best['need']['title']}\" ({reverse_best['need'].get('quantity', 'regular volume')}).",
                reverse_best["budget_desc"],
                reverse_best["prox_desc"],
            ]
            if complementary_note:
                fit_reasons.append(complementary_note)

        # Apply user UI filters
        if direction_filter == "suppliers" and direction not in ("fulfills_need", "two_way"):
            continue
        if direction_filter == "buyers" and direction not in ("needs_your_offer", "two_way"):
            continue
        if direction_filter == "two_way" and direction != "two_way":
            continue
        if not _apply_candidate_filters(cand, filters):
            continue

        qualified.append(
            {
                "company": cand,
                "company_id": cand["id"],
                "company_name": cand["name"],
                "city": cand["city"],
                "state": cand["state"],
                "industry": cand["industry"],
                "employees": cand["employees"],
                "size_tier": cand.get("size_tier", ""),
                "roles": cand.get("roles", []),
                "certifications": cand.get("certifications", []),
                "trust": trust,
                "match_score": final_score,
                "match_direction": direction,
                "matched_pairs": matched_pairs,
                "requirement_checks": all_checks,
                "fit_reasons": fit_reasons,
                "score_breakdown": breakdown,
                "suggested_intro": _build_suggested_intro(active_company, cand, direction, matched_pairs, all_checks),
            }
        )

    # Sort qualified matches descending by score, then trust score
    qualified.sort(key=lambda m: (m["match_score"], m["trust"]["score"]), reverse=True)

    # Generate concrete rank explanations answering "Why is this company ranked #1 / #N?"
    for idx, item in enumerate(qualified):
        rank = idx + 1
        item["rank"] = rank
        bd = item["score_breakdown"]
        top_drivers = []
        if bd.get("two_way_bonus", 0) > 0:
            top_drivers.append(f"+{bd['two_way_bonus']} pts two-way/complementary synergy")
        top_drivers.append(f"{bd['capability_fit']}/38 capability fit")
        top_drivers.append(f"{bd['commercial_fit']}/20 pricing overlap")
        top_drivers.append(f"{bd['logistics_proximity']}/10 regional proximity")
        top_drivers.append(f"{bd['trust_score']}/14 trust rating")

        if rank == 1:
            item["rank_explanation"] = (
                f"Ranked #1 overall ({item['match_score']}%) because {item['company_name']} passes 100% of strict "
                f"requirements and leads on combined fit ({', '.join(top_drivers)})."
            )
        else:
            leader = qualified[0]
            gap = leader["match_score"] - item["match_score"]
            gap_note = (
                f"Scores {gap} pt(s) below #1 ({leader['company_name']}) due to "
                f"{'distance/freight lead time' if item['score_breakdown']['logistics_proximity'] < leader['score_breakdown']['logistics_proximity'] else 'pricing/trust margin'}."
                if gap > 0
                else f"Tied on score with #1, placed #2 on trust/tie-breaker."
            )
            item["rank_explanation"] = (
                f"Ranked #{rank} ({item['match_score']}%): passes all hard requirements ({', '.join(top_drivers)}). {gap_note}"
            )

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "qualified_matches": qualified,
        "excluded_candidates": excluded,
        "stats": {
            "total_evaluated": len(all_companies) - 1,
            "qualified_count": len(qualified),
            "excluded_count": len(excluded),
            "hard_requirement_compliance_pct": 100.0,
            "elapsed_ms": elapsed_ms,
        },
    }
