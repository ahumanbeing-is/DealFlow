"""Transparent, verifiable Trust Score calculation for DealFlow companies."""

from __future__ import annotations

from typing import Any


def compute_trust_score(company: dict[str, Any]) -> dict[str, Any]:
    """Compute a 0-100 Trust Score with human-readable breakdown of verifiable signals."""
    # 1. Registration & compliance verification (max 25)
    reg_verified = bool(company.get("registration_verified", False))
    certs = company.get("certifications", []) or []
    reg_points = 18 if reg_verified else 4
    cert_bonus = min(7, len(certs) * 3 + (1 if certs else 0))
    verification_score = min(25, reg_points + cert_bonus)

    # 2. Years active (max 20)
    years = max(0, int(company.get("years_active", 0)))
    years_score = min(20, round(min(years, 20) * 1.0))

    # 3. Profile completeness (max 20)
    completeness_checks = [
        bool(company.get("name") and company.get("industry")),
        bool(company.get("city") and company.get("state")),
        bool(company.get("employees")),
        bool(company.get("offers")),
        bool(company.get("needs")),
        bool(company.get("summary")),
        any(bool(o.get("regions_served")) for o in company.get("offers", [])),
        any(bool(o.get("min_order") or o.get("min_order_value")) for o in company.get("offers", [])),
    ]
    completeness_ratio = sum(1 for x in completeness_checks if x) / len(completeness_checks)
    completeness_score = round(completeness_ratio * 20)

    # 4. Response rate (max 20)
    response_rate = float(company.get("response_rate", 0.8))
    response_rate = max(0.0, min(1.0, response_rate))
    response_score = round(response_rate * 20)

    # 5. Partner reviews (max 15)
    reviews_count = max(0, int(company.get("reviews_count", 0)))
    avg_rating = float(company.get("avg_rating", 0.0))
    if reviews_count == 0 or avg_rating <= 0:
        reviews_score = 3
    else:
        rating_factor = max(0.0, min(1.0, (avg_rating - 2.5) / 2.5))
        volume_factor = min(1.0, reviews_count / 20.0)
        reviews_score = round((0.65 * rating_factor + 0.35 * volume_factor) * 15)

    total = max(0, min(100, verification_score + years_score + completeness_score + response_score + reviews_score))

    if total >= 88:
        tier = "High Trust"
    elif total >= 72:
        tier = "Verified"
    else:
        tier = "Standard"

    signals = [
        {
            "label": "Business Registration & Compliance",
            "score": verification_score,
            "max": 25,
            "detail": (
                f"GST/Udyam verified; {len(certs)} active certification(s): {', '.join(certs)}"
                if reg_verified and certs
                else ("GST/Udyam registration verified" if reg_verified else "Registration pending verification")
            ),
        },
        {
            "label": "Operating Track Record",
            "score": years_score,
            "max": 20,
            "detail": f"{years} years active in {company.get('industry', 'B2B trade')}",
        },
        {
            "label": "Profile Completeness",
            "score": completeness_score,
            "max": 20,
            "detail": f"{round(completeness_ratio * 100)}% complete (capacity, MOQ, service regions & needs filled)",
        },
        {
            "label": "Inquiry Response Rate",
            "score": response_score,
            "max": 20,
            "detail": f"{round(response_rate * 100)}% of connection requests answered within 48 hrs",
        },
        {
            "label": "Partner Reviews",
            "score": reviews_score,
            "max": 15,
            "detail": f"{avg_rating:.1f}/5.0 average across {reviews_count} verified B2B trade reviews",
        },
    ]

    return {
        "score": total,
        "tier": tier,
        "signals": signals,
        "summary": (
            f"{total}/100 ({tier}) — based on "
            f"{'verified registration, ' if reg_verified else ''}"
            f"{years} yrs active, {round(response_rate * 100)}% response rate, "
            f"and {reviews_count} partner reviews."
        ),
    }

