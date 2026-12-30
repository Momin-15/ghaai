from fastapi import APIRouter, HTTPException

from ..core.db import get_db
from ..core.security import create_access_token, hash_password, verify_password
from ..models.schemas import LoginIn, RegisterIn, TokenOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(body: RegisterIn):
    db = get_db()
    if db.users.find_one({"email": body.email}):
        raise HTTPException(status_code=400, detail="A user with that email already exists")
    db.users.insert_one({"email": body.email, "password_hash": hash_password(body.password)})
    return {"email": body.email}


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn):
    db = get_db()
    user = db.users.find_one({"email": body.email})
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Wrong email or password")
    return TokenOut(access_token=create_access_token(body.email))
