"""
routers/payment.py
Handles:
  POST /payment/webhook          — Paystack webhook (charge.success event)
  GET  /payment/verify/{ref}     — Manual verification (called by frontend after redirect)
"""

import logging
import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from database import get_db
from models import PaymentStatus, VerifyPaymentResponse
from services.paystack import verify_transaction, validate_webhook_signature
from services.ticket import generate_ticket_token, build_ticket_url
from services.email import send_confirmation_email, send_admin_notification
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(prefix="/payment", tags=["Payment"])


async def _complete_registration(
    db: AsyncIOMotorDatabase,
    reference: str,
    paystack_response: dict,
) -> dict | None:
    """
    Shared logic called by both webhook and manual verify.
    - Marks the registrant as paid in MongoDB
    - Generates a signed ticket token
    - Sends confirmation email to attendee
    - Sends admin notification email
    Returns the updated registrant document or None if not found.
    """

    # Fetch registrant
    registrant = await db.registrants.find_one({"payment_reference": reference})
    if not registrant:
        logger.warning(f"Registrant not found for reference: {reference}")
        return None

    # Idempotency — if already paid, skip (webhook can fire multiple times)
    if registrant["payment_status"] == PaymentStatus.PAID:
        logger.info(f"Already paid — skipping duplicate for ref: {reference}")
        return registrant

    # Generate ticket token
    ticket_token = generate_ticket_token(
        payment_reference=reference,
        email=registrant["email"],
    )
    ticket_url = build_ticket_url(ticket_token)

    now = datetime.utcnow()

    # Update MongoDB
    await db.registrants.update_one(
        {"payment_reference": reference},
        {
            "$set": {
                "payment_status":      PaymentStatus.PAID,
                "payment_verified_at": now,
                "paystack_response":   paystack_response,
                "ticket_token":        ticket_token,
                "updated_at":          now,
            }
        },
    )
    logger.info(f"✅ Payment confirmed in DB — ref: {reference}")

    # Fetch updated doc for email sending
    registrant = await db.registrants.find_one({"payment_reference": reference})

    # Send confirmation email to attendee
    email_sent = await send_confirmation_email(
        to_email=registrant["email"],
        first_name=registrant["first_name"],
        full_name=registrant["full_name"],
        ticket_tier=registrant["ticket_tier"],
        ticket_price=registrant["ticket_price"],
        payment_reference=reference,
        ticket_url=ticket_url,
    )

    if email_sent:
        await db.registrants.update_one(
            {"payment_reference": reference},
            {"$set": {
                "confirmation_email_sent": True,
                "confirmation_email_sent_at": now,
            }},
        )

    # Send admin notification
    await send_admin_notification(
        full_name=registrant["full_name"],
        email=registrant["email"],
        phone=registrant["phone"],
        business_name=registrant["business_name"],
        ticket_tier=registrant["ticket_tier"],
        ticket_price=registrant["ticket_price"],
        payment_reference=reference,
        registered_at=registrant["created_at"],
    )

    return registrant


# ── Webhook ──────────────────────────────────────────────────────

@router.post(
    "/webhook",
    status_code=status.HTTP_200_OK,
    summary="Paystack webhook receiver (charge.success)",
    include_in_schema=False,  # Hide from public docs
)
async def paystack_webhook(
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """
    Receives and processes Paystack webhook events.
    Paystack sends a POST with the event payload signed with your webhook secret.
    We validate the signature before processing anything.

    Register this URL in your Paystack dashboard:
    https://dashboard.paystack.com/#/settings/developer → Webhooks
    """

    # 1. Read raw body (needed for signature validation)
    body = await request.body()

    # 2. Validate Paystack signature
    signature = request.headers.get("x-paystack-signature", "")
    if not validate_webhook_signature(body, signature):
        logger.warning("Webhook received with invalid signature — rejected")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature",
        )

    # 3. Parse event
    try:
        event = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload",
        )

    event_type = event.get("event")
    logger.info(f"Paystack webhook received — event: {event_type}")

    # 4. Handle charge.success only
    if event_type == "charge.success":
        data = event.get("data", {})
        reference = data.get("reference")

        if not reference:
            logger.warning("charge.success webhook missing reference field")
            # Still return 200 so Paystack doesn't retry
            return {"status": "ok"}

        # Verify directly with Paystack API (don't trust webhook data alone)
        try:
            verified = await verify_transaction(reference)
            if verified.get("status") == "success":
                await _complete_registration(db, reference, verified)
        except Exception as e:
            logger.error(f"Webhook processing error for {reference}: {e}")
            # Return 200 anyway — we don't want Paystack to keep retrying
            # The manual verify endpoint is the fallback

    # Always return 200 to Paystack
    return {"status": "ok"}


# ── Manual Verify ────────────────────────────────────────────────

@router.get(
    "/verify/{reference}",
    response_model=VerifyPaymentResponse,
    summary="Manually verify a payment by reference (called by frontend after redirect)",
)
async def verify_payment(
    reference: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """
    Called by the frontend after Paystack redirects back to the callback URL.
    The frontend passes the reference from the URL query params here.
    This is the fallback in case the webhook hasn't fired yet.

    Flow:
    1. Check if already marked paid in DB (webhook may have already processed it)
    2. If not, call Paystack API to verify
    3. If verified, complete the registration
    4. Return ticket URL for the frontend to redirect to success page
    """

    # 1. Check DB first
    registrant = await db.registrants.find_one({"payment_reference": reference})
    if not registrant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No registration found for reference: {reference}",
        )

    # 2. Already paid? Return immediately
    if registrant["payment_status"] == PaymentStatus.PAID:
        ticket_token = registrant.get("ticket_token", "")
        ticket_url = build_ticket_url(ticket_token)
        return VerifyPaymentResponse(
            status="paid",
            message="Payment already confirmed.",
            payment_reference=reference,
            ticket_tier=registrant["ticket_tier"],
            attendee_name=registrant["full_name"],
            ticket_url=ticket_url,
            ticket_token=ticket_token,
        )

    # 3. Verify with Paystack API
    try:
        paystack_data = await verify_transaction(reference)
    except Exception as e:
        logger.error(f"Paystack verify API call failed for {reference}: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not reach payment gateway. Please try again.",
        )

    paystack_status = paystack_data.get("status")

    # 4a. Payment successful
    if paystack_status == "success":
        registrant = await _complete_registration(db, reference, paystack_data)
        ticket_token = registrant.get("ticket_token", "")
        ticket_url = build_ticket_url(ticket_token)
        return VerifyPaymentResponse(
            status="paid",
            message="Payment verified and confirmed. Welcome to Scale Conference!",
            payment_reference=reference,
            ticket_tier=registrant["ticket_tier"],
            attendee_name=registrant["full_name"],
            ticket_url=ticket_url,
            ticket_token=ticket_token,
        )

    # 4b. Payment failed or abandoned
    fail_status = (
        PaymentStatus.ABANDONED
        if paystack_status == "abandoned"
        else PaymentStatus.FAILED
    )
    await db.registrants.update_one(
        {"payment_reference": reference},
        {"$set": {
            "payment_status": fail_status,
            "paystack_response": paystack_data,
            "updated_at": datetime.utcnow(),
        }},
    )

    return VerifyPaymentResponse(
        status=fail_status,
        message=f"Payment {fail_status}. Please try registering again.",
        payment_reference=reference,
    )