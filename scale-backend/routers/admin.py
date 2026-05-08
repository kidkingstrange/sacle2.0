"""
routers/admin.py
Protected admin endpoints:
  GET  /admin/registrants          — paginated list of all registrants
  GET  /admin/registrants/{ref}    — single registrant detail by payment reference
  GET  /admin/stats                — registration and revenue summary
  POST /admin/resend-email/{ref}   — manually resend confirmation email
"""

import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from motor.motor_asyncio import AsyncIOMotorDatabase
import secrets

from database import get_db
from models import AdminRegistrantSummary, AdminStats, PaymentStatus
from services.email import send_confirmation_email
from services.ticket import build_ticket_url
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(prefix="/admin", tags=["Admin"])
security = HTTPBasic()


# ── Auth ─────────────────────────────────────────────────────────

def require_admin(credentials: HTTPBasicCredentials = Depends(security)):
    """
    HTTP Basic Auth guard for all admin endpoints.
    Timing-safe comparison prevents brute-force timing attacks.
    Set ADMIN_USERNAME and ADMIN_PASSWORD in your .env file.
    """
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


# ── Helpers ──────────────────────────────────────────────────────

def _format_registrant(doc: dict) -> AdminRegistrantSummary:
    return AdminRegistrantSummary(
        id=str(doc["_id"]),
        full_name=doc.get("full_name", f"{doc['first_name']} {doc['last_name']}"),
        email=doc["email"],
        phone=doc["phone"],
        business_name=doc["business_name"],
        ticket_tier=doc["ticket_tier"],
        ticket_price=doc["ticket_price"],
        payment_status=doc["payment_status"],
        payment_reference=doc.get("payment_reference"),
        created_at=doc["created_at"],
        confirmation_email_sent=doc.get("confirmation_email_sent", False),
    )


# ── Endpoints ────────────────────────────────────────────────────

@router.get(
    "/registrants",
    summary="List all registrants (paginated, filterable)",
)
async def list_registrants(
    page:           int = Query(1, ge=1, description="Page number"),
    page_size:      int = Query(20, ge=1, le=100, description="Results per page"),
    payment_status: Optional[str] = Query(None, description="Filter: pending | paid | failed | abandoned"),
    ticket_tier:    Optional[str] = Query(None, description="Filter: Standard | Premium | Virtual"),
    search:         Optional[str] = Query(None, description="Search by name, email, or business"),
    db:  AsyncIOMotorDatabase = Depends(get_db),
    _:   str = Depends(require_admin),
):
    """
    Returns a paginated list of all registrants.
    Supports filtering by payment_status and ticket_tier,
    and a text search across name, email, and business name.
    """

    # Build query filter
    query: dict = {}

    if payment_status:
        valid_statuses = [s.value for s in PaymentStatus]
        if payment_status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid payment_status. Must be one of: {valid_statuses}",
            )
        query["payment_status"] = payment_status

    if ticket_tier:
        valid_tiers = ["Standard", "Premium", "Virtual"]
        if ticket_tier not in valid_tiers:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid ticket_tier. Must be one of: {valid_tiers}",
            )
        query["ticket_tier"] = ticket_tier

    if search:
        search_regex = {"$regex": search, "$options": "i"}
        query["$or"] = [
            {"full_name":     search_regex},
            {"email":         search_regex},
            {"business_name": search_regex},
            {"phone":         search_regex},
        ]

    # Total count
    total = await db.registrants.count_documents(query)

    # Paginate
    skip = (page - 1) * page_size
    cursor = (
        db.registrants.find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(page_size)
    )
    docs = await cursor.to_list(length=page_size)

    return {
        "total":       total,
        "page":        page,
        "page_size":   page_size,
        "total_pages": -(-total // page_size),  # ceiling division
        "registrants": [_format_registrant(doc) for doc in docs],
    }


@router.get(
    "/registrants/{reference}",
    summary="Get full registrant detail by payment reference",
)
async def get_registrant(
    reference: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
    _:  str = Depends(require_admin),
):
    """Returns the full MongoDB document for a single registrant."""
    doc = await db.registrants.find_one({"payment_reference": reference})
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No registrant found with reference: {reference}",
        )

    # Serialize ObjectId
    doc["_id"] = str(doc["_id"])
    return doc


@router.get(
    "/stats",
    response_model=AdminStats,
    summary="Registration and revenue statistics",
)
async def get_stats(
    db: AsyncIOMotorDatabase = Depends(get_db),
    _:  str = Depends(require_admin),
):
    """
    Returns a full stats breakdown:
    - Total registrants by payment status
    - Breakdown by ticket tier
    - Total verified revenue
    - Emails sent count
    """

    # MongoDB aggregation pipeline
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total":              {"$sum": 1},
                "paid":               {"$sum": {"$cond": [{"$eq": ["$payment_status", "paid"]},    1, 0]}},
                "pending":            {"$sum": {"$cond": [{"$eq": ["$payment_status", "pending"]},  1, 0]}},
                "failed":             {"$sum": {"$cond": [{"$eq": ["$payment_status", "failed"]},   1, 0]}},
                "abandoned":          {"$sum": {"$cond": [{"$eq": ["$payment_status", "abandoned"]}, 1, 0]}},
                "standard":           {"$sum": {"$cond": [{"$eq": ["$ticket_tier", "Standard"]},   1, 0]}},
                "premium":            {"$sum": {"$cond": [{"$eq": ["$ticket_tier", "Premium"]},    1, 0]}},
                "virtual":            {"$sum": {"$cond": [{"$eq": ["$ticket_tier", "Virtual"]},    1, 0]}},
                "total_revenue":      {"$sum": {
                    "$cond": [
                        {"$eq": ["$payment_status", "paid"]},
                        "$ticket_price",
                        0,
                    ]
                }},
                "emails_sent":        {"$sum": {"$cond": ["$confirmation_email_sent", 1, 0]}},
            }
        }
    ]

    result = await db.registrants.aggregate(pipeline).to_list(length=1)

    if not result:
        # No registrants yet — return zeroes
        return AdminStats(
            total_registrants=0,
            paid=0, pending=0, failed=0,
            standard_tickets=0, premium_tickets=0, virtual_tickets=0,
            total_revenue_naira=0, emails_sent=0,
        )

    r = result[0]
    return AdminStats(
        total_registrants=r["total"],
        paid=r["paid"],
        pending=r["pending"],
        failed=r["failed"],
        standard_tickets=r["standard"],
        premium_tickets=r["premium"],
        virtual_tickets=r["virtual"],
        total_revenue_naira=r["total_revenue"],
        emails_sent=r["emails_sent"],
    )


@router.post(
    "/resend-email/{reference}",
    summary="Manually resend confirmation email to a paid registrant",
)
async def resend_confirmation_email(
    reference: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
    _:  str = Depends(require_admin),
):
    """
    Allows the admin to manually resend the confirmation email
    to a paid registrant. Useful if the original email bounced
    or the attendee didn't receive it.
    """

    registrant = await db.registrants.find_one({"payment_reference": reference})
    if not registrant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No registrant found with reference: {reference}",
        )

    if registrant["payment_status"] != PaymentStatus.PAID:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot resend email — payment status is '{registrant['payment_status']}', not 'paid'.",
        )

    if not registrant.get("ticket_token"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket token missing for this registrant. Contact dev support.",
        )

    ticket_url = build_ticket_url(registrant["ticket_token"])

    email_sent = await send_confirmation_email(
        to_email=registrant["email"],
        first_name=registrant["first_name"],
        full_name=registrant["full_name"],
        ticket_tier=registrant["ticket_tier"],
        ticket_price=registrant["ticket_price"],
        payment_reference=reference,
        ticket_url=ticket_url,
    )

    if not email_sent:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Email send failed. Check SES configuration and logs.",
        )

    await db.registrants.update_one(
        {"payment_reference": reference},
        {"$set": {
            "confirmation_email_sent": True,
            "confirmation_email_sent_at": datetime.utcnow(),
        }},
    )

    return {
        "message": f"Confirmation email resent to {registrant['email']}",
        "reference": reference,
    }