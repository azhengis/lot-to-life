from __future__ import annotations
from typing import List, Dict, Any
from .models import LotFeatures, InsightRequest, InsightSuggestion

def _is_residential_zoning(z: str) -> bool:
    z = (z or "").lower().strip()
    return z.startswith(("r", "rm", "rs")) or "residential" in z

def _is_commercial_zoning(z: str) -> bool:
    z = (z or "").lower().strip()
    return z.startswith(("b", "c")) or "commercial" in z

def build_insight(
    req: InsightRequest,
    lot: LotFeatures,
    raw_row: Dict[str, Any],
    recs: List[Dict[str, Any]] | List[object],
) -> List[InsightSuggestion]:
    """
    Generates an 'AI Insight' box:
    - Why the recommended use fits
    - Watch-outs based on data fields
    - Concrete improvements for the proposal text
    """

    # Pull extra fields for watch-outs (these exist in your sample)
    env_status = (raw_row.get("sale_offering_status") or "").strip()
    sales_status = (raw_row.get("sales_status") or "").strip()
    managing_org = (raw_row.get("managing_organization") or "").strip()

    zoning = lot.zoning or ""
    sqft = lot.lot_sqft or 0.0

    watch_outs: List[str] = []
    if env_status:
        watch_outs.append(env_status)
    if sales_status and sales_status.lower() != "none":
        watch_outs.append(f"Sales status: {sales_status}")
    if managing_org:
        watch_outs.append(f"Managing org: {managing_org}")

    # If nothing found, still return something
    if not watch_outs:
        watch_outs.append("No special flags found in the available lot record (for demo/MVP).")

    # Improvements to strengthen proposal (simple rubric)
    improvements: List[str] = []
    desc = (req.proposal_description or "").strip()
    title = (req.proposal_title or "").strip()

    if len(title) < 8:
        improvements.append("Make the title more specific (include neighborhood + category).")
    if len(desc) < 80:
        improvements.append("Add more detail: what exactly will be built and who benefits.")
    if "timeline" not in desc.lower():
        improvements.append("Add a simple timeline (e.g., planning → permits → build).")
    if "partners" not in desc.lower() and "community" not in desc.lower():
        improvements.append("Mention community partners or how residents will be involved.")
    if req.category_selected == "housing" and "units" not in desc.lower():
        improvements.append("Housing: specify approximate unit count + affordability target (e.g., AMI).")
    if req.category_selected == "solar" and "capacity" not in desc.lower():
        improvements.append("Solar: estimate capacity or impact (e.g., powers X homes/community facility).")
    if req.category_selected == "garden" and ("maintenance" not in desc.lower()):
        improvements.append("Garden: describe maintenance plan + who manages it.")
    if req.category_selected == "community_space" and ("program" not in desc.lower()):
        improvements.append("Community space: list 2–3 activities/programs it will host.")

    # Build WHY bullets (based on feasibility)
    why_common: List[str] = []
    if sqft:
        why_common.append(f"Lot size ~{int(sqft):,} sqft supports larger uses and flexible layouts.")
    if zoning:
        why_common.append(f"Zoning: {zoning} (used to estimate feasibility).")

    # Add category-specific “policy” hints
    if req.category_selected == "housing":
        if _is_residential_zoning(zoning):
            why_common.append("Residential-type zoning signals stronger housing feasibility.")
        else:
            why_common.append("Zoning may not be residential; proposal might need review/adjustment.")
    elif req.category_selected == "solar":
        why_common.append("Solar tends to benefit from larger, unobstructed lots.")
    elif req.category_selected == "garden":
        why_common.append("Gardens can work well on small-to-mid lots and create immediate community benefit.")
    else:  # community_space
        why_common.append("Community spaces benefit from accessibility and clear programming/management plans.")

    # Convert your Recommendation objects into InsightSuggestion objects
    suggestions: List[InsightSuggestion] = []
    for r in recs[:2]:  # top 2 is enough for UI
        # r might be a Pydantic model or dict
        label = getattr(r, "label", None) or r["label"]
        score = getattr(r, "score", None) if hasattr(r, "score") else r["score"]
        base_why = getattr(r, "why", None) or r["why"]

        # Blend recommender why + neighborhood/policy bullets
        why = [base_why] + why_common

        suggestions.append(
            InsightSuggestion(
                label=label,
                score=float(score),
                why=why,
                watch_outs=watch_outs,
                improvements=improvements[:5],  # keep short for UI
            )
        )

    return suggestions