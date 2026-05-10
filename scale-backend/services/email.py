"""
services/email.py
Handles all transactional emails via Brevo API (HTTPS).
Works on Railway, Render, and any platform — no SMTP port blocking.

Functions:
  send_confirmation_email()  — ticket confirmation to attendee
  send_admin_notification()  — new registration alert to admin
  send_contact_email()       — contact form → admin + auto-reply to sender
  send_score_email()         — quiz score report to lead
"""

import logging
import requests
from config import get_settings

logger   = logging.getLogger(__name__)
settings = get_settings()

BREVO_SEND_URL = "https://api.brevo.com/v3/smtp/email"


# ── Core Brevo sender ─────────────────────────────────────────────

def _send(
    to_email:  str,
    subject:   str,
    html_body: str,
    text_body: str = "",
    reply_to:  str = None,
) -> bool:
    """
    Sends an email via Brevo's transactional API over HTTPS.
    All other functions call this — switching to AWS SES later
    only requires changing this one function.
    """
    payload = {
        "sender": {
            "name":  settings.ses_sender_name,
            "email": settings.gmail_address,
        },
        "to": [{"email": to_email}],
        "subject": subject,
        "htmlContent": html_body,
    }

    if text_body:
        payload["textContent"] = text_body

    if reply_to:
        payload["replyTo"] = {"email": reply_to}

    try:
        response = requests.post(
            BREVO_SEND_URL,
            json=payload,
            headers={
                "accept":       "application/json",
                "content-type": "application/json",
                "api-key":      settings.brevo_api_key,
            },
            timeout=15,
        )

        if response.status_code in (200, 201):
            logger.info(f"Email sent to {to_email} — {subject}")
            return True
        else:
            logger.error(
                f"Brevo error to {to_email}: "
                f"{response.status_code} — {response.text}"
            )
            return False

    except Exception as e:
        logger.error(f"Email send error to {to_email}: {e}")
        return False


# ── 1. Registration Confirmation ──────────────────────────────────

async def send_confirmation_email(
    to_email:          str,
    first_name:        str,
    full_name:         str,
    ticket_tier:       str,
    ticket_price:      int,
    payment_reference: str,
    ticket_url:        str,
) -> bool:
    amount_formatted = f"₦{ticket_price:,}"
    tier_label       = ticket_tier.capitalize()
    subject          = f"Your Scale Conference Ticket — {tier_label}"

    html_body = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 600px; margin: 40px auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }}
    .header {{ background: linear-gradient(135deg, #0d0014 0%, #1a003a 100%); padding: 40px 32px; text-align: center; }}
    .header h1 {{ color: #ffffff; font-size: 26px; margin: 0 0 8px; }}
    .header p  {{ color: rgba(255,255,255,0.7); margin: 0; font-size: 14px; }}
    .accent {{ color: #ff6b1a; }}
    .venue-strip {{ background: #0d0014; color: rgba(255,255,255,0.8); text-align: center; padding: 14px 32px; font-size: 13px; }}
    .venue-strip strong {{ color: #ff6b1a; }}
    .body {{ padding: 36px 32px; }}
    .body h2 {{ font-size: 20px; color: #1a0f08; margin: 0 0 12px; }}
    .body p {{ color: #444; line-height: 1.7; font-size: 15px; margin: 0 0 16px; }}
    .ticket-box {{ background: #faf7f5; border: 2px solid #ff6b1a; border-radius: 10px; padding: 24px; margin: 24px 0; }}
    .ticket-box h3 {{ margin: 0 0 16px; color: #1a0f08; font-size: 17px; }}
    .detail-row {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #ece8e4; font-size: 14px; }}
    .detail-row:last-child {{ border-bottom: none; }}
    .detail-label {{ color: #888; }}
    .detail-value {{ color: #1a0f08; font-weight: 600; }}
    .btn {{ display: block; text-align: center; background: #ff6b1a; color: #ffffff !important; text-decoration: none; padding: 16px 32px; border-radius: 50px; font-weight: 700; font-size: 16px; margin: 28px 0 8px; }}
    .note {{ font-size: 13px; color: #999; text-align: center; }}
    .footer {{ background: #f9f9f9; padding: 24px 32px; text-align: center; border-top: 1px solid #eee; }}
    .footer p {{ font-size: 13px; color: #aaa; margin: 0; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>Scale<span class="accent">Conference</span> 2025</h1>
      <p>Your seat is confirmed. See you there!</p>
    </div>
    <div class="venue-strip">
      <strong>July 17, 2025</strong> &nbsp;|&nbsp;<strong>ICC, UI, Ibadan</strong>
    </div>
    <div class="body">
      <h2>Hi {first_name}, you're in!</h2>
      <p>Thank you for registering for Scale Conference 2025. Your payment has been confirmed and your seat is reserved.</p>
      <div class="ticket-box">
        <h3>Your Ticket Details</h3>
        <div class="detail-row"><span class="detail-label">Name</span><span class="detail-value">{full_name}</span></div>
        <div class="detail-row"><span class="detail-label">Ticket Tier</span><span class="detail-value">{tier_label}</span></div>
        <div class="detail-row"><span class="detail-label">Amount Paid</span><span class="detail-value">{amount_formatted}</span></div>
        <div class="detail-row"><span class="detail-label">Reference</span><span class="detail-value">{payment_reference}</span></div>
        <div class="detail-row"><span class="detail-label">Date</span><span class="detail-value">July 17, 2025</span></div>
        <div class="detail-row"><span class="detail-label">Venue</span><span class="detail-value">ICC, UI, Ibadan</span></div>
      </div>
      <a href="{ticket_url}" class="btn">View &amp; Download My Ticket →</a>
      <p class="note">Bookmark this link — you can re-download your ticket anytime.</p>
      <p>See you on July 17!</p>
    </div>
    <div class="footer">
      <p>© 2025 Scale Conference · ICC, University of Ibadan, Ibadan</p>
    </div>
  </div>
</body>
</html>"""

    text_body = (
        f"Hi {first_name},\n\nYour Scale Conference 2025 ticket is confirmed!\n\n"
        f"Name: {full_name}\nTier: {tier_label}\nAmount: {amount_formatted}\n"
        f"Reference: {payment_reference}\nDate: July 17, 2025\nVenue: ICC, UI, Ibadan\n\n"
        f"View your ticket: {ticket_url}\n\nSee you on July 17!\nThe Scale Conference Team"
    )
    return _send(to_email, subject, html_body, text_body)


# ── 2. Admin New Registration Alert ───────────────────────────────

async def send_admin_notification(
    full_name:         str,
    email:             str,
    phone:             str,
    business_name:     str,
    ticket_tier:       str,
    ticket_price:      int,
    payment_reference: str,
    registered_at,
) -> bool:
    amount_formatted = f"₦{ticket_price:,}"
    subject = f"New Registration — {full_name} ({ticket_tier.capitalize()})"

    html_body = f"""<!DOCTYPE html>
<html>
<head>
  <style>
    body {{ font-family: Arial, sans-serif; background: #f4f4f4; padding: 20px; }}
    .card {{ background: #fff; border-radius: 10px; padding: 28px 32px; max-width: 500px; margin: 0 auto; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
    h2 {{ color: #ff6b1a; margin-top: 0; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
    td {{ padding: 10px 0; border-bottom: 1px solid #eee; font-size: 14px; vertical-align: top; }}
    td:first-child {{ color: #888; width: 38%; padding-right: 12px; }}
    td:last-child {{ color: #1a0f08; font-weight: 600; }}
  </style>
</head>
<body>
  <div class="card">
    <h2>🎉 New Registration!</h2>
    <p>A new attendee just registered for Scale Conference 2025.</p>
    <table>
      <tr><td>Name</td><td>{full_name}</td></tr>
      <tr><td>Email</td><td>{email}</td></tr>
      <tr><td>Phone</td><td>{phone}</td></tr>
      <tr><td>Business</td><td>{business_name}</td></tr>
      <tr><td>Ticket Tier</td><td>{ticket_tier.capitalize()}</td></tr>
      <tr><td>Amount</td><td>{amount_formatted}</td></tr>
      <tr><td>Reference</td><td>{payment_reference}</td></tr>
    </table>
  </div>
</body>
</html>"""

    text_body = (
        f"New registration: {full_name} | {email} | "
        f"{ticket_tier} | {amount_formatted} | Ref: {payment_reference}"
    )
    return _send(settings.admin_notification_email, subject, html_body, text_body)


# ── 3. Contact Form ───────────────────────────────────────────────

async def send_contact_email(
    sender_name:  str,
    sender_email: str,
    subject:      str,
    message:      str,
) -> bool:

    # Notify admin
    admin_html = f"""<!DOCTYPE html>
<html>
<head>
  <style>
    body {{ font-family: Arial, sans-serif; background: #f4f4f4; padding: 20px; }}
    .card {{ background: #fff; border-radius: 10px; padding: 28px 32px; max-width: 560px; margin: 0 auto; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
    .tag {{ display: inline-block; background: rgba(255,107,26,0.12); color: #ff6b1a; font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; padding: 3px 10px; border-radius: 50px; margin-bottom: 16px; }}
    h2 {{ color: #1a0f08; margin: 0 0 20px; font-size: 18px; }}
    table {{ width: 100%; border-collapse: collapse; }}
    td {{ padding: 10px 0; border-bottom: 1px solid #f0ece8; font-size: 14px; vertical-align: top; }}
    td:first-child {{ color: #8a7f78; font-weight: 600; width: 28%; padding-right: 16px; }}
    td:last-child {{ color: #1a1412; }}
    .msg-box {{ background: #faf7f5; border-left: 3px solid #ff6b1a; border-radius: 0 6px 6px 0; padding: 14px 16px; margin-top: 20px; font-size: 14px; line-height: 1.7; color: #333; white-space: pre-wrap; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="tag">Scale Conference · Contact Form</div>
    <h2>New Message Received</h2>
    <table>
      <tr><td>From</td><td><strong>{sender_name}</strong></td></tr>
      <tr><td>Email</td><td><a href="mailto:{sender_email}" style="color:#ff6b1a;">{sender_email}</a></td></tr>
      <tr><td>Subject</td><td>{subject}</td></tr>
    </table>
    <div class="msg-box">{message}</div>
  </div>
</body>
</html>"""

    _send(
        to_email=settings.admin_notification_email,
        subject=f"Contact Form: {subject}",
        html_body=admin_html,
        text_body=f"From: {sender_name} <{sender_email}>\nSubject: {subject}\n\n{message}",
        reply_to=sender_email,
    )

    # Auto-reply
    reply_html = f"""<!DOCTYPE html>
<html>
<head>
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 560px; margin: 40px auto; background: #fff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }}
    .header {{ background: linear-gradient(135deg, #0d0014 0%, #1a003a 100%); padding: 36px 32px; text-align: center; }}
    .header h1 {{ color: #fff; font-size: 22px; margin: 0 0 6px; }}
    .header h1 span {{ color: #ff6b1a; }}
    .header p {{ color: rgba(255,255,255,0.6); font-size: 13px; margin: 0; }}
    .body {{ padding: 32px; }}
    .body h2 {{ font-size: 18px; color: #1a0f08; margin: 0 0 12px; }}
    .body p {{ color: #444; line-height: 1.7; font-size: 15px; margin: 0 0 14px; }}
    .recap {{ background: #faf7f5; border-radius: 8px; padding: 16px 20px; margin: 20px 0; font-size: 14px; color: #555; white-space: pre-wrap; }}
    .footer {{ background: #f9f9f9; padding: 20px 32px; text-align: center; border-top: 1px solid #eee; }}
    .footer p {{ font-size: 12px; color: #aaa; margin: 0; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>Scale<span>Conference.</span></h1>
      <p>Scale Conference 2025 — July 17, ICC UI, Ibadan</p>
    </div>
    <div class="body">
      <h2>Hi {sender_name}, we got your message!</h2>
      <p>Thanks for reaching out. We'll get back to you within <strong>48 business hours</strong>.</p>
      <div class="recap"><strong>Your message:</strong>
<em>Subject: {subject}</em>

{message}</div>
      <p>Urgent? Email us at <a href="mailto:scaleconference@gmail.com" style="color:#ff6b1a;">scaleconference@gmail.com</a></p>
      <p>See you at the conference!</p>
    </div>
    <div class="footer">
      <p>© 2025 Scale Conference · ICC, University of Ibadan, Ibadan</p>
    </div>
  </div>
</body>
</html>"""

    return _send(
        to_email=sender_email,
        subject="We got your message — Scale Conference",
        html_body=reply_html,
        text_body=(
            f"Hi {sender_name},\n\nThanks for your message! "
            f"We'll get back to you within 48 hours.\n\nThe Scale Conference Team"
        ),
    )


# ── 4. Quiz Score Report ──────────────────────────────────────────

PHASE_NAMES = [
    "Mindset & Clarity",
    "The Offer & Money",
    "Acquisition & Growth",
    "Systems & Operations",
    "People & Leadership",
    "Legacy & Vision",
]


async def send_score_email(
    to_email:      str,
    first_name:    str,
    total_score:   int,
    tier:          str,
    phase_scores:  list,
    weakest_phase: str,
) -> bool:
    subject = f"Your Scale Business Diagnostic Results — {total_score}/150"

    tier_colors = {
        "FOUNDATION": "#ef4444",
        "GROWTH":     "#fbbf24",
        "SCALE":      "#7b2fff",
        "FREEDOM":    "#22c55e",
    }
    tier_color = "#ff6b1a"
    for key, color in tier_colors.items():
        if key in tier.upper():
            tier_color = color
            break

    phase_rows = ""
    for i, (name, score) in enumerate(zip(PHASE_NAMES, phase_scores)):
        pct   = round((score / 25) * 100)
        color = "#ef4444" if score < 10 else "#fbbf24" if score <= 17 else "#22c55e"
        phase_rows += f"""
        <tr>
          <td style="padding:10px 0;border-bottom:1px solid #f0ece8;font-size:14px;color:#555;">Phase {i+1}: {name}</td>
          <td style="padding:10px 0;border-bottom:1px solid #f0ece8;font-size:14px;font-weight:700;color:{color};text-align:right;">{score} / 25</td>
        </tr>
        <tr>
          <td colspan="2" style="padding:0 0 10px;border-bottom:1px solid #f0ece8;">
            <div style="background:#f0ece8;border-radius:50px;height:6px;">
              <div style="width:{pct}%;background:{color};height:6px;border-radius:50px;"></div>
            </div>
          </td>
        </tr>"""

    html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="font-family:'Segoe UI',Arial,sans-serif;background:#f4f4f4;margin:0;padding:0;">
  <div style="max-width:600px;margin:40px auto;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">
    <div style="background:linear-gradient(135deg,#0d0014 0%,#1a003a 100%);padding:40px 32px;text-align:center;">
      <h1 style="color:#fff;font-size:24px;margin:0 0 6px;">Scale<span style="color:#ff6b1a;">Conference</span> 2025</h1>
      <p style="color:rgba(255,255,255,0.6);margin:0;font-size:13px;">Your Business Diagnostic Report</p>
    </div>
    <div style="background:#faf7f5;padding:32px;text-align:center;border-bottom:1px solid #ece8e4;">
      <p style="color:#888;font-size:13px;margin:0 0 8px;text-transform:uppercase;letter-spacing:0.08em;">Hi {first_name}, your total score is</p>
      <div style="font-size:64px;font-weight:900;color:#1a0f08;line-height:1;">{total_score}<span style="font-size:24px;color:#888;font-weight:400;">/150</span></div>
      <div style="display:inline-block;margin-top:14px;padding:8px 24px;border-radius:50px;font-weight:700;font-size:14px;background:{tier_color}22;color:{tier_color};border:1px solid {tier_color}55;">{tier}</div>
    </div>
    <div style="padding:32px;">
      <h2 style="font-size:18px;color:#1a0f08;margin:0 0 8px;">Your Phase Breakdown</h2>
      <p style="color:#666;font-size:14px;margin:0 0 20px;">Your weakest area is <strong style="color:{tier_color};">{weakest_phase}</strong> — that's your biggest opportunity.</p>
      <table style="width:100%;border-collapse:collapse;">{phase_rows}</table>
      <div style="margin-top:32px;background:linear-gradient(135deg,rgba(123,47,255,0.08),rgba(255,107,26,0.08));border:1px solid rgba(255,107,26,0.2);border-radius:12px;padding:28px;text-align:center;">
        <h3 style="color:#1a0f08;margin:0 0 8px;font-size:17px;">Ready to close the gap?</h3>
        <p style="color:#555;font-size:14px;margin:0 0 18px;line-height:1.6;">Join us at Scale Conference 2025 on <strong>July 17</strong> at ICC, University of Ibadan.</p>
        <a href="{settings.frontend_url}/register.html" style="display:inline-block;background:#ff6b1a;color:#fff;text-decoration:none;padding:14px 32px;border-radius:50px;font-weight:700;font-size:15px;">Save My Seat →</a>
      </div>
    </div>
    <div style="background:#f9f9f9;padding:20px 32px;text-align:center;border-top:1px solid #eee;">
      <p style="font-size:12px;color:#aaa;margin:0;">© 2025 Scale Conference · ICC, University of Ibadan, Ibadan</p>
    </div>
  </div>
</body>
</html>"""

    text_body = f"Hi {first_name},\n\nScore: {total_score}/150 — {tier}\n\n"
    text_body += "\n".join(
        f"Phase {i+1} {name}: {score}/25"
        for i, (name, score) in enumerate(zip(PHASE_NAMES, phase_scores))
    )
    text_body += (
        f"\n\nWeakest: {weakest_phase}\n\n"
        f"Save your seat: {settings.frontend_url}/register.html\n\n"
        f"The Scale Conference Team"
    )
    return _send(to_email, subject, html_body, text_body)