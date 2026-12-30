from fastapi import APIRouter, Depends, HTTPException

from ..core.db import get_db
from .deps import get_current_user_email

router = APIRouter(prefix="/catalogue", tags=["catalogue"])

# A short starter catalogue of weeds common in Pakistani wheat/cotton fields,
# seeded on first request. Admins/teammates can extend this via Mongo directly
# or a future admin screen; it's out of scope for the Version 1.0 stories.
SEED_WEEDS = [
    {"name": "Dhatura", "description": "Broadleaf weed with large white/purple flowers, toxic if ingested.",
     "control_tips": "Hand-pull before seed set; pre-emergent herbicide in rotation crops."},
    {"name": "Phalaris minor", "description": "Grassy weed that competes heavily with wheat for nutrients.",
     "control_tips": "Herbicide rotation to avoid resistance; delayed sowing reduces germination."},
    {"name": "Chenopodium album", "description": "Fast-growing broadleaf weed, common in winter crops.",
     "control_tips": "Early post-emergent herbicide; shallow tillage before sowing."},
]


def _ensure_seeded(db):
    if db.weed_catalogue.count_documents({}) == 0:
        db.weed_catalogue.insert_many([dict(w) for w in SEED_WEEDS])


@router.get("")
def list_catalogue(user: str = Depends(get_current_user_email)):
    """FYP-26: browse a weed catalogue (name, description, control tips)."""
    db = get_db()
    _ensure_seeded(db)
    return [{"id": str(w["_id"]), "name": w["name"], "description": w["description"],
             "control_tips": w["control_tips"]} for w in db.weed_catalogue.find()]


@router.get("/{name}")
def get_catalogue_entry(name: str, user: str = Depends(get_current_user_email)):
    db = get_db()
    _ensure_seeded(db)
    entry = db.weed_catalogue.find_one({"name": name})
    if not entry:
        raise HTTPException(status_code=404, detail="Not found in the catalogue")
    return {"id": str(entry["_id"]), "name": entry["name"], "description": entry["description"],
            "control_tips": entry["control_tips"]}
