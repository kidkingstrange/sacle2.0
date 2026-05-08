"""
routers/leads.py
Handles quiz lead capture:
  POST /leads                — save quiz result to MongoDB + send score email
  GET  /admin/leads          — paginated list of all leads (admin only)
  GET  /admin/leads/{id}     — single lead detail (admin only)
"""

import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from motor.motor_asyncio import AsyncIOMotorDatabase
import secrets
from bson import ObjectId

from database import get_db
from models import LeadRequest
from services.email import send_score_email
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(tags=["Leads"])
security = HTTPBasic()


# ── Auth (reuse same admin guard) ────────────────────────────────

def require_admin(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(
        credentials.username.encode("utf-8"),
        settings.admin_username.encode("utf-8"),
    )
    correct_password = secrets.compare_digest(
        credentials.password.encode("utf-8"),
        settings.admin_password.encode("utf-8"),
    )
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


# ── POST /leads ──────────────────────────────────────────────────

@router.post(
    "/leads",
    status_code=status.HTTP_201_CREATED,
    summary="Save quiz lead + send score email",
)
async def submit_lead(
    payload: LeadRequest,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """
    Called by script.js after the user completes the quiz and submits
    the lead capture form. Saves everything to the 'leads' collection
    and sends a score report email to the user.
    """

    now = datetime.utcnow()

    document = {
        # Personal details
        "first_name":    payload.first_name,
        "last_name":     payload.last_name,
        "full_name":     f"{payload.first_name} {payload.last_name}",
        "email":         payload.email.lower(),
        "phone":         payload.phone,
        "business_name": payload.business_name,
        "industry":      payload.industry,
        "years_in_biz":  payload.years_in_biz,
        "team_size":     payload.team_size,
        "revenue_range": payload.revenue_range,

        # Quiz scores
        "answers":       payload.answers,           # list of 30 ints (1–5)
        "phase_scores":  payload.phase_scores,      # list of 6 ints (each /25)
        "total_score":   payload.total_score,       # int /150
        "tier":          payload.tier,              # e.g. "THE SCALE STAGE"
        "weakest_phase": payload.weakest_phase,     # e.g. "Systems & Operations"

        # Meta
        "score_email_sent": False,
        "created_at":    now,
    }

    result = await db.leads.insert_one(document)
    lead_id = str(result.inserted_id)

    # Send score email — non-blocking on failure
    try:
        email_sent = await send_score_email(
            to_email=payload.email,
            first_name=payload.first_name,
            total_score=payload.total_score,
            tier=payload.tier,
            phase_scores=payload.phase_scores,
            weakest_phase=payload.weakest_phase,
        )

        if email_sent:
            await db.leads.update_one(
                {"_id": result.inserted_id},
                {"$set": {"score_email_sent": True}},
            )
    except Exception as e:
        logger.error(f"Score email failed for {payload.email}: {e}")

    logger.info(f"✅ Lead saved — {payload.email} | Score: {payload.total_score}/150 | {payload.tier}")

    return {
        "success": True,
        "message": "Results saved. Check your email for your score report.",
        "lead_id": lead_id,
    }


# ── GET /admin/leads ─────────────────────────────────────────────

@router.get(
    "/admin/leads",
    summary="List all quiz leads (admin)",
)
async def list_leads(
    page:      int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    tier:      Optional[str] = Query(None, description="Filter by tier label"),
    search:    Optional[str] = Query(None, description="Search by name, email, or business"),
    db: AsyncIOMotorDatabase = Depends(get_db),
    _:  str = Depends(require_admin),
):
    query: dict = {}

    if tier:
        query["tier"] = {"$regex": tier, "$options": "i"}

    if search:
        search_regex = {"$regex": search, "$options": "i"}
        query["$or"] = [
            {"full_name":     search_regex},
            {"email":         search_regex},
            {"business_name": search_regex},
        ]

    total  = await db.leads.count_documents(query)
    skip   = (page - 1) * page_size
    cursor = db.leads.find(query, {"answers": 0}).sort("created_at", -1).skip(skip).limit(page_size)
    docs   = await cursor.to_list(length=page_size)

    for d in docs:
        d["_id"]        = str(d["_id"])
        d["created_at"] = d["created_at"].isoformat() if d.get("created_at") else None

    return {
        "total":       total,
        "page":        page,
        "page_size":   page_size,
        "total_pages": -(-total // page_size),
        "leads":       docs,
    }


# ── GET /admin/leads/{id} ────────────────────────────────────────

@router.get(
    "/admin/leads/{lead_id}",
    summary="Get single lead detail (admin)",
)
async def get_lead(
    lead_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
    _:  str = Depends(require_admin),
):
    try:
        oid = ObjectId(lead_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid lead ID format.")

    doc = await db.leads.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Lead not found.")

    doc["_id"]        = str(doc["_id"])
    doc["created_at"] = doc["created_at"].isoformat() if doc.get("created_at") else None
    return doc