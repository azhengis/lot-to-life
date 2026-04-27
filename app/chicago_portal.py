# app/chicago_portal.py
from __future__ import annotations
import requests
from typing import Any, Dict, Optional

CHICAGO_PORTAL = "https://data.cityofchicago.org/resource"

# Example datasets (you can swap later)
# City-Owned Land Inventory dataset page: https://data.cityofchicago.org/.../aksk-kvfp
CITY_OWNED_LAND_DATASET = "aksk-kvfp"
# VACANT CHICAGO OWNED dataset page: https://data.cityofchicago.org/.../whmk-2fb3
VACANT_CITY_OWNED_DATASET = "whmk-2fb3"

DEFAULT_DATASET = CITY_OWNED_LAND_DATASET

def get_lot_by_row_id(dataset_id: str, row_id: str) -> Dict[str, Any]:
    url = f"{CHICAGO_PORTAL}/{dataset_id}.json"
    params = {"$limit": 1, "$where": f"id='{row_id}'"}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    rows = r.json()
    return rows[0] if rows else {}

def get_some_lots(dataset_id: str, limit: int = 50) -> list[Dict[str, Any]]:
    url = f"{CHICAGO_PORTAL}/{dataset_id}.json"
    params = {"$limit": limit}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    return r.json()