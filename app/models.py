# app/models.py
from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class LotFeatures(BaseModel):
    # keep these minimal for MVP
    lot_sqft: Optional[float] = Field(default=None, description="Lot area in square feet")
    zoning: Optional[str] = Field(default=None, description="Zoning classification / code")
    ward: Optional[str] = None
    community_area: Optional[str] = None
    has_building: Optional[bool] = None  # if you have a field for improved rules
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class Recommendation(BaseModel):
    label: str
    score: float
    why: str

class RecommendResponse(BaseModel):
    recommendations: List[Recommendation]
    
Category = Literal["housing", "garden", "solar", "community_space"]

class InsightRequest(BaseModel):
    zip_code: str
    lot_id: str
    category_selected: Category
    proposal_title: str
    proposal_description: str

class InsightSuggestion(BaseModel):
    label: str
    score: float
    why: List[str]
    watch_outs: List[str]
    improvements: List[str]

class InsightResponse(BaseModel):
    lot_id: str
    address: Optional[str] = None
    zoning: Optional[str] = None
    lot_sqft: Optional[float] = None
    top_suggestions: List[InsightSuggestion]
    one_sentence_summary: str