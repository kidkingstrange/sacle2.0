# ScaleConference — Full Stack Web Application

> **Scale Conference 2026** · July 17 · ICC, University of Ibadan, Nigeria
> The biggest gathering of ambitious entrepreneurs in Nigeria.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Frontend Pages](#frontend-pages)
- [Backend Architecture](#backend-architecture)
- [API Endpoints](#api-endpoints)
- [Database Collections](#database-collections)
- [Environment Variables](#environment-variables)
- [Local Development](#local-development)
- [Deploying to Render](#deploying-to-render)
- [Post-Deployment Checklist](#post-deployment-checklist)
- [Conference Details](#conference-details)

---

## Project Overview

ScaleConference is a full-stack conference platform featuring:

- A public-facing marketing site with a 30-question business diagnostic quiz
- Tiered ticket registration integrated with **Paystack** payment processing
- Automated email confirmations with downloadable JWT-secured tickets
- An admin dashboard (HTTP Basic Auth) for managing registrants, quiz leads, and resources
- A public resource library with Google Drive integration and download tracking
- Animated coming-soon and 404 pages

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JS, Bootstrap 5.3, AOS, Swiper, PureCounter |
| Fonts | Playfair Display, DM Sans, Montserrat (Google Fonts) |
| Icons | Bootstrap Icons |
| Backend | Python 3.11+, FastAPI, Uvicorn |
| Database | MongoDB (async via Motor) |
| Payments | Paystack (initialize + verify + HMAC webhook) |
| Email | Gmail SMTP (→ AWS SES when ready) |
| Auth | HTTP Basic Auth (admin), JWT HS256 (ticket tokens) |
| Deployment | Render (backend), GitHub (source) |

---

## Project Structure

```
scale-conference/
├── scale-frontend/
│   ├── index.html
│   ├── register.html
│   ├── success.html
│   ├── admin.html
│   ├── resources.html
│   ├── coming-soon.html
│   ├── 404.html
│   └── assets/
│       ├── css/
│       │   ├── main.css
│       │   └── register.css
│       └── js/
│           ├── main.js
│           └── script.js
│
└── scale-backend/
    ├── main.py
    ├── config.py
    ├── database.py
    ├── models.py
    ├── requirements.txt
    ├── .env
    ├── routers/
    │   ├── __init__.py
    │   ├── registration.py
    │   ├── payment.py
    │   ├── admin.py
    │   ├── leads.py
    │   ├── contact.py
    │   └── resources.py
    └── services/
        ├── paystack.py
        ├── email.py
        └── ticket.py
```

---

## Frontend Pages

### `index.html` — Main Site
The primary marketing and diagnostic page. Sections:
- **Hero** — Canvas particle network animation (orange connected dots, mouse-interactive), headline, CTA
- **Stats** — Animated counters (PureCounter), trust bar
- **About** — Feature boxes with 3D tilt-on-hover effect
- **The 6 Phases** — Phase cards populated by `script.js`
- **How It Works** — 4-step process with animated connector line
- **Quiz** — 30-question diagnostic (6 phases × 5 questions, scored 1–5, total /150)
- **Lead Form** — Captures name, email, phone, business details before showing results
- **Results** — SVG score ring animation, phase breakdown grid, personalised Quick Wins
- **Testimonials** — Scroll-reveal cards
- **FAQ** — Tabbed accordion (General / Results / Next Steps) with smooth open/close
- **CTA** — Tier pulse cycle animation (Foundation → Growth → Scale → Freedom)
- **Contact** — Google Maps embed + contact form → `POST /contact`

### `register.html` — Ticket Registration
Three ticket tiers:
| Tier | Price |
|---|---|
| Standard | ₦15,000 |
| Premium | ₦35,000 |
| Virtual | ₦7,500 |

Full registration form → `POST /register` → redirects to Paystack payment URL.

### `success.html` — Payment Confirmation
Reads `?reference=` from Paystack redirect → `GET /payment/verify/{ref}` → `GET /register/ticket/{token}` → displays downloadable ticket (html2canvas).

### `admin.html` — Admin Dashboard
Protected by HTTP Basic Auth. Four tabs:
- **Overview** — Stat cards, tier breakdown chart, recent registrants
- **Registrants** — Paginated, filterable, searchable table; detail modal; resend email button
- **Quiz Leads** — Paginated, filterable, searchable
- **Resources** — Add / edit / delete resources with publish toggle

### `resources.html` — Public Resource Library
Fetches `GET /resources`. Features skeleton loading, category filters, real-time search, download cards with Google Drive direct links, download tracking via `POST /resources/{id}/track-download`.

### `coming-soon.html` — Coming Soon Page
Standalone page with:
- Canvas animation: construction workers building a rising platform while a suited skater rides on top (brand colours: orange `#ff6b1a`, blue `#1e3a8a`, purple `#7b2fff`)
- Countdown timer to July 17 WAT
- Email notification capture

### `404.html` — Not Found Page
On-brand 404 with wobble animation and quick navigation links. Registered as the global not-found handler.

---

## Backend Architecture

### `main.py`
FastAPI application entry point. Mounts all routers, configures CORS, sets up startup/shutdown database lifecycle.

### `config.py`
Pydantic-settings based environment variable management. All config accessed via a single `settings` object.

### `database.py`
Async MongoDB connection via Motor. Creates indexes on startup for performance.

### `models.py`
All Pydantic v2 models for request/response validation.

### Routers

| File | Responsibility |
|---|---|
| `registration.py` | `POST /register`, `GET /register/ticket/{token}` |
| `payment.py` | `GET /payment/verify/{ref}`, `POST /payment/webhook` |
| `admin.py` | All `/admin/*` routes (HTTP Basic Auth protected) |
| `leads.py` | `POST /leads`, `GET /admin/leads` |
| `contact.py` | `POST /contact` |
| `resources.py` | All `/resources` and `/admin/resources` routes |

### Services

| File | Responsibility |
|---|---|
| `paystack.py` | Payment initialization, verification, HMAC webhook validation |
| `email.py` | Gmail SMTP — confirmation, admin notification, score report, contact emails |
| `ticket.py` | JWT token generation (HS256, 1yr expiry) + ticket URL builder |

---

## API Endpoints

```
POST   /register                        Create registration + init Paystack payment
GET    /register/ticket/{token}         Retrieve ticket data by JWT token
GET    /payment/verify/{reference}      Verify Paystack payment + issue ticket
POST   /payment/webhook                 Paystack HMAC-verified webhook handler
POST   /contact                         Submit contact form message
POST   /leads                           Submit quiz lead (answers + scores)
GET    /admin/leads                     List all quiz leads (auth required)
GET    /admin/registrants               List all registrants (auth required)
GET    /admin/registrants/{ref}         Get single registrant detail (auth required)
GET    /admin/stats                     Dashboard stats overview (auth required)
POST   /admin/resend-email/{ref}        Resend confirmation email (auth required)
GET    /resources                       List published resources (public)
GET    /admin/resources                 List all resources incl. drafts (auth required)
POST   /admin/resources                 Create resource (auth required)
PUT    /admin/resources/{id}            Update resource (auth required)
DELETE /admin/resources/{id}            Delete resource (auth required)
POST   /resources/{id}/track-download   Increment download counter (public)
GET    /health                          Health check
```

---

## Database Collections

### `registrants`
Full registration and payment documents. Indexed on `reference`, `email`.

### `leads`
Quiz taker records including: personal details (name, email, phone, business, industry, team size, revenue), all 30 question answers, per-phase scores, total score, growth tier.

### `resources`
| Field | Type | Notes |
|---|---|---|
| `title` | str | |
| `author` | str | |
| `category` | str | |
| `description` | str | |
| `drive_link` | str | Google Drive share link |
| `file_id` | str | Drive file ID for direct download |
| `download_url` | str | Direct download URL |
| `preview_url` | str | Preview URL |
| `cover_color` | str | Hex colour for card |
| `is_published` | bool | Public visibility toggle |
| `download_count` | int | Auto-incremented |
| `created_at` | datetime | |
| `updated_at` | datetime | |

---

## Environment Variables

Create `scale-backend/.env`:

```env
# App
APP_NAME=ScaleConference
DEBUG=False
APP_ENV=production
FRONTEND_URL=https://your-frontend-url.com
SECRET_KEY=your-secret-key-here

# MongoDB
MONGODB_URL=mongodb+srv://user:password@cluster.mongodb.net/
MONGODB_DB_NAME=scaleconference

# Paystack
PAYSTACK_SECRET_KEY=sk_live_xxxx
PAYSTACK_PUBLIC_KEY=pk_live_xxxx
PAYSTACK_WEBHOOK_SECRET=your-webhook-secret

# Email
GMAIL_ADDRESS=deademola.david@gmail.com
GMAIL_APP_PASSWORD=your-app-password
SES_SENDER_NAME=Scale Conference
ADMIN_NOTIFICATION_EMAIL=scaleconference@gmail.com

# Admin Auth
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-strong-password

# Tickets
TICKET_BASE_URL=https://your-backend-url.onrender.com
```

---

## Local Development

### Backend

```bash
cd scale-backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # fill in your values
uvicorn main:app --reload --port 8000
```

API docs available at: `http://localhost:8000/docs`

### Frontend

The frontend is plain HTML/CSS/JS — just open `scale-frontend/index.html` in your browser, or serve it with any static server:

```bash
cd scale-frontend
npx serve .                     # or: python -m http.server 3000
```

Make sure `API_BASE` in each file points to `http://localhost:8000` during development.

---

## Deploying to Render

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "initial commit"
git remote add origin https://github.com/YOUR_USERNAME/scale-conference.git
git branch -M main
git push -u origin main
```

### 2. Deploy Backend on Render

1. Go to [render.com](https://render.com) → **New → Web Service**
2. Connect your GitHub repo
3. Configure:

| Setting | Value |
|---|---|
| **Root Directory** | `scale-backend` |
| **Environment** | Python 3 |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **Plan** | Free |

4. Add all environment variables from the table above under **Environment → Add Environment Variable**
5. Click **Deploy**

### 3. Deploy Frontend on Render

1. **New → Static Site**
2. Connect the same repo
3. Configure:

| Setting | Value |
|---|---|
| **Root Directory** | `scale-frontend` |
| **Build Command** | *(leave blank)* |
| **Publish Directory** | `.` |

4. Click **Deploy**

### 4. Update API_BASE

Once your backend is live, replace `http://localhost:8000` with your Render backend URL in every file that references it:

| File | Location |
|---|---|
| `index.html` | Contact form script block |
| `register.html` | Top of inline script |
| `success.html` | Top of inline script |
| `admin.html` | Top of inline script |
| `resources.html` | Top of inline script |
| `assets/js/script.js` | Top of file |

---

## Post-Deployment Checklist

- [ ] Register Paystack webhook URL: `https://your-backend.onrender.com/payment/webhook`
- [ ] Replace all `API_BASE = 'http://localhost:8000'` with production URL
- [ ] Verify HTTPS is active (required for Paystack webhooks)
- [ ] Test full registration flow end-to-end (register → pay → success → ticket download)
- [ ] Test quiz lead capture and admin dashboard
- [ ] Set strong `ADMIN_USERNAME` and `ADMIN_PASSWORD` in production env
- [ ] Switch email from Gmail SMTP to AWS SES when volume increases
- [ ] Set `DEBUG=False` in production

---

## Conference Details

| Detail | Info |
|---|---|
| **Name** | Scale Conference 2026 |
| **Date** | Thursday, July 17, 2026 |
| **Time** | 9:00 AM – 6:00 PM WAT |
| **Venue** | International Conference Centre, University of Ibadan (ICC, UI), Ibadan |
| **Currency** | NGN (Nigerian Naira) |
| **Contact** | scaleconference@gmail.com |

---

*Built with love for the Scale Conference team.*