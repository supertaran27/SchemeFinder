from __future__ import annotations

import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from .auth import create_token, current_user, hash_secret, public_user, verify_secret
from .db import db
from .eligibility import evaluate_eligibility
from .groq_service import explain_eligibility, scheme_chat
from .models import ChatRequest, LoginRequest, PhoneRequest, SavedStatusRequest, ToggleSavedRequest, UserProfileInput, VerifyOtpRequest

router = APIRouter(prefix="/api")
OTP_TTL_MINUTES = 5
MAX_FAILED_LOGINS = 5
LOCKOUT_SECONDS = 60


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def clean_scheme(scheme: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in scheme.items() if key != "_id"}


async def get_active_scheme(scheme_id: str) -> dict[str, Any]:
    scheme = await db.find_one("schemes", {"id": scheme_id})
    if not scheme or not scheme.get("active"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    return clean_scheme(scheme)


async def eligible_schemes_for_user(user: dict[str, Any]) -> list[dict[str, Any]]:
    if not user.get("profile_complete"):
        return []
    schemes = await db.find_many("schemes", {"active": True}, limit=100)
    return [clean_scheme(scheme) for scheme in schemes if evaluate_eligibility(user, scheme)["eligible"]]


def paginated(items: list[dict[str, Any]], page: int, limit: int) -> dict[str, Any]:
    start = (page - 1) * limit
    return {"items": items[start : start + limit], "page": page, "limit": limit, "total": len(items)}


@router.post("/auth/register", status_code=status.HTTP_202_ACCEPTED)
async def register(request: PhoneRequest) -> dict[str, str]:
    if await db.find_one("users", {"phone": request.phone}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="An account already exists for this phone number")
    otp = f"{secrets.randbelow(1_000_000):06d}"
    expires_at = utc_now() + timedelta(minutes=OTP_TTL_MINUTES)
    await db.replace_one(
        "otps", {"phone": request.phone},
        {"phone": request.phone, "otp_hash": hash_secret(otp), "expires_at": expires_at.isoformat(), "used": False},
        upsert=True,
    )
    print(f"[SchemeFinder DEMO OTP] {request.phone}: {otp} (expires {expires_at.isoformat()})")
    return {"message": "OTP generated. For this local prototype, check the backend terminal."}


@router.post("/auth/verify-otp")
async def verify_otp(request: VerifyOtpRequest) -> dict[str, Any]:
    otp_record = await db.find_one("otps", {"phone": request.phone})
    if not otp_record or otp_record.get("used"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Request a new OTP and try again")
    if datetime.fromisoformat(otp_record["expires_at"]) < utc_now():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This OTP has expired. Request a new one.")
    if not verify_secret(request.otp, otp_record["otp_hash"]):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="That OTP is not valid")
    if await db.find_one("users", {"phone": request.phone}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="An account already exists for this phone number")
    user = {
        "id": str(uuid.uuid4()), "phone": request.phone, "name": request.name or "", "age": None, "gender": None,
        "state": "", "occupation": "", "annual_income": None, "tags": [], "profile_complete": False,
        "pin_hash": hash_secret(request.pin), "failed_login_attempts": 0, "locked_until": None,
    }
    await db.insert_one("users", user)
    await db.update_one("otps", {"phone": request.phone}, {"used": True})
    return {"token": create_token(user["id"]), "user": public_user(user)}


@router.post("/auth/login")
async def login(request: LoginRequest) -> dict[str, Any]:
    user = await db.find_one("users", {"phone": request.phone})
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Phone number or PIN is incorrect")
    locked_until = user.get("locked_until")
    if locked_until and datetime.fromisoformat(locked_until) > utc_now():
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many attempts. Try again in a minute.")
    if not verify_secret(request.pin, user["pin_hash"]):
        attempts = int(user.get("failed_login_attempts", 0)) + 1
        update: dict[str, Any] = {"failed_login_attempts": attempts}
        if attempts >= MAX_FAILED_LOGINS:
            update.update({"failed_login_attempts": 0, "locked_until": (utc_now() + timedelta(seconds=LOCKOUT_SECONDS)).isoformat()})
        await db.update_one("users", {"id": user["id"]}, update)
        code = status.HTTP_429_TOO_MANY_REQUESTS if attempts >= MAX_FAILED_LOGINS else status.HTTP_401_UNAUTHORIZED
        detail = "Too many attempts. Try again in a minute." if code == 429 else "Phone number or PIN is incorrect"
        raise HTTPException(status_code=code, detail=detail)
    await db.update_one("users", {"id": user["id"]}, {"failed_login_attempts": 0, "locked_until": None})
    user.update({"failed_login_attempts": 0, "locked_until": None})
    return {"token": create_token(user["id"]), "user": public_user(user)}


@router.get("/user/profile")
async def get_profile(user: dict[str, Any] = Depends(current_user)) -> dict[str, Any]:
    return public_user(user)


@router.put("/user/profile")
async def update_profile(profile: UserProfileInput, user: dict[str, Any] = Depends(current_user)) -> dict[str, Any]:
    values = profile.model_dump()
    values["profile_complete"] = True
    await db.update_one("users", {"id": user["id"]}, values)
    user.update(values)
    return {"message": "Profile updated", "user": public_user(user)}


@router.get("/schemes/all")
async def all_schemes(page: int = Query(1, ge=1), limit: int = Query(12, ge=1, le=50)) -> dict[str, Any]:
    schemes = [clean_scheme(scheme) for scheme in await db.find_many("schemes", {"active": True}, limit=100)]
    return paginated(schemes, page, limit)


@router.get("/schemes/eligible")
async def eligible_schemes(page: int = Query(1, ge=1), limit: int = Query(12, ge=1, le=50), user: dict[str, Any] = Depends(current_user)) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    for scheme in await eligible_schemes_for_user(user):
        evidence = evaluate_eligibility(user, scheme)
        explanation = await explain_eligibility(scheme, evidence)
        items.append({**scheme, "eligibility_result": {"eligible": True, "matched_rules": evidence["matched_rules"]}, "ai_explanation": explanation["text"], "ai_source": explanation["source"]})
    return paginated(items, page, limit)


@router.get("/schemes/{scheme_id}")
async def scheme_detail(scheme_id: str) -> dict[str, Any]:
    return await get_active_scheme(scheme_id)


@router.post("/user/saved-schemes")
async def toggle_saved_scheme(request: ToggleSavedRequest, user: dict[str, Any] = Depends(current_user)) -> dict[str, Any]:
    await get_active_scheme(request.scheme_id)
    key = f"{user['id']}:{request.scheme_id}"
    existing = await db.find_one("saved_schemes", {"key": key})
    saved = not bool(existing and existing.get("saved"))
    record = {"key": key, "user_id": user["id"], "scheme_id": request.scheme_id, "saved": saved, "application_status": "saved" if not existing else existing.get("application_status", "saved")}
    await db.replace_one("saved_schemes", {"key": key}, record, upsert=True)
    return {"scheme_id": request.scheme_id, "saved": saved, "application_status": record["application_status"], "message": "Scheme saved" if saved else "Scheme removed from saved"}


@router.get("/user/saved-schemes")
async def saved_schemes(user: dict[str, Any] = Depends(current_user)) -> dict[str, list[dict[str, Any]]]:
    records = await db.find_many("saved_schemes", {"user_id": user["id"]}, limit=100)
    items: list[dict[str, Any]] = []
    for record in records:
        if record.get("saved"):
            scheme = await db.find_one("schemes", {"id": record["scheme_id"]})
            if scheme:
                items.append({"scheme": clean_scheme(scheme), "saved": True, "application_status": record.get("application_status", "saved")})
    return {"items": items}


@router.put("/user/saved-schemes/{scheme_id}")
async def set_saved_status(scheme_id: str, request: SavedStatusRequest, user: dict[str, Any] = Depends(current_user)) -> dict[str, str]:
    key = f"{user['id']}:{scheme_id}"
    record = await db.find_one("saved_schemes", {"key": key})
    if not record or not record.get("saved"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Save this scheme before tracking it")
    await db.update_one("saved_schemes", {"key": key}, {"application_status": request.application_status})
    return {"scheme_id": scheme_id, "application_status": request.application_status, "message": "Application status updated"}


@router.post("/chat")
async def chat(request: ChatRequest, user: dict[str, Any] = Depends(current_user)) -> dict[str, str]:
    if not user.get("profile_complete"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Complete your profile before using scheme assistance")
    schemes = await eligible_schemes_for_user(user)
    return await scheme_chat(request.message, schemes)
