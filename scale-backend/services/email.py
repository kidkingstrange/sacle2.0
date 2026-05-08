"""
services/email.py
Handles all transactional emails via Gmail SMTP.
Switch to AWS SES later by replacing the _send() helper only.

Functions:
  send_confirmation_email()   — ticket confirmation to attendee
  send_admin_notification()   — new registration alert to admin
  send_contact_email()        — contact form message to admin + auto-reply to sender
"""

import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


# ── Core SMTP sender ─────────────────────────────────────────────

def _send(to_email: str, subject: str, html_body: str, text_body: str = "", reply_to: str = None) -> bool:
    """
    Sends an email via Gmail SMTP.
    All other functions in this file call this — so switching to SES later
    only requires changing this one function.
    """
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"{settings.ses_sender_name} <{settings.gmail_address}>"
        msg["To"]      = to_email
        if reply_to:
            msg["Reply-To"] = reply_to

        if text_body:
            msg.attach(MIMEText(text_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(settings.gmail_address, settings.gmail_app_password)
            server.sendmail(settings.gmail_address, [to_email], msg.as_string())

        logger.info(f"Email sent to {to_email} — {subject}")
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error("Gmail SMTP auth failed — check GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
        return False
    except Exception as e:
        logger.error(f"Email send error to {to_email}: {e}")
        return False


# ── 1. Registration Confirmation ─────────────────────────────────

async def send_confirmation_email(
    to_email: str,
    first_name: str,
    full_name: str,
    ticket_tier: str,
    ticket_price: int,
    payment_reference: str,
    ticket_url: str,
) -> bool:
    """
    Sends a ticket confirmation email to the attendee after payment is verified.
    """
    amount_formatted = f"₦{ticket_price:,}"
    tier_label       = ticket_tier.capitalize()
    subject          = f"Your Scale Conference Ticket — {tier_label}"

    html_body = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 600px; margin: 40px auto; background: #ffffff; border-radius: 12px;
                overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }}
    .header {{ background: linear-gradient(135deg, #0d0014 0%, #1a003a 100%);
               padding: 40px 32px; text-align: center; }}
    .header h1 {{ color: #ffffff; font-size: 26px; margin: 0 0 8px; }}
    .header p  {{ color: rgba(255,255,255,0.7); margin: 0; font-size: 14px; }}
    .accent    {{ color: #ff6b1a; }}
    .venue-strip {{ background: #0d0014; color: rgba(255,255,255,0.8); text-align: center;
                    padding: 14px 32px; font-size: 13px; }}
    .venue-strip strong {{ color: #ff6b1a; }}
    .body  {{ padding: 36px 32px; }}
    .body h2 {{ font-size: 20px; color: #1a0f08; margin: 0 0 12px; }}
    .body p  {{ color: #444; line-height: 1.7; font-size: 15px; margin: 0 0 16px; }}
    .ticket-box {{ background: #faf7f5; border: 2px solid #ff6b1a; border-radius: 10px;
                   padding: 24px; margin: 24px 0; }}
    .ticket-box h3 {{ margin: 0 0 16px; color: #1a0f08; font-size: 17px; }}
    .detail-row {{ display: flex; justify-content: space-between; padding: 8px 0;
                   border-bottom: 1px solid #ece8e4; font-size: 14px; }}
    .detail-row:last-child {{ border-bottom: none; }}
    .detail-label {{ color: #888; }}
    .detail-value {{ color: #1a0f08; font-weight: 600; }}
    .btn  {{ display: block; text-align: center; background: #ff6b1a; color: #ffffff !important;
             text-decoration: none; padding: 16px 32px; border-radius: 50px;
             font-weight: 700; font-size: 16px; margin: 28px 0 8px; }}
    .note {{ font-size: 13px; color: #999; text-align: center; }}
    .footer {{ background: #f9f9f9; padding: 24px 32px; text-align: center;
               border-top: 1px solid #eee; }}
    .footer p {{ font-size: 13px; color: #aaa; margin: 0; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>Scale<span class="accent">Conference</span> 2026</h1>
      <p>Your seat is confirmed. See you there!</p>
    </div>
    <div class="venue-strip">
      <strong>July 17, 2026</strong> &nbsp;|&nbsp;
      <strong>International Conference Centre, UI, Ibadan</strong>
    </div>
    <div class="body">
      <h2>Hi {first_name}, you're in!</h2>
      <p>Thank you for registering for the Scale Conference 2026. Your payment has been
         confirmed and your seat is reserved. Below are your ticket details.</p>

      <div class="ticket-box">
        <h3>Your Ticket Details</h3>
        <div class="detail-row">
          <span class="detail-label">Name: </span>
          <span class="detail-value">{full_name}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Ticket Tier: </span>
          <span class="detail-value">{tier_label}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Amount Paid: </span>
          <span class="detail-value">{amount_formatted}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Payment Reference: </span>
          <span class="detail-value">{payment_reference}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Event Date: </span>
          <span class="detail-value">July 17, 2026</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Venue: </span>
          <span class="detail-value">ICC, UI, Ibadan</span>
        </div>
      </div>

      <a href="{ticket_url}" class="btn">View &amp; Download My Ticket →</a>
      <p class="note">Bookmark this link — you can re-download your ticket anytime.</p>
      <p>If you have any questions, reply to this email and we'll get back to you.</p>
      <p>See you on July 17!</p>
    </div>
    <div class="footer">
      <p>© 2026 Scale Conference · International Conference Centre, UI, Ibadan</p>
      <p style="margin-top:6px;">
        If you didn't register for this event, please ignore this email.
      </p>
    </div>
  </div>
</body>
</html>
"""

    text_body = f"""
Hi {first_name},

Your Scale Conference 2026 ticket is confirmed!

Ticket Details:
- Name:      {full_name}
- Tier:      {tier_label}
- Amount:    {amount_formatted}
- Reference: {payment_reference}
- Date:      July 17, 2026
- Venue:     ICC, UI, Ibadan

View and download your ticket here:
{ticket_url}

See you on July 17!
The Scale Conference Team
"""

    return _send(to_email, subject, html_body, text_body)


# ── 2. Admin New Registration Alert ─────────────────────────────

async def send_admin_notification(
    full_name: str,
    email: str,
    phone: str,
    business_name: str,
    ticket_tier: str,
    ticket_price: int,
    payment_reference: str,
    registered_at,
) -> bool:
    """
    Sends a new registration alert to the admin inbox.
    """
    amount_formatted = f"₦{ticket_price:,}"
    subject = f"New Registration — {full_name} ({ticket_tier.capitalize()})"

    html_body = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body  {{ font-family: Arial, sans-serif; background: #f4f4f4; padding: 20px; }}
    .card {{ background: #fff; border-radius: 10px; padding: 28px 32px; max-width: 500px;
             margin: 0 auto; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
    h2   {{ color: #ff6b1a; margin-top: 0; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
    td   {{ padding: 10px 0; border-bottom: 1px solid #eee; font-size: 14px;
             vertical-align: top; }}
    td:first-child {{ color: #888; width: 38%; padding-right: 12px; }}
    td:last-child  {{ color: #1a0f08; font-weight: 600; }}
  </style>
</head>
<body>
  <div class="card">
    <h2>New Registration!</h2>
    <p>A new attendee just registered for Scale Conference 2026.</p>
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
</html>
"""

    text_body = (
        f"New registration: {full_name} | {email} | "
        f"{ticket_tier} | {amount_formatted} | Ref: {payment_reference}"
    )

    return _send(settings.admin_notification_email, subject, html_body, text_body)


# ── 3. Contact Form ──────────────────────────────────────────────

async def send_contact_email(
    sender_name: str,
    sender_email: str,
    subject: str,
    message: str,
) -> bool:
    """
    1. Forwards the contact form message to the admin inbox (with Reply-To set).
    2. Sends an auto-reply to the person who submitted the form.
    """

    # ── Notify admin ─────────────────────────────────────────
    admin_subject = f"Contact Form: {subject}"

    admin_html = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body  {{ font-family: Arial, sans-serif; background: #f4f4f4; padding: 20px; }}
    .card {{ background: #fff; border-radius: 10px; padding: 28px 32px; max-width: 560px;
             margin: 0 auto; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
    .tag  {{ display: inline-block; background: rgba(255,107,26,0.12); color: #ff6b1a;
             font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
             padding: 3px 10px; border-radius: 50px; margin-bottom: 16px; }}
    h2   {{ color: #1a0f08; margin: 0 0 20px; font-size: 18px; }}
    table {{ width: 100%; border-collapse: collapse; }}
    td   {{ padding: 10px 0; border-bottom: 1px solid #f0ece8; font-size: 14px;
             vertical-align: top; }}
    td:first-child {{ color: #8a7f78; font-weight: 600; width: 28%; padding-right: 16px; }}
    td:last-child  {{ color: #1a1412; }}
    .msg-box {{ background: #faf7f5; border-left: 3px solid #ff6b1a; border-radius: 0 6px 6px 0;
                padding: 14px 16px; margin-top: 20px; font-size: 14px; line-height: 1.7;
                color: #333; white-space: pre-wrap; }}
    .reply-note {{ margin-top: 16px; font-size: 12px; color: #8a7f78; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="tag">Scale Conference · Contact Form</div>
    <h2>New Message Received</h2>
    <table>
      <tr><td>From</td><td><strong>{sender_name}</strong></td></tr>
      <tr><td>Email</td>
          <td><a href="mailto:{sender_email}" style="color:#ff6b1a;">{sender_email}</a></td></tr>
      <tr><td>Subject</td><td>{subject}</td></tr>
    </table>
    <div class="msg-box">{message}</div>
    <p class="reply-note">
      Hit <strong>Reply</strong> to respond directly to {sender_name}.
    </p>
  </div>
</body>
</html>
"""

    _send(
        to_email=settings.admin_notification_email,
        subject=admin_subject,
        html_body=admin_html,
        text_body=f"From: {sender_name} <{sender_email}>\nSubject: {subject}\n\n{message}",
        reply_to=sender_email,
    )

    # ── Auto-reply to sender ─────────────────────────────────
    reply_subject = "We got your message — Scale Conference"

    reply_html = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 560px; margin: 40px auto; background: #fff; border-radius: 12px;
                overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }}
    .header {{ background: linear-gradient(135deg, #0d0014 0%, #1a003a 100%);
               padding: 36px 32px; text-align: center; }}
    .header h1 {{ color: #fff; font-size: 22px; margin: 0 0 6px; }}
    .header h1 span {{ color: #ff6b1a; }}
    .header p  {{ color: rgba(255,255,255,0.6); font-size: 13px; margin: 0; }}
    .body {{ padding: 32px; }}
    .body h2 {{ font-size: 18px; color: #1a0f08; margin: 0 0 12px; }}
    .body p  {{ color: #444; line-height: 1.7; font-size: 15px; margin: 0 0 14px; }}
    .recap {{ background: #faf7f5; border-radius: 8px; padding: 16px 20px; margin: 20px 0;
              font-size: 14px; color: #555; white-space: pre-wrap; }}
    .footer {{ background: #f9f9f9; padding: 20px 32px; text-align: center;
               border-top: 1px solid #eee; }}
    .footer p {{ font-size: 12px; color: #aaa; margin: 0; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>Scale<span>Conference.</span></h1>
      <p>Scale Conference 2026 — July 17, ICC UI, Ibadan</p>
    </div>
    <div class="body">
      <h2>Hi {sender_name}, we got your message!</h2>
      <p>Thanks for reaching out. A member of our team will review your message and
         get back to you within <strong>48 business hours</strong>.</p>
      <div class="recap"><strong>Your message:</strong>
<em>Subject: {subject}</em>

{message}</div>
      <p>If your question is urgent, email us directly at
         <a href="mailto:scaleconference@gmail.com" style="color:#ff6b1a;">
           scaleconference@gmail.com
         </a>.
      </p>
      <p>See you at the conference!</p>
    </div>
    <div class="footer">
      <p>© 2026 Scale Conference · ICC, University of Ibadan, Ibadan</p>
    </div>
  </div>
</body>
</html>
"""

    return _send(
        to_email=sender_email,
        subject=reply_subject,
        html_body=reply_html,
        text_body=(
            f"Hi {sender_name},\n\n"
            f"Thanks for your message! We'll get back to you within 48 hours.\n\n"
            f"The Scale Conference Team"
        ),
    )

"""
services/email.py
Handles all transactional emails via Gmail SMTP.
Switch to AWS SES later by replacing the _send() helper only.

Functions:
  send_confirmation_email()   — ticket confirmation to attendee
  send_admin_notification()   — new registration alert to admin
  send_contact_email()        — contact form message to admin + auto-reply to sender
"""

import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


# ── Core SMTP sender ─────────────────────────────────────────────

def _send(to_email: str, subject: str, html_body: str, text_body: str = "", reply_to: str = None) -> bool:
    """
    Sends an email via Gmail SMTP.
    All other functions in this file call this — so switching to SES later
    only requires changing this one function.
    """
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"{settings.ses_sender_name} <{settings.gmail_address}>"
        msg["To"]      = to_email
        if reply_to:
            msg["Reply-To"] = reply_to

        if text_body:
            msg.attach(MIMEText(text_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(settings.gmail_address, settings.gmail_app_password)
            server.sendmail(settings.gmail_address, [to_email], msg.as_string())

        logger.info(f"Email sent to {to_email} — {subject}")
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error("Gmail SMTP auth failed — check GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
        return False
    except Exception as e:
        logger.error(f"Email send error to {to_email}: {e}")
        return False


# ── 1. Registration Confirmation ─────────────────────────────────

async def send_confirmation_email(
    to_email: str,
    first_name: str,
    full_name: str,
    ticket_tier: str,
    ticket_price: int,
    payment_reference: str,
    ticket_url: str,
) -> bool:
    """
    Sends a ticket confirmation email to the attendee after payment is verified.
    """
    amount_formatted = f"₦{ticket_price:,}"
    tier_label       = ticket_tier.capitalize()
    subject          = f"Your Scale Conference Ticket — {tier_label}"

    html_body = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 600px; margin: 40px auto; background: #ffffff; border-radius: 12px;
                overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }}
    .header {{ background: linear-gradient(135deg, #0d0014 0%, #1a003a 100%);
               padding: 40px 32px; text-align: center; }}
    .header h1 {{ color: #ffffff; font-size: 26px; margin: 0 0 8px; }}
    .header p  {{ color: rgba(255,255,255,0.7); margin: 0; font-size: 14px; }}
    .accent    {{ color: #ff6b1a; }}
    .venue-strip {{ background: #0d0014; color: rgba(255,255,255,0.8); text-align: center;
                    padding: 14px 32px; font-size: 13px; }}
    .venue-strip strong {{ color: #ff6b1a; }}
    .body  {{ padding: 36px 32px; }}
    .body h2 {{ font-size: 20px; color: #1a0f08; margin: 0 0 12px; }}
    .body p  {{ color: #444; line-height: 1.7; font-size: 15px; margin: 0 0 16px; }}
    .ticket-box {{ background: #faf7f5; border: 2px solid #ff6b1a; border-radius: 10px;
                   padding: 24px; margin: 24px 0; }}
    .ticket-box h3 {{ margin: 0 0 16px; color: #1a0f08; font-size: 17px; }}
    .detail-row {{ display: flex; justify-content: space-between; padding: 8px 0;
                   border-bottom: 1px solid #ece8e4; font-size: 14px; }}
    .detail-row:last-child {{ border-bottom: none; }}
    .detail-label {{ color: #888; }}
    .detail-value {{ color: #1a0f08; font-weight: 600; }}
    .btn  {{ display: block; text-align: center; background: #ff6b1a; color: #ffffff !important;
             text-decoration: none; padding: 16px 32px; border-radius: 50px;
             font-weight: 700; font-size: 16px; margin: 28px 0 8px; }}
    .note {{ font-size: 13px; color: #999; text-align: center; }}
    .footer {{ background: #f9f9f9; padding: 24px 32px; text-align: center;
               border-top: 1px solid #eee; }}
    .footer p {{ font-size: 13px; color: #aaa; margin: 0; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>Scale<span class="accent">Conference</span> 2026</h1>
      <p>Your seat is confirmed. See you there!</p>
    </div>
    <div class="venue-strip">
      <strong>July 17, 2026</strong> &nbsp;|&nbsp;
      <strong>International Conference Centre, UI, Ibadan</strong>
    </div>
    <div class="body">
      <h2>Hi {first_name}, you're in!</h2>
      <p>Thank you for registering for the Scale Conference 2026. Your payment has been
         confirmed and your seat is reserved. Below are your ticket details.</p>

      <div class="ticket-box">
        <h3>Your Ticket Details</h3>
        <div class="detail-row">
          <span class="detail-label">Name</span>
          <span class="detail-value">{full_name}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Ticket Tier</span>
          <span class="detail-value">{tier_label}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Amount Paid</span>
          <span class="detail-value">{amount_formatted}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Payment Reference</span>
          <span class="detail-value">{payment_reference}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Date</span>
          <span class="detail-value">July 17, 2026</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Venue</span>
          <span class="detail-value">ICC, UI, Ibadan</span>
        </div>
      </div>

      <a href="{ticket_url}" class="btn">View &amp; Download My Ticket →</a>
      <p class="note">Bookmark this link — you can re-download your ticket anytime.</p>
      <p>If you have any questions, reply to this email and we'll get back to you.</p>
      <p>See you on July 17!</p>
    </div>
    <div class="footer">
      <p>© 2026 Scale Conference · International Conference Centre, UI, Ibadan</p>
      <p style="margin-top:6px;">
        If you didn't register for this event, please ignore this email.
      </p>
    </div>
  </div>
</body>
</html>
"""

    text_body = f"""
Hi {first_name},

Your Scale Conference 2026 ticket is confirmed!

Ticket Details:
- Name:      {full_name}
- Tier:      {tier_label}
- Amount:    {amount_formatted}
- Reference: {payment_reference}
- Date:      July 17, 2026
- Venue:     ICC, UI, Ibadan

View and download your ticket here:
{ticket_url}

See you on July 17!
The Scale Conference Team
"""

    return _send(to_email, subject, html_body, text_body)


# ── 2. Admin New Registration Alert ─────────────────────────────

async def send_admin_notification(
    full_name: str,
    email: str,
    phone: str,
    business_name: str,
    ticket_tier: str,
    ticket_price: int,
    payment_reference: str,
    registered_at,
) -> bool:
    """
    Sends a new registration alert to the admin inbox.
    """
    amount_formatted = f"₦{ticket_price:,}"
    subject = f"New Registration — {full_name} ({ticket_tier.capitalize()})"

    html_body = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body  {{ font-family: Arial, sans-serif; background: #f4f4f4; padding: 20px; }}
    .card {{ background: #fff; border-radius: 10px; padding: 28px 32px; max-width: 500px;
             margin: 0 auto; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
    h2   {{ color: #ff6b1a; margin-top: 0; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
    td   {{ padding: 10px 0; border-bottom: 1px solid #eee; font-size: 14px;
             vertical-align: top; }}
    td:first-child {{ color: #888; width: 38%; padding-right: 12px; }}
    td:last-child  {{ color: #1a0f08; font-weight: 600; }}
  </style>
</head>
<body>
  <div class="card">
    <h2>New Registration!</h2>
    <p>A new attendee just registered for Scale Conference 2026.</p>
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
</html>
"""

    text_body = (
        f"New registration: {full_name} | {email} | "
        f"{ticket_tier} | {amount_formatted} | Ref: {payment_reference}"
    )

    return _send(settings.admin_notification_email, subject, html_body, text_body)


# ── 3. Contact Form ──────────────────────────────────────────────

async def send_contact_email(
    sender_name: str,
    sender_email: str,
    subject: str,
    message: str,
) -> bool:
    """
    1. Forwards the contact form message to the admin inbox (with Reply-To set).
    2. Sends an auto-reply to the person who submitted the form.
    """

    # ── Notify admin ─────────────────────────────────────────
    admin_subject = f"Contact Form: {subject}"

    admin_html = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body  {{ font-family: Arial, sans-serif; background: #f4f4f4; padding: 20px; }}
    .card {{ background: #fff; border-radius: 10px; padding: 28px 32px; max-width: 560px;
             margin: 0 auto; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
    .tag  {{ display: inline-block; background: rgba(255,107,26,0.12); color: #ff6b1a;
             font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
             padding: 3px 10px; border-radius: 50px; margin-bottom: 16px; }}
    h2   {{ color: #1a0f08; margin: 0 0 20px; font-size: 18px; }}
    table {{ width: 100%; border-collapse: collapse; }}
    td   {{ padding: 10px 0; border-bottom: 1px solid #f0ece8; font-size: 14px;
             vertical-align: top; }}
    td:first-child {{ color: #8a7f78; font-weight: 600; width: 28%; padding-right: 16px; }}
    td:last-child  {{ color: #1a1412; }}
    .msg-box {{ background: #faf7f5; border-left: 3px solid #ff6b1a; border-radius: 0 6px 6px 0;
                padding: 14px 16px; margin-top: 20px; font-size: 14px; line-height: 1.7;
                color: #333; white-space: pre-wrap; }}
    .reply-note {{ margin-top: 16px; font-size: 12px; color: #8a7f78; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="tag">Scale Conference · Contact Form</div>
    <h2>New Message Received</h2>
    <table>
      <tr><td>From</td><td><strong>{sender_name}</strong></td></tr>
      <tr><td>Email</td>
          <td><a href="mailto:{sender_email}" style="color:#ff6b1a;">{sender_email}</a></td></tr>
      <tr><td>Subject</td><td>{subject}</td></tr>
    </table>
    <div class="msg-box">{message}</div>
    <p class="reply-note">
      Hit <strong>Reply</strong> to respond directly to {sender_name}.
    </p>
  </div>
</body>
</html>
"""

    _send(
        to_email=settings.admin_notification_email,
        subject=admin_subject,
        html_body=admin_html,
        text_body=f"From: {sender_name} <{sender_email}>\nSubject: {subject}\n\n{message}",
        reply_to=sender_email,
    )

    # ── Auto-reply to sender ─────────────────────────────────
    reply_subject = "We got your message — Scale Conference"

    reply_html = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 560px; margin: 40px auto; background: #fff; border-radius: 12px;
                overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }}
    .header {{ background: linear-gradient(135deg, #0d0014 0%, #1a003a 100%);
               padding: 36px 32px; text-align: center; }}
    .header h1 {{ color: #fff; font-size: 22px; margin: 0 0 6px; }}
    .header h1 span {{ color: #ff6b1a; }}
    .header p  {{ color: rgba(255,255,255,0.6); font-size: 13px; margin: 0; }}
    .body {{ padding: 32px; }}
    .body h2 {{ font-size: 18px; color: #1a0f08; margin: 0 0 12px; }}
    .body p  {{ color: #444; line-height: 1.7; font-size: 15px; margin: 0 0 14px; }}
    .recap {{ background: #faf7f5; border-radius: 8px; padding: 16px 20px; margin: 20px 0;
              font-size: 14px; color: #555; white-space: pre-wrap; }}
    .footer {{ background: #f9f9f9; padding: 20px 32px; text-align: center;
               border-top: 1px solid #eee; }}
    .footer p {{ font-size: 12px; color: #aaa; margin: 0; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>ScaleConference<span>.</span></h1>
      <p>Scale Conference 2026 — July 17, ICC UI, Ibadan</p>
    </div>
    <div class="body">
      <h2>Hi {sender_name}, we got your message!</h2>
      <p>Thanks for reaching out. A member of our team will review your message and
         get back to you within <strong>48 business hours</strong>.</p>
      <div class="recap"><strong>Your message:</strong>
<em>Subject: {subject}</em>

{message}</div>
      <p>If your question is urgent, email us directly at
         <a href="mailto:scaleconference@gmail.com" style="color:#ff6b1a;">
           scaleconference@gmail.com
         </a>.
      </p>
      <p>See you at the conference!</p>
    </div>
    <div class="footer">
      <p>© 2026 Scale Conference · ICC, University of Ibadan, Ibadan</p>
    </div>
  </div>
</body>
</html>
"""

    return _send(
        to_email=sender_email,
        subject=reply_subject,
        html_body=reply_html,
        text_body=(
            f"Hi {sender_name},\n\n"
            f"Thanks for your message! We'll get back to you within 48 hours.\n\n"
            f"The Scale Conference Team"
        ),
    )


# ── 4. Quiz Score Report ─────────────────────────────────────────

PHASE_NAMES = [
    "Mindset & Clarity",
    "The Offer & Money",
    "Acquisition & Growth",
    "Systems & Operations",
    "People & Leadership",
    "Legacy & Vision",
]

async def send_score_email(
    to_email: str,
    first_name: str,
    total_score: int,
    tier: str,
    phase_scores: list,
    weakest_phase: str,
) -> bool:
    """
    Sends the quiz taker a copy of their score report —
    total score, tier, phase breakdown, and a call to action.
    """

    subject = f"Your Scale Business Diagnostic Results — {total_score}/150"

    # Tier colour mapping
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

    # Phase breakdown rows
    phase_rows = ""
    for i, (name, score) in enumerate(zip(PHASE_NAMES, phase_scores)):
        pct   = round((score / 25) * 100)
        color = "#ef4444" if score < 10 else "#fbbf24" if score <= 17 else "#22c55e"
        phase_rows += f"""
        <tr>
          <td style="padding:10px 0;border-bottom:1px solid #f0ece8;font-size:14px;color:#555;">
            Phase {i+1}: {name}
          </td>
          <td style="padding:10px 0;border-bottom:1px solid #f0ece8;font-size:14px;
                     font-weight:700;color:{color};text-align:right;">
            {score} / 25
          </td>
        </tr>
        <tr>
          <td colspan="2" style="padding:0 0 10px;border-bottom:1px solid #f0ece8;">
            <div style="background:#f0ece8;border-radius:50px;height:6px;">
              <div style="width:{pct}%;background:{color};height:6px;border-radius:50px;"></div>
            </div>
          </td>
        </tr>"""

    html_body = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="font-family:'Segoe UI',Arial,sans-serif;background:#f4f4f4;margin:0;padding:0;">
  <div style="max-width:600px;margin:40px auto;background:#fff;border-radius:12px;
              overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">

    <!-- Header -->
    <div style="background:linear-gradient(135deg,#0d0014 0%,#1a003a 100%);
                padding:40px 32px;text-align:center;">
      <h1 style="color:#fff;font-size:24px;margin:0 0 6px;">
        Scale<span style="color:#ff6b1a;">Conference</span> 2026
      </h1>
      <p style="color:rgba(255,255,255,0.6);margin:0;font-size:13px;">
        Your Business Diagnostic Report
      </p>
    </div>

    <!-- Score hero -->
    <div style="background:#faf7f5;padding:32px;text-align:center;
                border-bottom:1px solid #ece8e4;">
      <p style="color:#888;font-size:13px;margin:0 0 8px;text-transform:uppercase;
                letter-spacing:0.08em;">Hi {first_name}, your total score is</p>
      <div style="font-size:64px;font-weight:900;color:#1a0f08;line-height:1;">
        {total_score}
        <span style="font-size:24px;color:#888;font-weight:400;">/150</span>
      </div>
      <div style="display:inline-block;margin-top:14px;padding:8px 24px;
                  border-radius:50px;font-weight:700;font-size:14px;
                  background:{tier_color}22;color:{tier_color};
                  border:1px solid {tier_color}55;">
        {tier}
      </div>
    </div>

    <!-- Body -->
    <div style="padding:32px;">
      <h2 style="font-size:18px;color:#1a0f08;margin:0 0 8px;">
        Your Phase Breakdown
      </h2>
      <p style="color:#666;font-size:14px;margin:0 0 20px;">
        Each phase is scored out of 25. Your weakest area is
        <strong style="color:{tier_color};">{weakest_phase}</strong> —
        that's where your biggest opportunity lies right now.
      </p>

      <table style="width:100%;border-collapse:collapse;">
        {phase_rows}
      </table>

      <!-- CTA -->
      <div style="margin-top:32px;background:linear-gradient(135deg,
                  rgba(123,47,255,0.08),rgba(255,107,26,0.08));
                  border:1px solid rgba(255,107,26,0.2);border-radius:12px;
                  padding:28px;text-align:center;">
        <h3 style="color:#1a0f08;margin:0 0 8px;font-size:17px;">
          Ready to close the gap?
        </h3>
        <p style="color:#555;font-size:14px;margin:0 0 18px;line-height:1.6;">
          Join us at Scale Conference 2026 on <strong>July 17</strong> at
          ICC, University of Ibadan, where you'll learn exactly how to move
          from your current stage to the next one.
        </p>
        <a href="{settings.frontend_url}/register.html"
           style="display:inline-block;background:#ff6b1a;color:#fff;
                  text-decoration:none;padding:14px 32px;border-radius:50px;
                  font-weight:700;font-size:15px;">
          Save My Seat →
        </a>
      </div>

      <p style="color:#999;font-size:12px;text-align:center;margin-top:24px;">
        Want to discuss your results? Reply to this email — we read every message.
      </p>
    </div>

    <!-- Footer -->
    <div style="background:#f9f9f9;padding:20px 32px;text-align:center;
                border-top:1px solid #eee;">
      <p style="font-size:12px;color:#aaa;margin:0;">
        © 2026 Scale Conference · ICC, University of Ibadan, Ibadan
      </p>
    </div>

  </div>
</body>
</html>
"""

    text_body = f"""
Hi {first_name},

Your Scale Business Diagnostic Results:

Total Score: {total_score} / 150
Tier: {tier}

Phase Breakdown:
""" + "\n".join(
        f"  Phase {i+1} {name}: {score}/25"
        for i, (name, score) in enumerate(zip(PHASE_NAMES, phase_scores))
    ) + f"""

Your weakest area is: {weakest_phase}
This is where your biggest opportunity lies right now.

Join us at Scale Conference 2026 — July 17, ICC, UI, Ibadan.
Save your seat: {settings.frontend_url}/register.html

Reply to this email if you'd like to discuss your results.

The Scale Conference Team
"""

    return _send(to_email, subject, html_body, text_body)