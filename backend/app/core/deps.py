from fastapi import Depends, Header, HTTPException
from typing import Optional
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.models import User, Drive, Donor
from .security import decode_token


def token_payload(authorization):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "NOT_AUTHENTICATED")
    payload = decode_token(authorization.split(" ", 1)[1])
    if not payload or not str(payload.get("sub", "")).isdigit():
        raise HTTPException(401, "INVALID_TOKEN")
    return payload


def get_current_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)) -> dict:
    payload = token_payload(authorization)
    if payload.get("role") not in ("organiser", "volunteer"):
        raise HTTPException(403, "STAFF_REQUIRED")
    user = db.get(User, int(payload["sub"]))
    if not user or user.role != payload.get("role"):
        raise HTTPException(401, "INVALID_TOKEN")
    return {"user_id": str(user.id), "role": user.role}


def require_role(*roles):
    def checker(user: dict = Depends(get_current_user)):
        if user["role"] not in roles:
            raise HTTPException(403, "FORBIDDEN")
        return user
    return checker


def require_drive_owner(db, drive_id, user):
    drive = db.get(Drive, drive_id)
    if not drive:
        raise HTTPException(404, "Drive not found")
    if user["role"] != "organiser" or drive.owner_id != int(user["user_id"]):
        raise HTTPException(403, "This drive belongs to another organiser")
    return drive


def require_donor(donor_id: int, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    payload = token_payload(authorization)
    if payload.get("role") != "donor" or int(payload["sub"]) != donor_id:
        raise HTTPException(403, "DONOR_ACCESS_REQUIRED")
    if not db.get(Donor, donor_id):
        raise HTTPException(404, "Donor not found")
    return donor_id
