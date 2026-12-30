from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from ..core.config import settings
from ..core.db import get_db
from ..models.schemas import ObservationIn, ObservationOut, ObservationPage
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


@router.get("", response_model=ObservationPage)
def list_observations(
    field_id: Optional[str] = None,
    weed_name: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    page: int = 1,
    user: str = Depends(get_current_user_email),
):
    """FYP-27: search and filter observations by field, date and weed.
    FYP-32: paginated with a fixed page size, so the list stays fast as
    records grow -- filters above still apply together with paging."""
    if page < 1:
        raise HTTPException(status_code=400, detail="page must be 1 or greater")

    db = get_db()
    query: dict = {"owner": user}
    if field_id:
        query["field_id"] = field_id
    if weed_name:
        query["weed_name"] = weed_name
    if date_from or date_to:
        date_query = {}
        if date_from:
            date_query["$gte"] = datetime.fromisoformat(date_from)
        if date_to:
            date_query["$lte"] = datetime.fromisoformat(date_to)
        query["created_at"] = date_query

    page_size = settings.OBSERVATIONS_PAGE_SIZE
    skip = (page - 1) * page_size
    cursor = db.observations.find(query).sort("created_at", -1).skip(skip).limit(page_size + 1)
    rows = list(cursor)

    has_next = len(rows) > page_size
    items = [_to_out(d) for d in rows[:page_size]]
    return ObservationPage(items=items, page=page, page_size=page_size, has_next=has_next)
