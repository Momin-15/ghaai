import os
import uuid

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, UploadFile

from ..core.config import settings
from ..core.db import get_db
from .deps import get_current_user_email

router = APIRouter(tags=["photos"])

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}


@router.post("/fields/{field_id}/photos", status_code=201)
def upload_photo(field_id: str, file: UploadFile, user: str = Depends(get_current_user_email)):
    """FYP-23: upload a JPG or PNG photo (up to 20 MB) to a field."""
    db = get_db()
    field = db.fields.find_one({"_id": ObjectId(field_id), "owner": user})
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail="Only JPG or PNG photos are accepted")

    contents = file.file.read()
    if len(contents) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Photo must be 20 MB or smaller")

    ext = ".jpg" if file.content_type == "image/jpeg" else ".png"
    filename = f"{uuid.uuid4().hex}{ext}"
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    with open(os.path.join(settings.UPLOAD_DIR, filename), "wb") as f:
        f.write(contents)

    doc = {"field_id": str(field["_id"]), "filename": filename, "owner": user}
    result = db.photos.insert_one(doc)
    return {"id": str(result.inserted_id), "field_id": doc["field_id"], "url": f"/uploads/{filename}"}


@router.get("/fields/{field_id}/photos")
def gallery(field_id: str, user: str = Depends(get_current_user_email)):
    """FYP-24: view the photo gallery of a field, newest first."""
    db = get_db()
    photos = list(db.photos.find({"field_id": field_id, "owner": user}).sort("_id", -1))
    return [{"id": str(p["_id"]), "field_id": p["field_id"], "url": f"/uploads/{p['filename']}"} for p in photos]
