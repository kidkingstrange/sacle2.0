"""
models.py
All Pydantic models for:
- Request validation (what the frontend sends)
- Response schemas (what the API returns)
- MongoDB document shape (what gets stored)
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, Literal
from datetime import datetime
from enum import Enum


# ── Enums ────────────────────────────────────────────────────────

class TicketTier(str, Enum):
    STANDARD = "Standard"
    PREMIUM  = "Premium"
    VIRTUAL  = "Virtual"


class PaymentStatus(str, Enum):
    PENDING   = "pending"
    PAID      = "paid"
    FAILED    = "failed"
    ABANDONED = "abandoned"


class Industry(str, Enum):
    CONSULTING    = "Consulting / Coaching"
    ECOMMERCE     = "E-commerce / Retail"
    TECHNOLOGY    = "Technology / SaaS"
    FINANCE       = "Finance / Fintech"
    HEALTHCARE    = "Healthcare / Wellness"
    REAL_ESTATE   = "Real Estate"
    AGRICULTURE   = "Agriculture"
    MEDIA         = "Media / Content"
    MANUFACTURING = "Manufacturing"
    EDUCATION     = "Education"
    OTHER         = "Other"


class Role(str, Enum):
    FOUNDER     = "Founder / CEO"
    CO_FOUNDER  = "Co-Founder"
    DIRECTOR    = "Director / C-Suite"
    MANAGER     = "Manager"
    ENTREPRENEUR = "Entrepreneur"
    CONSULTANT  = "Consultant / Coach"
    INVESTOR    = "Investor"
    STUDENT     = "Student"
    OTHER       = "Other"


class YearsInBusiness(str, Enum):
    LESS_THAN_1 = "Less than 1 year"
    ONE_TO_TWO  = "1–2 years"
    THREE_TO_FIVE = "3–5 years"
    SIX_TO_TEN  = "6–10 years"
    TEN_PLUS    = "10+ years"


class TeamSize(str, Enum):
    SOLO        = "Solo / Just me"
    TWO_TO_FIVE = "2–5 people"
    SIX_TO_15   = "6–15 people"
    SIXTEEN_TO_50 = "16–50 people"
    FIFTY_PLUS  = "50+ people"


class Revenue(str, Enum):
    PRE_REVENUE = "Pre-revenue"
    UNDER_100K  = "Under $100K"
    HUNDRED_TO_500K = "$100K–$500K"
    FIVE_HUNDRED_TO_1M = "$500K–$1M"
    ONE_TO_5M   = "$1M–$5M"
    FIVE_M_PLUS = "$5M+"


# ── Ticket Pricing ───────────────────────────────────────────────

TICKET_PRICES: dict[TicketTier, int] = {
    TicketTier.STANDARD: 15000,
    TicketTier.PREMIUM:  35000,
    TicketTier.VIRTUAL:  7500,
}


# ── Registration Request ─────────────────────────────────────────

class RegistrationRequest(BaseModel):
    """Payload the frontend sends to POST /register"""

    # Personal details
    first_name:   str = Field(..., min_length=1, max_length=80)
    last_name:    str = Field(..., min_length=1, max_length=80)
    email:        EmailStr
    phone:        str = Field(..., min_length=7, max_length=20)
    business_name: str = Field(..., min_length=1, max_length=150)
    role:         Role
    industry:     Industry

    # Conference specific
    ticket_tier:  TicketTier
    how_heard:    Optional[str] = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        digits = "".join(filter(str.isdigit, v))
        if len(digits) < 7:
            raise ValueError("Phone number must have at least 7 digits")
        return v.strip()

    @field_validator("first_name", "last_name", "business_name")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip()


# ── MongoDB Document ─────────────────────────────────────────────

class RegistrantDocument(BaseModel):
    """
    Exact shape of a document in the 'registrants' collection.
    _id is handled by MongoDB automatically.
    """

    # Personal
    first_name:    str
    last_name:     str
    email:         str
    phone:         str
    business_name: str
    role:          str
    industry:      str
    how_heard:     Optional[str] = None

    # Ticket
    ticket_tier:   str
    ticket_price:  int           # in Naira (e.g. 15000)
    ticket_amount_kobo: int      # price × 100 for Paystack

    # Payment
    payment_reference:  Optional[str] = None   # set after Paystack init
    payment_status:     str = PaymentStatus.PENDING
    payment_verified_at: Optional[datetime] = None
    paystack_response:  Optional[dict] = None  # raw Paystack verify response

    # Ticket link token (signed JWT for unique download link)
    ticket_token: Optional[str] = None

    # Email
    confirmation_email_sent: bool = False
    confirmation_email_sent_at: Optional[datetime] = None

    # Meta
    created_at:  datetime = Field(default_factory=datetime.utcnow)
    updated_at:  datetime = Field(default_factory=datetime.utcnow)
    ip_address:  Optional[str] = None


# ── API Responses ────────────────────────────────────────────────

class InitiatePaymentResponse(BaseModel):
    """Returned by POST /register on success"""
    message:             str
    payment_reference:   str
    paystack_auth_url:   str    # redirect user here to pay
    amount:              int    # in Naira
    ticket_tier:         str


class VerifyPaymentResponse(BaseModel):
    """Returned by GET /payment/verify/{reference}"""
    status:             str     # "paid" | "pending" | "failed"
    message:            str
    payment_reference:  str
    ticket_tier:        Optional[str] = None
    attendee_name:      Optional[str] = None
    ticket_url:         Optional[str] = None


class TicketResponse(BaseModel):
    """Returned by GET /ticket/{token} — used to render the success page"""
    attendee_name:     str
    first_name:        str
    last_name:         str
    email:             str
    business_name:     str
    ticket_tier:       str
    ticket_price:      int
    payment_reference: str
    payment_status:    str
    created_at:        datetime


# ── Admin Models ─────────────────────────────────────────────────

class AdminRegistrantSummary(BaseModel):
    """Lightweight registrant record for admin list view"""
    id:                str
    full_name:         str
    email:             str
    phone:             str
    business_name:     str
    ticket_tier:       str
    ticket_price:      int
    payment_status:    str
    payment_reference: Optional[str]
    created_at:        datetime
    confirmation_email_sent: bool


class AdminStats(BaseModel):
    """Dashboard stats for admin"""
    total_registrants:   int
    paid:                int
    pending:             int
    failed:              int
    standard_tickets:    int
    premium_tickets:     int
    virtual_tickets:     int
    total_revenue_naira: int
    emails_sent:         int

# ─────────────────────────────────────────────────────────────
# ADD THESE TO models.py
# ─────────────────────────────────────────────────────────────
from pydantic import BaseModel, EmailStr
from typing import List

class LeadRequest(BaseModel):
    # Personal details (from lead form)
    first_name:    str
    last_name:     str
    email:         EmailStr
    phone:         str
    business_name: str
    industry:      str
    years_in_biz:  str
    team_size:     str
    revenue_range: str

    # Quiz results (computed by script.js before POST)
    answers:       List[int]   # 30 values, each 1–5
    phase_scores:  List[int]   # 6 values, each 0–25
    total_score:   int         # 0–150
    tier:          str         # e.g. "THE SCALE STAGE"
    weakest_phase: str         # e.g. "Systems & Operations"