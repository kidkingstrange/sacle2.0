"""
routers/contact.py
Handles:
  POST /contact  — receives contact form submissions and emails them via AWS SES
"""

import logging
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr

from services.email import send_contact_email
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(prefix="/contact", tags=["Contact"])


class ContactRequest(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str


@router.post(
    "",
    status_code=status.HTTP_200_OK,
    summary="Submit a contact form message",
)
async def submit_contact(payload: ContactRequest):
    """
    Receives a contact form submission from the frontend.
    Sends the message to the admin email via AWS SES.
    Also sends an auto-reply to the sender confirming receipt.
    """

    # Basic length guards
    if len(payload.name.strip()) < 2:
        raise HTTPException(status_code=400, detail="Please enter your full name.")
    if len(payload.subject.strip()) < 3:
        raise HTTPException(status_code=400, detail="Subject is too short.")
    if len(payload.message.strip()) < 10:
        raise HTTPException(status_code=400, detail="Message is too short.")

    sent = await send_contact_email(
        sender_name=payload.name.strip(),
        sender_email=payload.email,
        subject=payload.subject.strip(),
        message=payload.message.strip(),
    )

    if not sent:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not send your message right now. Please email us directly at scaleconference@gmail.com",
        )

    return {"success": True, "message": "Your message has been sent. We'll respond within 48 hours."}