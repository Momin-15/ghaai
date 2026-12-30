from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from ..core.db import get_db
from ..models.schemas import TreatmentIn
from .deps import get_current_user_email

router = APIRouter(prefix="/fields", tags=["treatments"])


@router.post("/{field_id}/treatments", status_code=201)
def log_treatment(field_id: str, body: TreatmentIn, user: str = Depends(get_current_user_email)):
    """FYP-28: log a treatment (herbicide, date, area treated)."""
    db = get_db()
    field = db.fields.find_one({"_id": ObjectId(field_id), "owner": user})
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    doc = {**body.model_dump(), "field_id": field_id, "owner": user}
    result = db.treatments.insert_one(doc)
    return {"id": str(result.inserted_id), **body.model_dump(), "field_id": field_id}


@router.get("/{field_id}/treatments")
def list_treatments(field_id: str, user: str = Depends(get_current_user_email)):
    db = get_db()
    treatments = db.treatments.find({"field_id": field_id, "owner": user})
    return [{"id": str(t["_id"]), "herbicide": t["herbicide"], "date": t["date"],
             "area_treated": t["area_treated"], "field_id": field_id} for t in treatments]
