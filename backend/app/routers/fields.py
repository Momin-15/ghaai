from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from ..core.db import get_db
from ..models.schemas import FieldIn, FieldOut
from .deps import get_current_user_email

router = APIRouter(prefix="/fields", tags=["fields"])


def _to_out(doc) -> FieldOut:
    return FieldOut(id=str(doc["_id"]), name=doc["name"], crop=doc["crop"],
                     area=doc["area"], location=doc["location"])


@router.post("", response_model=FieldOut, status_code=201)
def create_field(body: FieldIn, user: str = Depends(get_current_user_email)):
    db = get_db()
    doc = {**body.model_dump(), "owner": user}
    result = db.fields.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _to_out(doc)


@router.get("", response_model=list[FieldOut])
def list_fields(user: str = Depends(get_current_user_email)):
    db = get_db()
    return [_to_out(d) for d in db.fields.find({"owner": user})]


@router.put("/{field_id}", response_model=FieldOut)
def update_field(field_id: str, body: FieldIn, user: str = Depends(get_current_user_email)):
    db = get_db()
    existing = db.fields.find_one({"_id": ObjectId(field_id), "owner": user})
    if not existing:
        raise HTTPException(status_code=404, detail="Field not found")
    db.fields.update_one({"_id": existing["_id"]}, {"$set": body.model_dump()})
    existing.update(body.model_dump())
    return _to_out(existing)


@router.delete("/{field_id}", status_code=204)
def delete_field(field_id: str, user: str = Depends(get_current_user_email)):
    db = get_db()
    result = db.fields.delete_one({"_id": ObjectId(field_id), "owner": user})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Field not found")
