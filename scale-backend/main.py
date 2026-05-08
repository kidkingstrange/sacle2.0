"""
main.py
Scale Conference Backend — FastAPI Application Entry Point

Run locally:
    uvicorn main:app --reload --port 8000

Production:
    uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings
from database import connect_db, close_db
from routers import registration, payment, admin, contact, leads, resources

# ── Logging ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)
settings = get_settings()


# ── Lifespan (startup / shutdown) ────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs on app startup and shutdown.
    Opens and closes the MongoDB connection cleanly.
    """
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    await connect_db()
    yield
    logger.info("Shutting down — closing database connection")
    await close_db()


# ── App ──────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
## Scale Conference 2025 — Registration & Payment API

Handles attendee registration, Paystack payment verification,
AWS SES email delivery, and admin management.

### Flow
1. `POST /register` — submit form, get Paystack auth URL
2. User pays on Paystack
3. Paystack fires webhook → `POST /payment/webhook`
4. Frontend calls `GET /payment/verify/{ref}` after redirect
5. On success, attendee receives confirmation email with ticket link
6. Attendee visits `GET /register/ticket/{token}` to view ticket

### Admin
All `/admin/*` endpoints are protected with HTTP Basic Auth.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ── CORS ─────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:3000",   # local dev
        "http://127.0.0.1:5500",  # VS Code Live Server
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# ── Routers ──────────────────────────────────────────────────────
app.include_router(registration.router)
app.include_router(payment.router)
app.include_router(admin.router)
app.include_router(contact.router)
app.include_router(leads.router)
app.include_router(resources.router)


# ── Root & Health ─────────────────────────────────────────────────
@app.get("/", tags=["Health"], summary="API root")
async def root():
    return {
        "api":     settings.app_name,
        "version": settings.app_version,
        "status":  "running",
        "docs":    "/docs",
    }


@app.get("/health", tags=["Health"], summary="Health check")
async def health_check():
    """Used by load balancers and uptime monitors."""
    return {"status": "healthy"}


# ── Global Exception Handler ──────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception on {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again."},
    )