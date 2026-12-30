import os

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from ..core.config import settings
from ..core.db import get_db
from ..models.schemas import IdentifyIn
from ..services.ai_provider import get_ai_provider
from .deps import get_current_user_email

router = APIRouter(tags=["identify"])


@router.post("/identify")
def identify(body: IdentifyIn, user: str = Depends(get_current_user_email)):
    """FYP-11/FYP-31: press Identify on a photo and get the weed name and
    confidence from the AI service, via the FYP-33 provider adapter."""
    db = get_db()
    photo = db.photos.find_one({"_id": ObjectId(body.photo_id), "owner": user})
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")

    path = os.path.join(settings.UPLOAD_DIR, photo["filename"])
    if os.path.getsize(path) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Photo is too large to identify")
    with open(path, "rb") as f:
        image_bytes = f.read()

    provider = get_ai_provider()
    result = provider.identify_weed(image_bytes)

    return {
        "photo_id": body.photo_id,
        "weed_name": result.weed_name,
        "confidence": result.confidence,
    }
