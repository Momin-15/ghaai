from fastapi import Header, HTTPException

from ..core.security import decode_access_token


def get_current_user_email(authorization: str = Header(default="")) -> str:
    """FYP-21: a simple bearer-token dependency shared by every protected route."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = authorization.removeprefix("Bearer ").strip()
    email = decode_access_token(token)
    if not email:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return email
