"""Shapes shared by the vision step, the impact math and the API."""
from typing import Literal
from pydantic import BaseModel, Field

Material = Literal["electronics", "textiles", "plastic", "aluminum", "steel", "wood",
                   "glass", "paper", "rubber", "ceramic", "mixed"]
RouteKind = Literal["repair", "reuse", "resell", "donate", "repurpose", "recycle", "compost", "landfill"]


class MaterialShare(BaseModel):
    material: Material
    fraction: float = Field(description="Share of the item's weight, 0 to 1. Fractions sum to about 1.")


class Route(BaseModel):
    kind: RouteKind
    title: str = Field(description="Short action, e.g. 'Replace the worn zipper slider'")
    feasibility: Literal["easy", "moderate", "hard"]
    est_cost_usd: float = Field(description="Typical out-of-pocket cost, 0 if free")
    time_minutes: int
    steps: list[str] = Field(description="3-6 concrete steps a teenager could follow")
    where: str = Field(description="Kind of place or service that handles this, e.g. 'repair café', 'curbside bin', 'electronics store e-waste drop-off'. No made-up business names.")
    safety_note: str = Field(description="Empty string if none. Mention batteries, mains power, sharp edges, chemicals.")


class Diagnosis(BaseModel):
    item: str = Field(description="What the object is, specific, e.g. 'Over-ear Bluetooth headphones'")
    confidence: float = Field(description="0 to 1, how sure you are of the identification")
    est_weight_kg: float
    materials: list[MaterialShare]
    condition: str = Field(description="One sentence: what looks wrong or worn, or 'looks functional'")
    likely_fault: str = Field(description="Most likely reason it is being thrown out")
    hazards: list[str] = Field(description="e.g. 'lithium-ion battery'. Empty if none.")
    routes: list[Route] = Field(description="3-5 options ordered best-first by the waste hierarchy: repair > reuse/resell/donate > repurpose > recycle/compost > landfill. Only include routes that are realistic for this item.")


class RouteImpact(BaseModel):
    kind: RouteKind
    kg_diverted: float
    kg_co2e_avoided: float
    money_saved_usd: float


class Analysis(BaseModel):
    diagnosis: Diagnosis
    impacts: list[RouteImpact]
    provider: str
