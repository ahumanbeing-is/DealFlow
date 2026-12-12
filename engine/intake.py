"""Plain-language B2B need & capacity intake parser for DealFlow."""

from __future__ import annotations

import re
from typing import Any

REGION_ALIASES: list[tuple[str, str]] = [
    (r"\bpan[\s\-]?india\b|\ball\s+india\b|\bnationwide\b", "Pan India"),
    (r"\bmadhya\s+pradesh\b|\bcentral\s+india\b|\bmp\b|\bbhopal\b|\bindore\b|\bujjain\b|\bjabalpur\b|\bgwalior\b|\bsagar\b", "Madhya Pradesh"),
    (r"\bmaharashtra\b|\bvidarbha\b|\bmh\b|\bmumbai\b|\bpune\b|\bnagpur\b|\bnashik\b", "Maharashtra"),
    (r"\bgujarat\b|\bgj\b|\bahmedabad\b|\bvadodara\b|\bsurat\b|\brajkot\b", "Gujarat"),
    (r"\btamil\s+nadu\b|\btn\b|\bchennai\b|\bcoimbatore\b|\bmadurai\b", "Tamil Nadu"),
    (r"\bkarnataka\b|\bka\b|\bbengaluru\b|\bbangalore\b|\bmysuru\b", "Karnataka"),
    (r"\btelangana\b|\bts\b|\bhyderabad\b", "Telangana"),
    (r"\bandhra\s+pradesh\b|\bap\b|\bvijayawada\b|\bvisakhapatnam\b", "Andhra Pradesh"),
    (r"\brajasthan\b|\brj\b|\bjaipur\b|\budaipur\b|\bjodhpur\b", "Rajasthan"),
    (r"\bchhattisgarh\b|\bcg\b|\braipur\b|\bbhilai\b", "Chhattisgarh"),
    (r"\buttar\s+pradesh\b|\bup\b|\bnoida\b|\blucknow\b|\bkanpur\b|\bagra\b", "Uttar Pradesh"),
    (r"\bpunjab\b|\bpb\b|\bludhiana\b|\bamritsar\b", "Punjab"),
    (r"\bharyana\b|\bhr\b|\bgurugram\b|\bfaridabad\b", "Haryana"),
    (r"\bdelhi(?:\s+ncr)?\b|\bncr\b|\bnew\s+delhi\b", "Delhi"),
    (r"\bwest\s+bengal\b|\bwb\b|\bkolkata\b", "West Bengal"),
    (r"\bkerala\b|\bkl\b|\bkochi\b", "Kerala"),
]

CERT_PATTERNS: list[tuple[str, str]] = [
    (r"\bfssai\b", "FSSAI"),
    (r"\biso\s*9001\b", "ISO 9001"),
    (r"\biso\s*14001\b", "ISO 14001"),
    (r"\biso\s*27001\b", "ISO 27001"),
    (r"\bgmp\b", "GMP"),
    (r"\bhaccp\b", "HACCP"),
    (r"\bbis\b", "BIS"),
]

CATEGORY_RULES: list[tuple[str, str, list[str]]] = [
    (
        "printed_food_pouches",
        "Food-grade printed pouches",
        ["pouch", "pouches", "laminate", "sachet", "stand-up", "rotogravure", "wrapper", "packaging film roll"],
    ),
    (
        "contract_manufacturing_snacks",
        "Contract manufacturing of snacks",
        ["contract manufactur", "co-pack", "copack", "job work", "job-work", "namkeen", "fried snack", "extruded snack", "private label snack"],
    ),
    (
        "bopp_pet_films",
        "BOPP and PET packaging films",
        ["bopp", "met-pet", "pet film", "cpp film", "packaging film", "jumbo roll"],
    ),
    (
        "corrugated_boxes",
        "Corrugated shipping cartons",
        ["corrugated", "carton", "master box", "shipping box", "3-ply", "5-ply", "boxes"],
    ),
    (
        "fleet_tracking_saas",
        "Fleet tracking and route optimization software",
        ["fleet track", "gps track", "route plan", "route optim", "telematics", "vehicle track", "dispatch software"],
    ),
    (
        "cold_chain_logistics",
        "Refrigerated cold-chain logistics & storage",
        ["cold chain", "cold-chain", "reefer", "refrigerated", "chilled", "cold storage", "frozen transport"],
    ),
    (
        "ambient_freight_logistics",
        "Part-truckload & road freight logistics",
        ["part-truckload", "ptl", "freight", "truckload", "transport", "cargo", "logistics", "dispatch"],
    ),
    (
        "industrial_solar_epc",
        "Industrial rooftop solar installation",
        ["solar", "rooftop", "kw plant", "mw solar", "photovoltaic"],
    ),
    (
        "fmcg_retail_distribution",
        "FMCG retail distribution partner",
        ["fmcg distribut", "retail outlet", "kirana", "general trade", "stockist", "distributor"],
    ),
    (
        "packaged_snack_supply",
        "Packaged snack brand supply",
        ["snack brand", "packaged snack", "skus", "namkeen brand"],
    ),
    (
        "food_ingredients_spices",
        "Bulk food ingredients & spice blends",
        ["besan", "gram flour", "spice", "masala", "seasoning", "edible oil", "ingredient"],
    ),
    (
        "printing_inks",
        "Food-safe printing inks & solvents",
        ["printing ink", "rotogravure ink", "toluene-free", "flexo ink", "solvent"],
    ),
    (
        "kraft_paper_raw",
        "Kraft paper reels",
        ["kraft paper", "paper reel"],
    ),
    (
        "saas_reseller_partner",
        "Regional SaaS channel & reseller partner",
        ["reseller", "channel partner", "it reseller"],
    ),
]


def _parse_number(num_str: str, multiplier: str | None) -> float:
    val = float(num_str.replace(",", "").strip())
    if not multiplier:
        return val
    m = multiplier.lower().strip()
    if m in ("k", "thousand"):
        return val * 1_000
    if m in ("lakh", "lakhs", "lac", "lacs"):
        return val * 100_000
    if m in ("cr", "crore", "crores"):
        return val * 10_000_000
    if m in ("m", "million"):
        return val * 1_000_000
    return val


def _extract_region(text: str) -> str:
    lower = text.lower()
    # Explicit "in <region>" or "delivered in <region>" or "to <region>"
    for pattern, canonical in REGION_ALIASES:
        if re.search(pattern, lower):
            return canonical
    return ""


def _extract_all_regions(text: str) -> list[str]:
    lower = text.lower()
    found: list[str] = []
    for pattern, canonical in REGION_ALIASES:
        if re.search(pattern, lower) and canonical not in found:
            found.append(canonical)
    return found


def _extract_certifications(text: str, category: str) -> list[str]:
    lower = text.lower()
    certs: list[str] = []
    for pattern, canonical in CERT_PATTERNS:
        if re.search(pattern, lower) and canonical not in certs:
            certs.append(canonical)

    # Plain-language inference for food-safe / food-grade
    if "FSSAI" not in certs:
        if any(
            phrase in lower
            for phrase in [
                "food-safe",
                "food safe",
                "food-grade",
                "food grade",
                "food contact",
                "food-contact",
                "edible",
                "namkeen",
                "snack",
            ]
        ) and category in ("printed_food_pouches", "contract_manufacturing_snacks", "packaged_snack_supply", "food_ingredients_spices", "cold_chain_logistics"):
            certs.append("FSSAI")
    return certs


def _detect_category(text: str) -> tuple[str, str]:
    lower = text.lower()
    best_score = 0
    best_cat = "general_b2b"
    best_title = text.strip()[:60]
    for cat_id, default_title, keywords in CATEGORY_RULES:
        score = sum(1 for kw in keywords if kw in lower)
        if score > best_score:
            best_score = score
            best_cat = cat_id
            best_title = default_title
    return best_cat, best_title


def _extract_quantity(text: str) -> tuple[float | None, str, str]:
    lower = text.lower()
    # Look for number + optional k/lakh + up to 5 descriptive words + unit
    pattern = (
        r"(\d[\d,]*(?:\.\d+)?)\s*(k|thousand|lakh|lakhs|cr|crore|m)?\s*"
        r"(?:(?:[a-z0-9\-]+\s+){0,5})?"
        r"(units?|pouches?|sachets?|bags?|boxes?|cartons?|tonnes?|tons?|mt|kg|kgs|kilograms?|kw|mw|vehicles?|trucks?|skus?|partners?)\b"
    )
    matches = list(re.finditer(pattern, lower))
    if not matches:
        return None, "", ""

    m = matches[0]
    val = _parse_number(m.group(1), m.group(2))
    raw_unit = m.group(3).lower()

    unit = raw_unit
    if raw_unit in ("pouch", "pouches", "sachet", "sachets", "unit", "units", "bag", "bags"):
        unit = "units"
    elif raw_unit in ("box", "boxes", "carton", "cartons"):
        unit = "boxes"
    elif raw_unit in ("tonne", "tonnes", "ton", "tons", "mt"):
        # Normalize tonnes to kg when comparing snack/freight weight if under 100 and food/freight context,
        # OR keep tonnes for films/paper; let's check context
        if any(w in lower for w in ["namkeen", "snack", "freight", "cargo", "spice", "besan", "cold"]):
            val = val * 1000
            unit = "kg"
        else:
            unit = "tonnes"
    elif raw_unit in ("kg", "kgs", "kilogram", "kilograms"):
        unit = "kg"
    elif raw_unit == "mw":
        val = val * 1000
        unit = "kW"
    elif raw_unit == "kw":
        unit = "kW"
    elif raw_unit in ("vehicle", "vehicles", "truck", "trucks"):
        unit = "vehicles"
    elif raw_unit in ("sku", "skus"):
        unit = "SKUs"
    elif raw_unit in ("partner", "partners"):
        unit = "partners"

    freq = ""
    if re.search(r"\b(per\s+month|every\s+month|monthly|/\s*month|a\s+month)\b", lower):
        freq = "per month"
    elif re.search(r"\b(per\s+week|every\s+week|weekly|/\s*week|a\s+week)\b", lower):
        freq = "per week"
    elif re.search(r"\b(one[\s\-]?time|turnkey|single\s+project)\b", lower):
        freq = "one-time"

    return (int(val) if val.is_integer() else round(val, 2)), unit, freq


def _extract_budget(text: str) -> dict[str, Any]:
    lower = text.lower()
    # Match ranges like "₹2.5 to ₹4", "rs 2.5 - 4.0", "budget 40k to 90k per month", "2 to 2.6 crore"
    range_pat = (
        r"(?:₹|rs\.?|inr)?\s*(\d[\d,]*(?:\.\d+)?)\s*(k|thousand|lakh|lakhs|cr|crore|crores)?\s*"
        r"(?:to|-|–)\s*(?:₹|rs\.?|inr)?\s*(\d[\d,]*(?:\.\d+)?)\s*(k|thousand|lakh|lakhs|cr|crore|crores)?"
        r"(?:\s*(?:per|/|a)\s*(unit|pouch|kg|box|tonne|kw|vehicle|month))?"
    )
    # Only match if near currency or budget keyword
    for m in re.finditer(range_pat, lower):
        span_start = max(0, m.start() - 20)
        context = lower[span_start : m.end() + 20]
        if any(tok in context for tok in ["₹", "rs", "inr", "budget", "price", "cost", "rate", "crore", "lakh"]):
            mult1 = m.group(2) or m.group(4)
            v1 = _parse_number(m.group(1), mult1)
            v2 = _parse_number(m.group(3), m.group(4))
            unit = m.group(5) or ""
            btype = "per_month" if (unit == "month" or ("per month" in context or "/month" in context or "monthly" in context) and v2 >= 5000) else "per_unit"
            if v2 >= 1_000_000:
                btype = "total"
            return {
                "budget_min": min(v1, v2),
                "budget_max": max(v1, v2),
                "budget_unit": unit or ("month" if btype == "per_month" else "unit"),
                "budget_type": btype,
            }

    # Single ceiling e.g. "under ₹4.5 per pouch" or "max ₹60,000/month"
    ceil_pat = (
        r"(?:under|below|max(?:imum)?|up\s*to|within)\s*(?:₹|rs\.?|inr)?\s*"
        r"(\d[\d,]*(?:\.\d+)?)\s*(k|thousand|lakh|lakhs|cr|crore|crores)?"
        r"(?:\s*(?:per|/|a)\s*(unit|pouch|kg|box|tonne|kw|vehicle|month))?"
    )
    m = re.search(ceil_pat, lower)
    if m:
        v = _parse_number(m.group(1), m.group(2))
        unit = m.group(3) or ""
        btype = "per_month" if (unit == "month" or v >= 5000) else "per_unit"
        return {
            "budget_min": round(v * 0.6, 2),
            "budget_max": v,
            "budget_unit": unit or ("month" if btype == "per_month" else "unit"),
            "budget_type": btype,
        }

    return {"budget_min": None, "budget_max": None, "budget_unit": "", "budget_type": ""}


def _split_need_and_offer(text: str) -> tuple[str, str]:
    """Split a plain-language request into need text and optional spare-capacity/offer text."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if s.strip()]
    need_parts: list[str] = []
    offer_parts: list[str] = []
    offer_cues = [
        "we also have",
        "spare capacity",
        "available capacity",
        "we offer",
        "we can manufacture",
        "we also offer",
        "excess capacity",
        "open to contract",
        "we supply",
    ]
    need_cues = ["need", "looking for", "require", "want", "seeking", "must be", "deliver"]

    for sent in sentences:
        low = sent.lower()
        is_offer = any(cue in low for cue in offer_cues)
        is_need = any(cue in low for cue in need_cues)
        if is_offer and not is_need:
            offer_parts.append(sent)
        elif is_offer and is_need:
            # Handle inline "We need X and we also have Y capacity"
            split_m = re.search(r"\b(?:and\s+)?(?:we\s+also\s+have|also\s+have|with\s+spare\s+capacity)\b", low)
            if split_m:
                need_parts.append(sent[: split_m.start()].strip())
                offer_parts.append(sent[split_m.start() :].strip())
            else:
                offer_parts.append(sent)
        else:
            need_parts.append(sent)

    if not need_parts and offer_parts:
        # User only described what they offer
        return "", " ".join(offer_parts)
    return " ".join(need_parts) or text, " ".join(offer_parts)


def parse_plain_language(text: str) -> dict[str, Any]:
    """Parse an everyday-language business request into editable structured need & offer fields."""
    raw = (text or "").strip()
    if not raw:
        return {
            "raw_text": "",
            "need": None,
            "offer": None,
            "confidence": 0.0,
            "notes": ["Please enter a plain-language description of what your business needs or offers."],
        }

    need_text, offer_text = _split_need_and_offer(raw)
    notes: list[str] = []

    need_obj: dict[str, Any] | None = None
    if need_text:
        cat, title = _detect_category(need_text)
        qty_val, qty_unit, freq = _extract_quantity(need_text)
        region = _extract_region(need_text)
        certs = _extract_certifications(need_text, cat)
        budget = _extract_budget(need_text)

        if "food-safe" in need_text.lower() or "food safe" in need_text.lower() or "food-grade" in need_text.lower():
            if "FSSAI" in certs and "fssai" not in need_text.lower():
                notes.append("Detected food-safety phrasing -> added FSSAI as a strict certification requirement.")

        if region:
            notes.append(f"Delivery region normalized to '{region}' (treated as a hard requirement).")
        if qty_val is not None:
            notes.append(f"Extracted quantity {qty_val:,} {qty_unit} {freq}".strip() + " (checked against supplier MOQ).")

        need_obj = {
            "title": title,
            "category": cat,
            "description": need_text,
            "quantity_value": qty_val,
            "quantity_unit": qty_unit or "units",
            "frequency": freq or "per month",
            "quantity": f"{int(qty_val) if isinstance(qty_val, float) and qty_val.is_integer() else qty_val} {qty_unit or 'units'} {freq or ''}".strip()
            if qty_val is not None
            else "",
            "delivery_region": region,
            "required_certifications": certs,
            "budget_min": budget["budget_min"],
            "budget_max": budget["budget_max"],
            "budget_unit": budget["budget_unit"],
            "budget_type": budget["budget_type"],
        }

    offer_obj: dict[str, Any] | None = None
    if offer_text:
        o_cat, o_title = _detect_category(offer_text)
        if o_cat == "contract_manufacturing_snacks":
            o_title = "Contract manufacturing of namkeen and snacks"
        o_qty, o_unit, o_freq = _extract_quantity(offer_text)
        o_regions = _extract_all_regions(offer_text)
        o_certs = _extract_certifications(offer_text, o_cat)
        offer_obj = {
            "title": o_title,
            "category": o_cat,
            "description": offer_text,
            "capacity_value": o_qty,
            "capacity_unit": o_unit or "kg",
            "frequency": o_freq or "per month",
            "regions_served": o_regions,
            "certifications": o_certs,
        }
        notes.append(f"Detected spare capacity / offer: {o_title}.")

    # Confidence heuristic based on how many structured fields were captured
    filled = 0
    total_slots = 4
    if need_obj:
        if need_obj["category"] != "general_b2b":
            filled += 1
        if need_obj["quantity_value"] is not None:
            filled += 1
        if need_obj["delivery_region"]:
            filled += 1
        if need_obj["required_certifications"] or need_obj["budget_max"] is not None:
            filled += 1
    elif offer_obj:
        filled = 3

    return {
        "raw_text": raw,
        "need": need_obj,
        "offer": offer_obj,
        "confidence": round(filled / total_slots, 2),
        "notes": notes,
    }
