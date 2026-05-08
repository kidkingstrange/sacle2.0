"""
services/paystack.py
All Paystack API interactions:
- Initialize a transaction (get auth URL)
- Verify a transaction by reference
- Validate webhook signature
"""

import httpx
import hmac
import hashlib
import logging
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

PAYSTACK_BASE_URL = "https://api.paystack.co"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {settings.paystack_secret_key}",
        "Content-Type": "application/json",
    }


async def initialize_transaction(
    email: str,
    amount_kobo: int,
    reference: str,
    metadata: dict,
    callback_url: str,
) -> dict:
    """
    Initialize a Paystack transaction.
    Returns the full Paystack response dict.
    Raises httpx.HTTPError on failure.

    amount_kobo: amount in kobo (Naira × 100)
    """
    payload = {
        "email":        email,
        "amount":       amount_kobo,
        "reference":    reference,
        "currency":     "NGN",
        "callback_url": callback_url,
        "metadata":     metadata,
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(
            f"{PAYSTACK_BASE_URL}/transaction/initialize",
            json=payload,
            headers=_headers(),
        )
        response.raise_for_status()
        data = response.json()

    if not data.get("status"):
        raise ValueError(f"Paystack init failed: {data.get('message', 'Unknown error')}")

    logger.info(f"Paystack transaction initialized — ref: {reference}")
    return data["data"]  # contains authorization_url, access_code, reference


async def verify_transaction(reference: str) -> dict:
    """
    Verify a Paystack transaction by reference.
    Returns the transaction data dict from Paystack.
    Raises ValueError if payment is not successful.
    """
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            f"{PAYSTACK_BASE_URL}/transaction/verify/{reference}",
            headers=_headers(),
        )
        response.raise_for_status()
        data = response.json()

    if not data.get("status"):
        raise ValueError(f"Paystack verify failed: {data.get('message')}")

    transaction = data["data"]
    logger.info(
        f"Paystack verify — ref: {reference} | "
        f"status: {transaction.get('status')} | "
        f"amount: {transaction.get('amount')}"
    )
    return transaction


def validate_webhook_signature(payload: bytes, signature: str) -> bool:
    """
    Validate that a webhook request genuinely came from Paystack.
    Paystack signs the raw request body with your webhook secret using HMAC-SHA512.
    """
    expected = hmac.new(
        key=settings.paystack_webhook_secret.encode("utf-8"),
        msg=payload,
        digestmod=hashlib.sha512,
    ).hexdigest()

    is_valid = hmac.compare_digest(expected, signature)
    if not is_valid:
        logger.warning("⚠️  Paystack webhook signature mismatch — possible forgery attempt")
    return is_valid


def build_metadata(
    first_name: str,
    last_name: str,
    phone: str,
    business_name: str,
    ticket_tier: str,
) -> dict:
    """Build the metadata dict to send to Paystack (shown in dashboard)."""
    return {
        "custom_fields": [
            {"display_name": "Full Name",    "variable_name": "full_name",    "value": f"{first_name} {last_name}"},
            {"display_name": "Phone",        "variable_name": "phone",        "value": phone},
            {"display_name": "Business",     "variable_name": "business",     "value": business_name},
            {"display_name": "Ticket Tier",  "variable_name": "ticket_tier",  "value": ticket_tier},
        ]
    }