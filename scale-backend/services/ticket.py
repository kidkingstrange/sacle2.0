"""
services/ticket.py
Generates and verifies signed JWT tokens used as unique ticket download links.
Each paid registrant gets a token that encodes their payment reference.
The success page uses this token to fetch and display their ticket.
"""

from datetime import datetime, timedelta
from jose import jwt, JWTError
from config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

ALGORITHM = "HS256"
# Ticket links are valid for 1 year (long-lived — attendee may re-download later)
TOKEN_EXPIRE_DAYS = 365


def generate_ticket_token(payment_reference: str, email: str) -> str:
    """
    Generate a signed JWT token encoding the payment reference and email.
    This token is embedded in the ticket download URL sent to the attendee.
    """
    expire = datetime.utcnow() + timedelta(days=TOKEN_EXPIRE_DAYS)
    payload = {
        "sub":  payment_reference,
        "email": email,
        "exp":  expire,
        "iat":  datetime.utcnow(),
        "type": "ticket",
    }
    token = jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)
    logger.info(f"Ticket token generated for ref: {payment_reference}")
    return token


def verify_ticket_token(token: str) -> dict:
    """
    Verify and decode a ticket token.
    Returns the payload dict with 'sub' (payment_reference) and 'email'.
    Raises ValueError if the token is invalid or expired.
    """
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
        if payload.get("type") != "ticket":
            raise ValueError("Invalid token type")
        return payload
    except JWTError as e:
        logger.warning(f"Ticket token verification failed: {e}")
        raise ValueError(f"Invalid or expired ticket token: {e}")


def build_ticket_url(token: str) -> str:
    """
    Build the full ticket download URL to embed in confirmation emails.
    Points to the frontend success page with the token as a query param.
    """
    return f"{settings.ticket_base_url}?token={token}"