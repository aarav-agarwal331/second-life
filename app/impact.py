"""Deterministic impact math. The model only estimates what an item is made of and
how much it weighs; every CO2 and kg number shown to the user is computed here, so it
is consistent and auditable rather than invented per request.

Factors are rounded, order-of-magnitude values in kg CO2e per kg of material, drawn from
published ranges (US EPA WARM v16 material factors and common product LCAs). They are
meant for comparing choices, not for carbon accounting.
"""
from .schema import Diagnosis, RouteImpact

# Carbon embodied in making 1 kg of NEW product of this material (avoided when the
# existing item stays in use instead of being replaced).
EMBODIED = {
    "electronics": 40.0, "textiles": 15.0, "plastic": 3.0, "aluminum": 11.0, "steel": 2.3,
    "wood": 1.2, "glass": 1.2, "paper": 1.3, "rubber": 3.0, "ceramic": 1.5, "mixed": 4.0,
}
# Net emissions avoided by recycling 1 kg instead of landfilling it.
RECYCLE = {
    "electronics": 2.5, "textiles": 2.4, "plastic": 1.0, "aluminum": 9.0, "steel": 1.6,
    "wood": 0.5, "glass": 0.3, "paper": 0.9, "rubber": 0.6, "ceramic": 0.0, "mixed": 0.4,
}
COMPOST = 0.2  # food/paper-type organics, per kg vs landfill methane

# Share of a replacement's footprint avoided, per route. Repair keeps the item in use
# (minus parts); reuse by someone else displaces most, not all, of a new purchase.
DISPLACEMENT = {"repair": 0.9, "reuse": 0.8, "resell": 0.7, "donate": 0.7, "repurpose": 0.5}


def _weighted(table: dict, d: Diagnosis) -> float:
    total = sum(m.fraction for m in d.materials) or 1.0
    return sum(table[m.material] * m.fraction / total for m in d.materials)


def route_impact(d: Diagnosis, kind: str, replacement_cost_usd: float, route_cost_usd: float) -> RouteImpact:
    w = max(d.est_weight_kg, 0.0)
    if kind in DISPLACEMENT:
        co2 = w * _weighted(EMBODIED, d) * DISPLACEMENT[kind]
        kg = w
        saved = max(0.0, replacement_cost_usd - route_cost_usd) if kind in ("repair", "reuse", "repurpose") else 0.0
    elif kind == "recycle":
        co2, kg, saved = w * _weighted(RECYCLE, d), w, 0.0
    elif kind == "compost":
        co2, kg, saved = w * COMPOST, w, 0.0
    else:
        co2, kg, saved = 0.0, 0.0, 0.0
    return RouteImpact(kind=kind, kg_diverted=round(kg, 2), kg_co2e_avoided=round(co2, 1),
                       money_saved_usd=round(saved, 0))


def impacts(d: Diagnosis, replacement_cost_usd: float = 0.0) -> list[RouteImpact]:
    return [route_impact(d, r.kind, replacement_cost_usd, r.est_cost_usd) for r in d.routes]


def equivalents(kg_co2e: float) -> dict:
    """Plain-language comparisons for the dashboard."""
    return {
        "miles_not_driven": round(kg_co2e / 0.39),      # avg US passenger car, kg CO2e per mile
        "phone_charges": round(kg_co2e / 0.0124),       # EPA equivalencies calculator
    }
