# app/main.py
from fastapi import FastAPI, HTTPException
from .models import LotFeatures, RecommendResponse
from .recommender import recommend
from .chicago_portal import get_lot_by_row_id, VACANT_CITY_OWNED_DATASET
from .chicago_portal import get_some_lots, CITY_OWNED_LAND_DATASET
from fastapi.middleware.cors import CORSMiddleware
from .chicago_portal import get_some_lots
from .models import InsightRequest, InsightResponse
from .insight import build_insight
from .chicago_portal import CITY_OWNED_LAND_DATASET

app = FastAPI(title="Lot-to-Life AI Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Lot-to-Life AI is running. Go to /docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/lots/sample")
def sample_lots():
    return get_some_lots(CITY_OWNED_LAND_DATASET, limit=5)

@app.post("/recommend", response_model=RecommendResponse)
def recommend_from_features(lot: LotFeatures):
    recs = recommend(lot)
    return RecommendResponse(recommendations=recs)

@app.get("/lot/{row_id}/recommendations", response_model=RecommendResponse)
def recommend_from_portal_row(row_id: str):
    row = get_lot_by_row_id(CITY_OWNED_LAND_DATASET, row_id)
    if not row:
        raise HTTPException(status_code=404, detail="Lot not found in dataset.")

    # Map dataset fields → your LotFeatures
    # NOTE: field names vary by dataset; adjust after you inspect a sample row.
    lot = LotFeatures(
        lot_sqft=_to_float(
            row.get("square_footage_city_estimate")  # best field in your data
            or row.get("sq_ft")
            or row.get("square_footage")
        ),
        zoning=row.get("zoning_classification") or row.get("zoning"),
        ward=row.get("ward"),
        community_area=row.get("community_area_name") or row.get("community_area_number"),
        latitude=_to_float(row.get("latitude")),
        longitude=_to_float(row.get("longitude")),
    )

    recs = recommend(lot)
    return RecommendResponse(recommendations=recs)

def _to_float(x):
    try:
        return float(x) if x is not None else None
    except Exception:
        return None
    

    
@app.post("/insight", response_model=InsightResponse)
def insight(req: InsightRequest):
    # fetch the raw lot row from the correct dataset
    row = get_lot_by_row_id(CITY_OWNED_LAND_DATASET, req.lot_id)
    if not row:
        raise HTTPException(status_code=404, detail="Lot not found.")

    # map row -> LotFeatures (use your corrected mapping)
    lot = LotFeatures(
        lot_sqft=_to_float(row.get("square_footage_city_estimate") or row.get("sq_ft")),
        zoning=row.get("zoning_classification") or row.get("zoning"),
        ward=row.get("ward"),
        community_area=row.get("community_area_name") or row.get("community_area_number"),
        latitude=_to_float(row.get("latitude")),
        longitude=_to_float(row.get("longitude")),
    )

    recs = recommend(lot)
    suggestions = build_insight(req=req, lot=lot, raw_row=row, recs=recs)

    # one sentence summary (simple + clear)
    top = suggestions[0]
    summary = (
        f"Best fit: {top.label} (score {top.score}). "
        f"Improve your proposal by: {', '.join(top.improvements[:2])}."
    )

    return InsightResponse(
        lot_id=req.lot_id,
        address=row.get("address"),
        zoning=lot.zoning,
        lot_sqft=lot.lot_sqft,
        top_suggestions=suggestions,
        one_sentence_summary=summary,
    )