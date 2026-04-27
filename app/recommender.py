# app/recommender.py
from __future__ import annotations
from typing import List
from .models import LotFeatures, Recommendation

def _norm_sqft(x: float | None) -> float:
    if x is None:
        return 0.0
    # simple normalization for hackathon: cap at 10k sqft
    return max(0.0, min(x / 10000.0, 1.0))

def recommend(lot: LotFeatures) -> List[Recommendation]:
    """
    Rule-based scoring recommender:
    - Fast
    - Explainable
    - Easy to demo
    """
    size = _norm_sqft(lot.lot_sqft)
    zoning = (lot.zoning or "").lower()

    # Scores start at 0
    scores = {
        "Missing Middle Housing": 0.0,
        "Community Garden": 0.0,
        "Solar Lot": 0.0,
        "Micro-Retail / Pop-up Business": 0.0,
    }
    reasons = {k: [] for k in scores.keys()}

    # --- Rules (edit these as your “policy intelligence”) ---
    # 1) Housing prefers residential-ish zoning + larger lots
    if "res" in zoning or "residential" in zoning or zoning == "":
        scores["Missing Middle Housing"] += 0.45
        reasons["Missing Middle Housing"].append("Residential-friendly zoning (or unknown zoning).")
    scores["Missing Middle Housing"] += 0.45 * size
    reasons["Missing Middle Housing"].append(f"Lot size supports housing (size factor {size:.2f}).")

    # 2) Garden works well for smaller-to-mid lots, especially if not ideal for housing
    scores["Community Garden"] += 0.35 * (1.0 - abs(size - 0.35))  # peak around mid-small
    reasons["Community Garden"].append("Mid-small lots are often feasible for gardens.")
    if "ind" in zoning or "industrial" in zoning:
        scores["Community Garden"] -= 0.10
        reasons["Community Garden"].append("Industrial zoning can reduce garden feasibility.")

    # 3) Solar prefers larger, open lots; zoning is less strict in MVP
    scores["Solar Lot"] += 0.60 * size
    reasons["Solar Lot"].append(f"Larger lots improve solar feasibility (size factor {size:.2f}).")

    # 4) Micro-retail prefers commercial-ish zoning and foot-traffic areas (we’ll approximate)
    if "b" in zoning or "c" in zoning or "commercial" in zoning:
        scores["Micro-Retail / Pop-up Business"] += 0.55
        reasons["Micro-Retail / Pop-up Business"].append("Commercial-friendly zoning.")
    scores["Micro-Retail / Pop-up Business"] += 0.20 * (1.0 - size)
    reasons["Micro-Retail / Pop-up Business"].append("Smaller lots can fit kiosks/pop-ups.")

    # Clamp scores to 0..1
    recs: List[Recommendation] = []
    for label, s in scores.items():
        s = max(0.0, min(s, 1.0))
        why = " ".join(reasons[label]) if reasons[label] else "Feasibility score based on available features."
        recs.append(Recommendation(label=label, score=round(s, 2), why=why))

    # Sort and return top 3
    recs.sort(key=lambda r: r.score, reverse=True)
    return recs[:3]