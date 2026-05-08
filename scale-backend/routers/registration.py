"""
routers/registration.py
Handles:
  POST /register         — validate form, save to MongoDB, initialize Paystack transaction
  GET  /ticket/{token}   — verify token, return ticket data for success page
"""

import uuid
import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from database import get_db
from models import (
    RegistrationRequest,
    InitiatePaymentResponse,
    TicketResponse,
    PaymentStatus,
    TICKET_PRICES,
)
from services.paystack import initialize_transaction, build_metadata
from services.ticket import generate_ticket_token, verify_ticket_token, build_ticket_url
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(prefix="/register", tags=["Registration"])


def _generate_reference(tier: str) -> str:
    """Generate a unique, human-readable Paystack payment reference."""
    uid = uuid.uuid4().hex[:10].upper()
    prefix = {"Standard": "STD", "Premium": "PRM", "Virtual": "VRT"}.get(tier, "SCL")
    return f"SCALE25-{prefix}-{uid}"


@router.post(
    "",
    response_model=InitiatePaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new attendee and initialize payment",
)
async def register(
    payload: RegistrationRequest,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """
    Step 1 of registration flow:
    1. Validate the submitted form data
    2. Check for duplicate email (return error if already paid)
    3. Save registrant to MongoDB with status=pending
    4. Initialize a Paystack transaction
    5. Return the Paystack auth URL for the frontend to redirect to
    """

    # 1. Check for existing PAID registration with same email
    existing = await db.registrants.find_one({
        "email": payload.email.lower(),
        "payment_status": PaymentStatus.PAID,
    })
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A paid registration already exists for {payload.email}. "
                   f"Check your inbox for your confirmation email.",
        )

    # 2. Determine pricing
    tier = payload.ticket_tier
    price_naira = TICKET_PRICES[tier]
    price_kobo  = price_naira * 100

    # 3. Generate unique reference
    reference = _generate_reference(tier.value)

    # 4. Build registrant document
    full_name = f"{payload.first_name} {payload.last_name}"
    ip_address = request.client.host if request.client else None

    registrant_doc = {
        "first_name":     payload.first_name,
        "last_name":      payload.last_name,
        "full_name":      full_name,
        "email":          payload.email.lower(),
        "phone":          payload.phone,
        "business_name":  payload.business_name,
        "role":           payload.role.value,
        "industry":       payload.industry.value,
        "how_heard":      payload.how_heard,
        "ticket_tier":    tier.value,
        "ticket_price":   price_naira,
        "ticket_amount_kobo": price_kobo,
        "payment_reference":  reference,
        "payment_status": PaymentStatus.PENDING,
        "payment_verified_at": None,
        "paystack_response":   None,
        "ticket_token":        None,
        "confirmation_email_sent": False,
        "confirmation_email_sent_at": None,
        "created_at":  datetime.utcnow(),
        "updated_at":  datetime.utcnow(),
        "ip_address":  ip_address,
    }

    # 5. Insert into MongoDB
    try:
        await db.registrants.insert_one(registrant_doc)
        logger.info(f"Registrant saved — email: {payload.email} | ref: {reference}")
    except Exception as e:
        logger.error(f"MongoDB insert failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save registration. Please try again.",
        )

    # 6. Initialize Paystack transaction
    callback_url = f"{settings.frontend_url}/success.html"
    metadata = build_metadata(
        first_name=payload.first_name,
        last_name=payload.last_name,
        phone=payload.phone,
        business_name=payload.business_name,
        ticket_tier=tier.value,
    )

    try:
        paystack_data = await initialize_transaction(
            email=payload.email.lower(),
            amount_kobo=price_kobo,
            reference=reference,
            metadata=metadata,
            callback_url=callback_url,
        )
    except Exception as e:
        logger.error(f"Paystack init failed for {reference}: {e}")
        # Don't delete the DB record — payment can still be verified later
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Payment gateway initialization failed. Please try again.",
        )

    return InitiatePaymentResponse(
        message="Registration saved. Proceed to payment.",
        payment_reference=reference,
        paystack_auth_url=paystack_data["authorization_url"],
        amount=price_naira,
        ticket_tier=tier.value,
    )


@router.get(
    "/ticket/{token}",
    response_model=TicketResponse,
    summary="Retrieve ticket data using a signed token (for success page)",
)
async def get_ticket(
    token: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """
    Called by the frontend success page to load ticket details.
    Verifies the JWT token, fetches the registrant from MongoDB,
    and returns ticket display data only if payment is confirmed.
    """

    # 1. Decode and verify the token
    try:
        payload = verify_ticket_token(token)
        payment_reference = payload["sub"]
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )

    # 2. Fetch registrant from MongoDB
    registrant = await db.registrants.find_one({"payment_reference": payment_reference})
    if not registrant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found. Please contact support.",
        )

    # 3. Confirm payment is paid
    if registrant["payment_status"] != PaymentStatus.PAID:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Payment has not been confirmed yet. "
                   "If you just paid, please wait a moment and refresh.",
        )

    return TicketResponse(
        attendee_name=registrant["full_name"],
        first_name=registrant["first_name"],
        last_name=registrant["last_name"],
        email=registrant["email"],
        business_name=registrant["business_name"],
        ticket_tier=registrant["ticket_tier"],
        ticket_price=registrant["ticket_price"],
        payment_reference=registrant["payment_reference"],
        payment_status=registrant["payment_status"],
        created_at=registrant["created_at"],
    )