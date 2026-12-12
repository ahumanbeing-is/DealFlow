"""Fictional B2B company dataset for DealFlow (112 companies, no real personal contact data)."""

from __future__ import annotations

import copy
from typing import Any


def _company_size_tier(employees: int) -> str:
    if employees < 20:
        return "Micro (1-19)"
    if employees < 100:
        return "Small (20-99)"
    if employees < 250:
        return "Medium (100-249)"
    return "Mid-Market (250+)"


def _infer_roles(company: dict[str, Any]) -> list[str]:
    roles: list[str] = []
    if company.get("needs"):
        roles.append("Buyer")
    if company.get("offers"):
        roles.append("Seller")
    # Collaborator if open to partnerships, distribution, co-packing, or has both needs & offers
    text_blob = " ".join(
        [o.get("title", "") + " " + o.get("description", "") for o in company.get("offers", [])]
        + [n.get("title", "") + " " + n.get("description", "") for n in company.get("needs", [])]
    ).lower()
    if any(
        kw in text_blob
        for kw in [
            "partner",
            "co-brand",
            "contract manufacturing",
            "reseller",
            "distributor",
            "co-pack",
            "joint",
            "white label",
            "franchise",
        ]
    ) or (company.get("needs") and company.get("offers")):
        roles.append("Collaborator")
    return roles or ["Buyer"]


# Exact 8 seed companies from specification
SEED_COMPANIES: list[dict[str, Any]] = [
    {
        "id": "c001",
        "name": "Sharma Foods",
        "industry": "Food processing",
        "city": "Bhopal",
        "state": "Madhya Pradesh",
        "employees": 45,
        "years_active": 9,
        "certifications": ["FSSAI"],
        "registration_verified": True,
        "response_rate": 0.94,
        "reviews_count": 14,
        "avg_rating": 4.7,
        "summary": "Regional namkeen and traditional snack manufacturer in Bhopal looking for compliant packaging while monetizing spare fried-snack line capacity.",
        "offers": [
            {
                "id": "o_c001_1",
                "title": "Contract manufacturing of namkeen and snacks",
                "description": "Spare production capacity of 8 tonnes per month on a fried snack line.",
                "category": "contract_manufacturing_snacks",
                "min_order": "500 kg",
                "min_order_value": 500,
                "min_order_unit": "kg",
                "max_capacity_value": 8000,
                "max_capacity_unit": "kg",
                "price_inr_per_unit": [110, 165],
                "price_unit": "kg",
                "regions_served": ["Madhya Pradesh", "Maharashtra", "Chhattisgarh"],
                "certifications": ["FSSAI"],
            }
        ],
        "needs": [
            {
                "id": "n_c001_1",
                "title": "Food-grade printed pouches",
                "description": "Need food-safe pouches, 20k per month, printed, delivery in MP.",
                "category": "printed_food_pouches",
                "quantity": "20000 units per month",
                "quantity_value": 20000,
                "quantity_unit": "units",
                "frequency": "per month",
                "budget_inr_per_unit": [2.5, 4.0],
                "budget_unit": "unit",
                "required_certifications": ["FSSAI"],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c002",
        "name": "Narmada Flexipack",
        "industry": "Packaging",
        "city": "Indore",
        "state": "Madhya Pradesh",
        "employees": 120,
        "years_active": 14,
        "certifications": ["FSSAI", "ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.96,
        "reviews_count": 28,
        "avg_rating": 4.8,
        "summary": "Established flexible laminate and printed food-pouch converter in Indore serving food brands across central and western India.",
        "offers": [
            {
                "id": "o_c002_1",
                "title": "Flexible laminate pouches",
                "description": "Flexible laminate manufacturer, FSSAI compliant, rotogravure printing up to 8 colours.",
                "category": "printed_food_pouches",
                "min_order": "10000 units",
                "min_order_value": 10000,
                "min_order_unit": "units",
                "max_capacity_value": 500000,
                "max_capacity_unit": "units",
                "price_inr_per_unit": [2.8, 5.5],
                "price_unit": "unit",
                "regions_served": ["Madhya Pradesh", "Gujarat", "Rajasthan"],
                "certifications": ["FSSAI", "ISO 9001"],
            }
        ],
        "needs": [
            {
                "id": "n_c002_1",
                "title": "BOPP film supplier",
                "description": "Regular supply of BOPP film, 5 tonnes per month.",
                "category": "bopp_pet_films",
                "quantity": "5 tonnes per month",
                "quantity_value": 5,
                "quantity_unit": "tonnes",
                "frequency": "per month",
                "required_certifications": ["ISO 9001"],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c003",
        "name": "Coastal Pack Solutions",
        "industry": "Packaging",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "employees": 60,
        "years_active": 6,
        "certifications": ["ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.84,
        "reviews_count": 9,
        "avg_rating": 4.2,
        "summary": "Southern FMCG stand-up pouch printer focused on non-food household and personal care sachets.",
        "offers": [
            {
                "id": "o_c003_1",
                "title": "Stand-up pouches and sachets",
                "description": "Printed stand-up pouches for FMCG. No food-contact certification.",
                "category": "printed_food_pouches",
                "min_order": "50000 units",
                "min_order_value": 50000,
                "min_order_unit": "units",
                "max_capacity_value": 400000,
                "max_capacity_unit": "units",
                "price_inr_per_unit": [2.0, 3.5],
                "price_unit": "unit",
                "regions_served": ["Tamil Nadu", "Karnataka", "Kerala"],
                "certifications": ["ISO 9001"],
            }
        ],
        "needs": [
            {
                "id": "n_c003_1",
                "title": "Distributor in North India",
                "description": "Looking for a packaging distributor covering Delhi NCR and Punjab.",
                "category": "packaging_distribution",
                "quantity": "1 partner",
                "quantity_value": 1,
                "quantity_unit": "partner",
                "required_certifications": [],
                "delivery_region": "Delhi",
            }
        ],
    },
    {
        "id": "c004",
        "name": "Malwa Crunch",
        "industry": "Food and beverage (D2C brand)",
        "city": "Ujjain",
        "state": "Madhya Pradesh",
        "employees": 8,
        "years_active": 2,
        "certifications": [],
        "registration_verified": True,
        "response_rate": 0.91,
        "reviews_count": 5,
        "avg_rating": 4.5,
        "summary": "Fast-growing D2C regional snack brand in Ujjain shipping 30,000 online orders monthly and scaling production via FSSAI co-packers.",
        "offers": [
            {
                "id": "o_c004_1",
                "title": "Online snack brand with 30k monthly orders",
                "description": "D2C brand open to co-branded products and bundle partnerships.",
                "category": "d2c_snack_distribution",
                "min_order": "1 partner",
                "min_order_value": 1,
                "min_order_unit": "partner",
                "regions_served": ["Pan India"],
                "certifications": [],
            }
        ],
        "needs": [
            {
                "id": "n_c004_1",
                "title": "Contract manufacturer for fried snacks",
                "description": "Need an FSSAI-licensed unit to make 2 tonnes of namkeen per month under our brand.",
                "category": "contract_manufacturing_snacks",
                "quantity": "2 tonnes per month",
                "quantity_value": 2000,
                "quantity_unit": "kg",
                "frequency": "per month",
                "budget_inr_per_unit": [115, 175],
                "budget_unit": "kg",
                "required_certifications": ["FSSAI"],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c005",
        "name": "Vindhya Logistics",
        "industry": "Logistics",
        "city": "Jabalpur",
        "state": "Madhya Pradesh",
        "employees": 200,
        "years_active": 18,
        "certifications": ["ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.89,
        "reviews_count": 34,
        "avg_rating": 4.6,
        "summary": "Central India part-truckload freight operator running daily ambient cargo corridors across MP, Chhattisgarh, and Vidarbha.",
        "offers": [
            {
                "id": "o_c005_1",
                "title": "Part-truckload freight across central India",
                "description": "Daily routes across MP, Chhattisgarh and Vidarbha. Ambient goods only, no cold chain.",
                "category": "ambient_freight_logistics",
                "min_order": "200 kg",
                "min_order_value": 200,
                "min_order_unit": "kg",
                "regions_served": ["Madhya Pradesh", "Chhattisgarh", "Maharashtra"],
                "certifications": ["ISO 9001"],
            }
        ],
        "needs": [
            {
                "id": "n_c005_1",
                "title": "Fleet tracking software",
                "description": "GPS tracking and route planning for 80 vehicles.",
                "category": "fleet_tracking_saas",
                "quantity": "80 vehicles",
                "quantity_value": 80,
                "quantity_unit": "vehicles",
                "frequency": "per month",
                "budget_inr_per_month": [40000, 90000],
                "required_certifications": [],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c006",
        "name": "RouteGrid Technologies",
        "industry": "Software (SaaS)",
        "city": "Pune",
        "state": "Maharashtra",
        "employees": 30,
        "years_active": 4,
        "certifications": ["ISO 27001"],
        "registration_verified": True,
        "response_rate": 0.95,
        "reviews_count": 16,
        "avg_rating": 4.7,
        "summary": "Logistics SaaS builder offering GPS fleet telematics, route optimization, and driver mobile apps.",
        "offers": [
            {
                "id": "o_c006_1",
                "title": "Fleet tracking and route optimisation platform",
                "description": "GPS tracking, route planning and driver app. Priced per vehicle per month.",
                "category": "fleet_tracking_saas",
                "min_order": "10 vehicles",
                "min_order_value": 10,
                "min_order_unit": "vehicles",
                "price_inr_per_vehicle_per_month": [600, 1100],
                "regions_served": ["Pan India"],
                "certifications": ["ISO 27001"],
            }
        ],
        "needs": [
            {
                "id": "n_c006_1",
                "title": "Reseller partners in tier-2 cities",
                "description": "Looking for IT resellers with logistics clients in MP, UP and Rajasthan.",
                "category": "saas_reseller_partner",
                "quantity": "3 partners",
                "quantity_value": 3,
                "quantity_unit": "partners",
                "required_certifications": [],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c007",
        "name": "Deccan Distributors",
        "industry": "FMCG distribution",
        "city": "Hyderabad",
        "state": "Telangana",
        "employees": 75,
        "years_active": 21,
        "certifications": [],
        "registration_verified": True,
        "response_rate": 0.88,
        "reviews_count": 31,
        "avg_rating": 4.5,
        "summary": "Established general-trade FMCG distributor reaching 4,000+ retail stores across Telangana and Andhra Pradesh.",
        "offers": [
            {
                "id": "o_c007_1",
                "title": "FMCG distribution to 4,000 retail outlets",
                "description": "General trade distribution for packaged food brands in Telangana and Andhra Pradesh.",
                "category": "fmcg_retail_distribution",
                "min_order": "1 brand",
                "min_order_value": 1,
                "min_order_unit": "brand",
                "regions_served": ["Telangana", "Andhra Pradesh"],
                "certifications": [],
            }
        ],
        "needs": [
            {
                "id": "n_c007_1",
                "title": "New packaged snack brands",
                "description": "Want regional snack brands with FSSAI licence and at least 6 SKUs to add to our range.",
                "category": "packaged_snack_supply",
                "quantity": "6 SKUs",
                "quantity_value": 6,
                "quantity_unit": "SKUs",
                "required_certifications": ["FSSAI"],
                "delivery_region": "Telangana",
            }
        ],
    },
    {
        "id": "c008",
        "name": "PolyFilm Industries",
        "industry": "Plastics and films",
        "city": "Vadodara",
        "state": "Gujarat",
        "employees": 340,
        "years_active": 26,
        "certifications": ["ISO 9001", "ISO 14001"],
        "registration_verified": True,
        "response_rate": 0.92,
        "reviews_count": 47,
        "avg_rating": 4.8,
        "summary": "Large-scale BOPP and PET packaging film manufacturer dispatching across western and central India.",
        "offers": [
            {
                "id": "o_c008_1",
                "title": "BOPP and PET films",
                "description": "Manufacturer of BOPP and PET films for flexible packaging. Dispatch across western and central India.",
                "category": "bopp_pet_films",
                "min_order": "2 tonnes",
                "min_order_value": 2,
                "min_order_unit": "tonnes",
                "max_capacity_value": 200,
                "max_capacity_unit": "tonnes",
                "price_inr_per_unit": [145000, 175000],
                "price_unit": "tonne",
                "regions_served": ["Gujarat", "Maharashtra", "Madhya Pradesh", "Rajasthan"],
                "certifications": ["ISO 9001", "ISO 14001"],
            }
        ],
        "needs": [
            {
                "id": "n_c008_1",
                "title": "Industrial solar installation",
                "description": "Rooftop solar of 500 kW for the Vadodara plant.",
                "category": "industrial_solar_epc",
                "quantity": "500 kW",
                "quantity_value": 500,
                "quantity_unit": "kW",
                "budget_inr": [20000000, 26000000],
                "required_certifications": ["ISO 9001"],
                "delivery_region": "Gujarat",
            }
        ],
    },
]


# Curated high-signal companies (c009 - c028) for rich demo scenarios & edge-case hard-rule testing
CURATED_COMPANIES: list[dict[str, Any]] = [
    {
        "id": "c009",
        "name": "Satpura Print & Pack",
        "industry": "Packaging",
        "city": "Bhopal",
        "state": "Madhya Pradesh",
        "employees": 54,
        "years_active": 11,
        "certifications": ["FSSAI", "ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.91,
        "reviews_count": 19,
        "avg_rating": 4.6,
        "summary": "Bhopal-based food pouch converter specializing in stand-up barrier pouches and snack wrappers for regional food processors.",
        "offers": [
            {
                "id": "o_c009_1",
                "title": "Food-safe laminated & printed pouches",
                "description": "Food-grade multilayer printed pouches, centre-seal and stand-up zipper formats, FSSAI compliant.",
                "category": "printed_food_pouches",
                "min_order": "15000 units",
                "min_order_value": 15000,
                "min_order_unit": "units",
                "max_capacity_value": 250000,
                "max_capacity_unit": "units",
                "price_inr_per_unit": [3.0, 4.6],
                "price_unit": "unit",
                "regions_served": ["Madhya Pradesh", "Chhattisgarh"],
                "certifications": ["FSSAI", "ISO 9001"],
            }
        ],
        "needs": [
            {
                "id": "n_c009_1",
                "title": "Corrugated master cartons",
                "description": "5-ply corrugated shipping cartons, 4,000 boxes per month delivered in Bhopal.",
                "category": "corrugated_boxes",
                "quantity": "4000 boxes per month",
                "quantity_value": 4000,
                "quantity_unit": "boxes",
                "frequency": "per month",
                "budget_inr_per_unit": [28, 42],
                "budget_unit": "box",
                "required_certifications": ["ISO 9001"],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c010",
        "name": "Sabarmati Pouches Pvt Ltd",
        "industry": "Packaging",
        "city": "Ahmedabad",
        "state": "Gujarat",
        "employees": 165,
        "years_active": 15,
        "certifications": ["FSSAI", "GMP", "ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.90,
        "reviews_count": 23,
        "avg_rating": 4.6,
        "summary": "Pan-India food packaging manufacturer producing printed namkeen, spice, and dry-fruit laminate pouches.",
        "offers": [
            {
                "id": "o_c010_1",
                "title": "Printed food-grade barrier pouches",
                "description": "High-barrier nitrogen-flushable snack pouches with FSSAI and GMP compliance, Pan-India dispatch.",
                "category": "printed_food_pouches",
                "min_order": "12000 units",
                "min_order_value": 12000,
                "min_order_unit": "units",
                "max_capacity_value": 600000,
                "max_capacity_unit": "units",
                "price_inr_per_unit": [2.7, 4.4],
                "price_unit": "unit",
                "regions_served": ["Pan India"],
                "certifications": ["FSSAI", "GMP", "ISO 9001"],
            }
        ],
        "needs": [
            {
                "id": "n_c010_1",
                "title": "Food-grade printing inks and solvents",
                "description": "Low-migration toluene-free rotogravure inks, 3 tonnes per month.",
                "category": "printing_inks",
                "quantity": "3 tonnes per month",
                "quantity_value": 3,
                "quantity_unit": "tonnes",
                "frequency": "per month",
                "required_certifications": ["ISO 9001"],
                "delivery_region": "Gujarat",
            }
        ],
    },
    {
        "id": "c011",
        "name": "Chambal PackTech",
        "industry": "Packaging",
        "city": "Gwalior",
        "state": "Madhya Pradesh",
        "employees": 42,
        "years_active": 7,
        "certifications": ["FSSAI"],
        "registration_verified": True,
        "response_rate": 0.85,
        "reviews_count": 11,
        "avg_rating": 4.3,
        "summary": "Gwalior flexible pouch converter serving regional snack and pulse brands across MP and UP.",
        "offers": [
            {
                "id": "o_c011_1",
                "title": "Printed food snack pouches",
                "description": "3-layer MET-PET printed pouches for namkeen and biscuits, FSSAI food-contact certified.",
                "category": "printed_food_pouches",
                "min_order": "20000 units",
                "min_order_value": 20000,
                "min_order_unit": "units",
                "max_capacity_value": 180000,
                "max_capacity_unit": "units",
                "price_inr_per_unit": [3.4, 5.1],
                "price_unit": "unit",
                "regions_served": ["Madhya Pradesh", "Uttar Pradesh"],
                "certifications": ["FSSAI"],
            }
        ],
        "needs": [
            {
                "id": "n_c011_1",
                "title": "Part-truckload freight from Gwalior",
                "description": "Reliable ambient road transport across MP and UP.",
                "category": "ambient_freight_logistics",
                "quantity": "500 kg per week",
                "quantity_value": 500,
                "quantity_unit": "kg",
                "required_certifications": [],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c012",
        "name": "Konkan Flexibles",
        "industry": "Packaging",
        "city": "Mumbai",
        "state": "Maharashtra",
        "employees": 95,
        "years_active": 12,
        "certifications": ["ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.86,
        "reviews_count": 15,
        "avg_rating": 4.4,
        "summary": "Industrial and detergent flexible pouch printer in Mumbai. Does not hold FSSAI food-contact certification.",
        "offers": [
            {
                "id": "o_c012_1",
                "title": "Printed industrial & detergent pouches",
                "description": "Printed laminated pouches for detergents and hardware. Not FSSAI certified.",
                "category": "printed_food_pouches",
                "min_order": "15000 units",
                "min_order_value": 15000,
                "min_order_unit": "units",
                "price_inr_per_unit": [2.2, 3.8],
                "price_unit": "unit",
                "regions_served": ["Maharashtra", "Goa"],
                "certifications": ["ISO 9001"],
            }
        ],
        "needs": [],
    },
    {
        "id": "c013",
        "name": "Doaba Pouch Works",
        "industry": "Packaging",
        "city": "Ludhiana",
        "state": "Punjab",
        "employees": 110,
        "years_active": 10,
        "certifications": ["FSSAI", "ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.87,
        "reviews_count": 17,
        "avg_rating": 4.5,
        "summary": "High-volume North India food pouch printer with 35,000 unit minimum order runs.",
        "offers": [
            {
                "id": "o_c013_1",
                "title": "High-volume food-grade pouches",
                "description": "FSSAI-compliant printed pouches for high-volume flour and snack brands.",
                "category": "printed_food_pouches",
                "min_order": "35000 units",
                "min_order_value": 35000,
                "min_order_unit": "units",
                "price_inr_per_unit": [2.4, 3.7],
                "price_unit": "unit",
                "regions_served": ["Punjab", "Haryana", "Delhi"],
                "certifications": ["FSSAI", "ISO 9001"],
            }
        ],
        "needs": [],
    },
    {
        "id": "c014",
        "name": "Kaveri Laminates",
        "industry": "Packaging",
        "city": "Bengaluru",
        "state": "Karnataka",
        "employees": 78,
        "years_active": 8,
        "certifications": ["FSSAI"],
        "registration_verified": True,
        "response_rate": 0.89,
        "reviews_count": 12,
        "avg_rating": 4.5,
        "summary": "South India coffee and snack pouch specialist serving Karnataka and Tamil Nadu.",
        "offers": [
            {
                "id": "o_c014_1",
                "title": "Printed barrier pouches for coffee & snacks",
                "description": "FSSAI-certified printed foil pouches with fast turnaround in South India.",
                "category": "printed_food_pouches",
                "min_order": "10000 units",
                "min_order_value": 10000,
                "min_order_unit": "units",
                "price_inr_per_unit": [2.9, 4.3],
                "price_unit": "unit",
                "regions_served": ["Karnataka", "Tamil Nadu"],
                "certifications": ["FSSAI"],
            }
        ],
        "needs": [],
    },
    {
        "id": "c015",
        "name": "Betwa Bites D2C",
        "industry": "Food and beverage (D2C brand)",
        "city": "Bhopal",
        "state": "Madhya Pradesh",
        "employees": 14,
        "years_active": 3,
        "certifications": ["FSSAI"],
        "registration_verified": True,
        "response_rate": 0.93,
        "reviews_count": 8,
        "avg_rating": 4.6,
        "summary": "Bhopal modern-trade and e-commerce snack brand seeking local FSSAI contract manufacturing for fried and spiced namkeen.",
        "offers": [
            {
                "id": "o_c015_1",
                "title": "Modern trade & e-commerce snack distribution",
                "description": "Access to 120 modern trade shelves in MP plus marketplace operations for co-branded snack lines.",
                "category": "d2c_snack_distribution",
                "min_order": "1 partner",
                "min_order_value": 1,
                "min_order_unit": "partner",
                "regions_served": ["Madhya Pradesh", "Maharashtra"],
                "certifications": ["FSSAI"],
            }
        ],
        "needs": [
            {
                "id": "n_c015_1",
                "title": "Namkeen contract manufacturing partner",
                "description": "Need 1.5 tonnes/month of FSSAI-compliant fried namkeen production in Bhopal or Indore.",
                "category": "contract_manufacturing_snacks",
                "quantity": "1500 kg per month",
                "quantity_value": 1500,
                "quantity_unit": "kg",
                "frequency": "per month",
                "budget_inr_per_unit": [120, 170],
                "budget_unit": "kg",
                "required_certifications": ["FSSAI"],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c016",
        "name": "Maratha Munchies",
        "industry": "Food processing",
        "city": "Nagpur",
        "state": "Maharashtra",
        "employees": 28,
        "years_active": 5,
        "certifications": ["FSSAI"],
        "registration_verified": True,
        "response_rate": 0.88,
        "reviews_count": 10,
        "avg_rating": 4.4,
        "summary": "Vidarbha packaged snack marketer expanding SKU line through third-party fried snack contract manufacturing.",
        "offers": [
            {
                "id": "o_c016_1",
                "title": "Vidarbha retail snack distribution",
                "description": "Wholesale network covering 1,100 grocers in Nagpur and Amravati.",
                "category": "fmcg_retail_distribution",
                "min_order": "1 brand",
                "min_order_value": 1,
                "min_order_unit": "brand",
                "regions_served": ["Maharashtra"],
                "certifications": ["FSSAI"],
            }
        ],
        "needs": [
            {
                "id": "n_c016_1",
                "title": "Third-party fried snack co-packer",
                "description": "Looking for 3 tonnes/month namkeen and sev contract manufacturing delivered to Nagpur.",
                "category": "contract_manufacturing_snacks",
                "quantity": "3000 kg per month",
                "quantity_value": 3000,
                "quantity_unit": "kg",
                "frequency": "per month",
                "budget_inr_per_unit": [110, 160],
                "budget_unit": "kg",
                "required_certifications": ["FSSAI"],
                "delivery_region": "Maharashtra",
            }
        ],
    },
    {
        "id": "c017",
        "name": "Bundelkhand Organic Snacks",
        "industry": "Food processing",
        "city": "Sagar",
        "state": "Madhya Pradesh",
        "employees": 22,
        "years_active": 4,
        "certifications": ["FSSAI"],
        "registration_verified": True,
        "response_rate": 0.90,
        "reviews_count": 7,
        "avg_rating": 4.5,
        "summary": "Millet and pulse-based snack startup in Sagar looking for fried/extruded contract manufacturing and supplying clean besan flour.",
        "offers": [
            {
                "id": "o_c017_1",
                "title": "Milled chana besan & spice premixes",
                "description": "Bulk FSSAI-certified chana besan and snack masala blends, 10 tonnes/month capacity.",
                "category": "food_ingredients_spices",
                "min_order": "500 kg",
                "min_order_value": 500,
                "min_order_unit": "kg",
                "price_inr_per_unit": [78, 96],
                "price_unit": "kg",
                "regions_served": ["Madhya Pradesh", "Uttar Pradesh"],
                "certifications": ["FSSAI"],
            }
        ],
        "needs": [
            {
                "id": "n_c017_1",
                "title": "Snack contract manufacturing line",
                "description": "Require 1 tonne/month FSSAI fried namkeen job-work in Madhya Pradesh.",
                "category": "contract_manufacturing_snacks",
                "quantity": "1000 kg per month",
                "quantity_value": 1000,
                "quantity_unit": "kg",
                "frequency": "per month",
                "budget_inr_per_unit": [115, 165],
                "budget_unit": "kg",
                "required_certifications": ["FSSAI"],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c018",
        "name": "Indore CorruBox Pvt Ltd",
        "industry": "Packaging",
        "city": "Indore",
        "state": "Madhya Pradesh",
        "employees": 68,
        "years_active": 13,
        "certifications": ["ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.93,
        "reviews_count": 22,
        "avg_rating": 4.7,
        "summary": "Automated corrugated shipping carton factory in Pithampur industrial area serving FMCG and pharma plants.",
        "offers": [
            {
                "id": "o_c018_1",
                "title": "3-ply and 5-ply corrugated boxes",
                "description": "Printed master shipping cartons for food and FMCG packs.",
                "category": "corrugated_boxes",
                "min_order": "1000 boxes",
                "min_order_value": 1000,
                "min_order_unit": "boxes",
                "price_inr_per_unit": [26, 44],
                "price_unit": "box",
                "regions_served": ["Madhya Pradesh", "Gujarat", "Maharashtra"],
                "certifications": ["ISO 9001"],
            }
        ],
        "needs": [
            {
                "id": "n_c018_1",
                "title": "Kraft paper reels",
                "description": "Virgin and recycled kraft paper reels, 25 tonnes/month.",
                "category": "kraft_paper_raw",
                "quantity": "25 tonnes per month",
                "quantity_value": 25,
                "quantity_unit": "tonnes",
                "required_certifications": [],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c019",
        "name": "SunPeak Solar EPC",
        "industry": "Renewable energy",
        "city": "Ahmedabad",
        "state": "Gujarat",
        "employees": 140,
        "years_active": 9,
        "certifications": ["ISO 9001", "ISO 14001"],
        "registration_verified": True,
        "response_rate": 0.94,
        "reviews_count": 26,
        "avg_rating": 4.8,
        "summary": "Commercial and industrial rooftop solar EPC executing 100 kW to 2 MW factory installations across western India.",
        "offers": [
            {
                "id": "o_c019_1",
                "title": "Industrial rooftop solar EPC",
                "description": "Turnkey industrial solar power plants from 100 kW to 2 MW with net-metering support.",
                "category": "industrial_solar_epc",
                "min_order": "100 kW",
                "min_order_value": 100,
                "min_order_unit": "kW",
                "price_inr_per_unit": [40000, 48000],
                "price_unit": "kW",
                "regions_served": ["Gujarat", "Maharashtra", "Rajasthan", "Madhya Pradesh"],
                "certifications": ["ISO 9001", "ISO 14001"],
            }
        ],
        "needs": [
            {
                "id": "n_c019_1",
                "title": "Logistics for solar panels",
                "description": "Dedicated flatbed & PTL transport across Gujarat and MP.",
                "category": "ambient_freight_logistics",
                "quantity": "10 tonnes per month",
                "quantity_value": 10,
                "quantity_unit": "tonnes",
                "required_certifications": ["ISO 9001"],
                "delivery_region": "Gujarat",
            }
        ],
    },
    {
        "id": "c020",
        "name": "Central ColdChain Express",
        "industry": "Logistics",
        "city": "Indore",
        "state": "Madhya Pradesh",
        "employees": 85,
        "years_active": 10,
        "certifications": ["ISO 9001", "FSSAI"],
        "registration_verified": True,
        "response_rate": 0.91,
        "reviews_count": 18,
        "avg_rating": 4.6,
        "summary": "Temperature-controlled reefer trucks for dairy, frozen foods, and pharmaceuticals across central India.",
        "offers": [
            {
                "id": "o_c020_1",
                "title": "Refrigerated cold-chain transport",
                "description": "Chilled (-18C to +4C) reefer fleet with FSSAI compliance across MP, MH, and GJ.",
                "category": "cold_chain_logistics",
                "min_order": "500 kg",
                "min_order_value": 500,
                "min_order_unit": "kg",
                "regions_served": ["Madhya Pradesh", "Maharashtra", "Gujarat"],
                "certifications": ["ISO 9001", "FSSAI"],
            }
        ],
        "needs": [
            {
                "id": "n_c020_1",
                "title": "GPS & temperature telematics software",
                "description": "Fleet tracking with live temperature sensor alerts for 45 reefer trucks.",
                "category": "fleet_tracking_saas",
                "quantity": "45 vehicles",
                "quantity_value": 45,
                "quantity_unit": "vehicles",
                "budget_inr_per_month": [25000, 55000],
                "required_certifications": [],
                "delivery_region": "Madhya Pradesh",
            }
        ],
    },
    {
        "id": "c113",
        "name": "Charminar Savouries",
        "industry": "Food processing",
        "city": "Hyderabad",
        "state": "Telangana",
        "employees": 48,
        "years_active": 8,
        "certifications": ["FSSAI", "ISO 9001"],
        "registration_verified": True,
        "response_rate": 0.92,
        "reviews_count": 14,
        "avg_rating": 4.6,
        "summary": "Hyderabad packaged snack brand producing 10 regional namkeen and millet-chips SKUs seeking retail distribution.",
        "offers": [
            {
                "id": "o_c113_1",
                "title": "Packaged regional snack range (10 SKUs)",
                "description": "FSSAI-certified packaged namkeen and crisp snacks in 10 fast-moving SKUs ready for general trade.",
                "category": "packaged_snack_supply",
                "min_order": "6 SKUs",
                "min_order_value": 6,
                "min_order_unit": "SKUs",
                "price_inr_per_unit": [110, 185],
                "price_unit": "case",
                "regions_served": ["Telangana", "Andhra Pradesh", "Karnataka"],
                "certifications": ["FSSAI", "ISO 9001"],
            }
        ],
        "needs": [
            {
                "id": "n_c113_1",
                "title": "FMCG retail distribution across Telangana",
                "description": "Looking for general trade distributors reaching kirana stores in Telangana.",
                "category": "fmcg_retail_distribution",
                "quantity": "1 partner",
                "quantity_value": 1,
                "quantity_unit": "partner",
                "required_certifications": [],
                "delivery_region": "Telangana",
            }
        ],
    },
]


def _generate_synthetic_companies() -> list[dict[str, Any]]:
    """Deterministically generate 92 additional fictional companies (c021 - c112) across India."""
    templates = [
        {
            "industry": "Packaging",
            "offer_title": "Food-grade printed pouches & rolls",
            "offer_desc": "Printed flexible pouches and laminate rolls for snack, tea, and spice packs.",
            "offer_cat": "printed_food_pouches",
            "need_title": "BOPP and PET packaging films",
            "need_desc": "Monthly BOPP/MET-PET film procurement for rotogravure lamination.",
            "need_cat": "bopp_pet_films",
            "certs": ["FSSAI", "ISO 9001"],
            "min_order_val": 15000,
            "min_order_unit": "units",
            "price_range": [2.8, 4.9],
            "price_unit": "unit",
            "need_qty": 4,
            "need_unit": "tonnes",
        },
        {
            "industry": "Packaging",
            "offer_title": "Corrugated shipping cartons & dividers",
            "offer_desc": "Custom printed 3-ply and 5-ply corrugated boxes for FMCG and e-commerce.",
            "offer_cat": "corrugated_boxes",
            "need_title": "Kraft paper reels",
            "need_desc": "Recycled and semi-kraft paper reels for corrugation.",
            "need_cat": "kraft_paper_raw",
            "certs": ["ISO 9001"],
            "min_order_val": 1000,
            "min_order_unit": "boxes",
            "price_range": [24, 48],
            "price_unit": "box",
            "need_qty": 15,
            "need_unit": "tonnes",
        },
        {
            "industry": "Food processing",
            "offer_title": "Contract manufacturing of extruded & roasted snacks",
            "offer_desc": "FSSAI-certified automated snack line with spare monthly capacity for private label.",
            "offer_cat": "contract_manufacturing_snacks",
            "need_title": "Food-grade printed pouches",
            "need_desc": "Printed barrier pouches for retail snack packs.",
            "need_cat": "printed_food_pouches",
            "certs": ["FSSAI", "GMP"],
            "min_order_val": 500,
            "min_order_unit": "kg",
            "price_range": [115, 175],
            "price_unit": "kg",
            "need_qty": 25000,
            "need_unit": "units",
        },
        {
            "industry": "Food and beverage (D2C brand)",
            "offer_title": "D2C & marketplace packaged food distribution",
            "offer_desc": "Fast-growing regional food brand open to co-branded snack bundles.",
            "offer_cat": "d2c_snack_distribution",
            "need_title": "Contract manufacturer for packaged snacks",
            "need_desc": "Seeking FSSAI-compliant co-packer for 2 tonnes/month savoury snacks.",
            "need_cat": "contract_manufacturing_snacks",
            "certs": ["FSSAI"],
            "min_order_val": 1,
            "min_order_unit": "partner",
            "price_range": [120, 180],
            "price_unit": "kg",
            "need_qty": 2000,
            "need_unit": "kg",
        },
        {
            "industry": "Logistics",
            "offer_title": "Regional PTL & full-truckload freight",
            "offer_desc": "Scheduled B2B parcel and palletized road freight with POD tracking.",
            "offer_cat": "ambient_freight_logistics",
            "need_title": "Fleet tracking and route software",
            "need_desc": "GPS telematics and fuel monitoring platform for commercial trucks.",
            "need_cat": "fleet_tracking_saas",
            "certs": ["ISO 9001"],
            "min_order_val": 250,
            "min_order_unit": "kg",
            "price_range": [6, 14],
            "price_unit": "kg",
            "need_qty": 40,
            "need_unit": "vehicles",
        },
        {
            "industry": "Software (SaaS)",
            "offer_title": "GPS fleet & dispatch management SaaS",
            "offer_desc": "Cloud fleet tracking, route optimization, and automated e-way bill integration.",
            "offer_cat": "fleet_tracking_saas",
            "need_title": "Regional channel & reseller partners",
            "need_desc": "Seeking IT integrators with transport and manufacturing accounts.",
            "need_cat": "saas_reseller_partner",
            "certs": ["ISO 27001"],
            "min_order_val": 10,
            "min_order_unit": "vehicles",
            "price_range": [550, 1050],
            "price_unit": "vehicle",
            "need_qty": 2,
            "need_unit": "partners",
        },
        {
            "industry": "FMCG distribution",
            "offer_title": "General trade & kirana retail distribution",
            "offer_desc": "Multi-district FMCG stockist supplying 2,500+ retail outlets.",
            "offer_cat": "fmcg_retail_distribution",
            "need_title": "Regional packaged snack and beverage brands",
            "need_desc": "Need FSSAI-certified packaged snack brands with strong margins.",
            "need_cat": "packaged_snack_supply",
            "certs": [],
            "min_order_val": 1,
            "min_order_unit": "brand",
            "price_range": [100, 200],
            "price_unit": "case",
            "need_qty": 6,
            "need_unit": "SKUs",
        },
        {
            "industry": "Plastics and films",
            "offer_title": "BOPP, CPP, and MET-PET packaging films",
            "offer_desc": "Co-extruded BOPP and metallized PET jumbo rolls for converters.",
            "offer_cat": "bopp_pet_films",
            "need_title": "Industrial rooftop solar installation",
            "need_desc": "Grid-tied industrial solar plant to lower extrusion line power cost.",
            "need_cat": "industrial_solar_epc",
            "certs": ["ISO 9001", "ISO 14001"],
            "min_order_val": 2,
            "min_order_unit": "tonnes",
            "price_range": [142000, 178000],
            "price_unit": "tonne",
            "need_qty": 300,
            "need_unit": "kW",
        },
        {
            "industry": "Food ingredients",
            "offer_title": "Bulk spice blends, besan & edible oils",
            "offer_desc": "Cleaned, lab-tested gram flour, chilli/turmeric powders, and snack seasonings.",
            "offer_cat": "food_ingredients_spices",
            "need_title": "Part-truckload ambient logistics",
            "need_desc": "Weekly bagged ingredient dispatch to snack and food units.",
            "need_cat": "ambient_freight_logistics",
            "certs": ["FSSAI", "ISO 9001"],
            "min_order_val": 500,
            "min_order_unit": "kg",
            "price_range": [75, 190],
            "price_unit": "kg",
            "need_qty": 2000,
            "need_unit": "kg",
        },
        {
            "industry": "Renewable energy",
            "offer_title": "Commercial & factory solar EPC",
            "offer_desc": "Turnkey industrial rooftop solar engineering, procurement, and O&M.",
            "offer_cat": "industrial_solar_epc",
            "need_title": "Corrugated packaging for inverters & spares",
            "need_desc": "Heavy-duty 5-ply export cartons for solar equipment.",
            "need_cat": "corrugated_boxes",
            "certs": ["ISO 9001", "ISO 14001"],
            "min_order_val": 100,
            "min_order_unit": "kW",
            "price_range": [39000, 47000],
            "price_unit": "kW",
            "need_qty": 1500,
            "need_unit": "boxes",
        },
        {
            "industry": "Warehousing & cold storage",
            "offer_title": "FSSAI ambient & cold warehousing",
            "offer_desc": "Palletized storage, order fulfillment, and batch-tracked inventory.",
            "offer_cat": "cold_chain_logistics",
            "need_title": "Corrugated master cartons",
            "need_desc": "Repacking master boxes for e-commerce fulfillment.",
            "need_cat": "corrugated_boxes",
            "certs": ["FSSAI", "ISO 9001"],
            "min_order_val": 500,
            "min_order_unit": "kg",
            "price_range": [12, 22],
            "price_unit": "kg",
            "need_qty": 2000,
            "need_unit": "boxes",
        },
        {
            "industry": "Chemicals & inks",
            "offer_title": "Food-safe rotogravure printing inks",
            "offer_desc": "Toluene-free, low-migration flexo and gravure inks for food laminates.",
            "offer_cat": "printing_inks",
            "need_title": "Ambient road freight across western & central India",
            "need_desc": "Drummed ink transport with ISO-certified carriers.",
            "need_cat": "ambient_freight_logistics",
            "certs": ["ISO 9001", "ISO 14001"],
            "min_order_val": 500,
            "min_order_unit": "kg",
            "price_range": [260, 390],
            "price_unit": "kg",
            "need_qty": 1500,
            "need_unit": "kg",
        },
    ]

    city_states = [
        ("Indore", "Madhya Pradesh", ["Madhya Pradesh", "Maharashtra", "Gujarat"]),
        ("Bhopal", "Madhya Pradesh", ["Madhya Pradesh", "Chhattisgarh"]),
        ("Ujjain", "Madhya Pradesh", ["Madhya Pradesh", "Rajasthan"]),
        ("Jabalpur", "Madhya Pradesh", ["Madhya Pradesh", "Chhattisgarh"]),
        ("Gwalior", "Madhya Pradesh", ["Madhya Pradesh", "Uttar Pradesh"]),
        ("Ahmedabad", "Gujarat", ["Gujarat", "Maharashtra", "Madhya Pradesh", "Rajasthan"]),
        ("Surat", "Gujarat", ["Gujarat", "Maharashtra"]),
        ("Vadodara", "Gujarat", ["Gujarat", "Madhya Pradesh", "Maharashtra"]),
        ("Pune", "Maharashtra", ["Maharashtra", "Madhya Pradesh", "Karnataka"]),
        ("Nagpur", "Maharashtra", ["Maharashtra", "Madhya Pradesh", "Chhattisgarh"]),
        ("Nashik", "Maharashtra", ["Maharashtra", "Gujarat"]),
        ("Jaipur", "Rajasthan", ["Rajasthan", "Madhya Pradesh", "Delhi"]),
        ("Raipur", "Chhattisgarh", ["Chhattisgarh", "Madhya Pradesh", "Odisha"]),
        ("Hyderabad", "Telangana", ["Telangana", "Andhra Pradesh", "Karnataka"]),
        ("Bengaluru", "Karnataka", ["Karnataka", "Tamil Nadu", "Telangana"]),
        ("Chennai", "Tamil Nadu", ["Tamil Nadu", "Kerala", "Andhra Pradesh"]),
        ("Noida", "Uttar Pradesh", ["Uttar Pradesh", "Delhi", "Haryana"]),
        ("Ludhiana", "Punjab", ["Punjab", "Haryana", "Delhi"]),
        ("Kolkata", "West Bengal", ["West Bengal", "Odisha", "Bihar"]),
        ("Kochi", "Kerala", ["Kerala", "Tamil Nadu"]),
    ]

    prefixes = [
        "Aravali", "Mahakoshal", "Shivalik", "Narmada Valley", "Godavari",
        "Kaveri Basin", "Tapti", "Chambal", "Vindhyachal", "Saurashtra",
        "Sahyadri", "Deccan Crest", "Malabar", "Nilgiri", "Satluj",
        "Gomti", "Mahanadi", "Brahma", "Konkan Crest", "Bhoj",
        "Udaipur", "Pithampur", "Mandideep", "Sanand", "Chakan",
    ]
    suffixes = [
        "Enterprises", "Industries", "Solutions", "Packers", "Systems",
        "Ventures", "Agro Foods", "Converters", "Logistics", "Works",
        "Tech", "Traders",
    ]

    generated: list[dict[str, Any]] = []
    for idx in range(92):  # c021 to c112 -> total 112 companies
        cid = f"c{21 + idx:03d}"
        tpl = templates[idx % len(templates)]
        city, state, regions = city_states[(idx * 3 + 1) % len(city_states)]
        prefix = prefixes[(idx * 5 + 2) % len(prefixes)]
        suffix = suffixes[(idx * 7 + 3) % len(suffixes)]
        name = f"{prefix} {suffix}"
        if any(c["name"] == name for c in generated):
            name = f"{prefix} {city} {suffix}"

        # Deterministic variety in certs, MOQ, and Pan-India coverage
        certs = list(tpl["certs"])
        # Ensure some packaging companies intentionally lack FSSAI or have high MOQ
        # so hard-requirement filtering catches real edge cases cleanly
        min_order_val = tpl["min_order_val"]
        served = list(regions)
        if tpl["offer_cat"] == "printed_food_pouches":
            if idx % 4 == 0:
                certs = ["ISO 9001"]  # intentionally non-FSSAI
            elif idx % 5 == 0:
                min_order_val = 45000  # intentionally high MOQ > 20,000
            elif idx % 7 == 0:
                served = ["Pan India"]

        employees = [12, 24, 38, 55, 80, 115, 160, 220, 310][(idx * 3) % 9]
        years_active = 2 + ((idx * 3 + 1) % 22)
        response_rate = round(0.76 + ((idx * 7) % 22) / 100.0, 2)
        reviews_count = 3 + ((idx * 5) % 38)
        avg_rating = round(4.1 + ((idx * 3) % 8) / 10.0, 1)

        offer_obj: dict[str, Any] = {
            "id": f"o_{cid}_1",
            "title": tpl["offer_title"],
            "description": f"{tpl['offer_desc']} Operating out of {city}, {state}.",
            "category": tpl["offer_cat"],
            "min_order": f"{min_order_val} {tpl['min_order_unit']}",
            "min_order_value": min_order_val,
            "min_order_unit": tpl["min_order_unit"],
            "price_inr_per_unit": list(tpl["price_range"]),
            "price_unit": tpl["price_unit"],
            "regions_served": served,
            "certifications": certs,
        }
        if tpl["offer_cat"] == "fleet_tracking_saas":
            offer_obj["price_inr_per_vehicle_per_month"] = list(tpl["price_range"])
            offer_obj["regions_served"] = ["Pan India"]

        need_req_certs = ["FSSAI"] if tpl["need_cat"] in ("printed_food_pouches", "contract_manufacturing_snacks", "packaged_snack_supply") else []
        if tpl["need_cat"] in ("bopp_pet_films", "industrial_solar_epc"):
            need_req_certs = ["ISO 9001"]

        need_obj: dict[str, Any] = {
            "id": f"n_{cid}_1",
            "title": tpl["need_title"],
            "description": f"{tpl['need_desc']} Delivery required in {state}.",
            "category": tpl["need_cat"],
            "quantity": f"{tpl['need_qty']} {tpl['need_unit']} per month",
            "quantity_value": tpl["need_qty"],
            "quantity_unit": tpl["need_unit"],
            "frequency": "per month",
            "required_certifications": need_req_certs,
            "delivery_region": state,
        }
        if tpl["need_cat"] == "fleet_tracking_saas":
            need_obj["budget_inr_per_month"] = [25000, 65000]
        elif tpl["need_cat"] == "printed_food_pouches":
            need_obj["budget_inr_per_unit"] = [2.6, 4.5]
            need_obj["budget_unit"] = "unit"
        elif tpl["need_cat"] == "contract_manufacturing_snacks":
            need_obj["budget_inr_per_unit"] = [115, 175]
            need_obj["budget_unit"] = "kg"

        generated.append(
            {
                "id": cid,
                "name": name,
                "industry": tpl["industry"],
                "city": city,
                "state": state,
                "employees": employees,
                "years_active": years_active,
                "certifications": certs,
                "registration_verified": idx % 11 != 0,
                "response_rate": response_rate,
                "reviews_count": reviews_count,
                "avg_rating": avg_rating,
                "summary": f"{name} is a {tpl['industry'].lower()} business based in {city}, {state}.",
                "offers": [offer_obj],
                "needs": [need_obj],
            }
        )
    return generated


def get_initial_companies() -> list[dict[str, Any]]:
    """Return a deep copy of all 112 companies enriched with size tier and roles."""
    all_raw = copy.deepcopy(SEED_COMPANIES + CURATED_COMPANIES + _generate_synthetic_companies())
    for c in all_raw:
        c.setdefault("registration_verified", True)
        c.setdefault("response_rate", 0.88)
        c.setdefault("reviews_count", 10)
        c.setdefault("avg_rating", 4.5)
        c["size_tier"] = _company_size_tier(c["employees"])
        c["roles"] = _infer_roles(c)
    return all_raw
