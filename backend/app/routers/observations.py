from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from ..core.db import get_db
from ..models.schemas import ObservationIn, ObservationOut
from .deps import get_current_user_email

router = APIRouter(prefix="/observations", tags=["observations"])


def _to_out(doc) -> ObservationOut:
    return ObservationOut(
        id=str(doc["_id"]), photo_id=doc["photo_id"], field_id=doc["field_id"],
        weed_name=doc["weed_name"], severity=doc["severity"], notes=doc.get("notes", ""),
        created_at=doc["created_at"], ai_suggested=doc.get("ai_suggested", False),
        ai_confidence=doc.get("ai_confidence"), ai_confirmed=doc.get("ai_confirmed", False),
    )


@router.post("", response_model=ObservationOut, status_code=201)
def create_observation(body: ObservationIn, user: str = Depends(get_current_user_email)):
    """FYP-25: record a weed observation on a photo (weed name, severity, notes)."""
    db = get_db()
    photo = db.photos.find_one({"_id": ObjectId(body.photo_id), "owner": user})
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")

    doc = {
        **body.model_dump(),
        "field_id": photo["field_id"],
        "owner": user,
        "created_at": datetime.now(timezone.utc),
    }
    result = db.observations.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _to_out(doc)
