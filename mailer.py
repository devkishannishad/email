"""Email sender supporting:
  1. Gmail SMTP (smtp.gmail.com:465 with App Password) — RECOMMENDED for <=50/day:
     sends directly from Google's servers so emails land in Primary Inbox like a real human.
  2. Brevo Transactional Email API — optional backup (300/day free).

Every email automatically attaches Kishan_Nishad_Resume_2027.pdf and routes replies to REPLY_TO_EMAIL.
"""
from __future__ import annotations

import base64
import json
import smtplib
import ssl
import urllib.error
import urllib.request
from email.message import EmailMessage
from pathlib import Path

from config import (
    BREVO_API_KEY,
    BREVO_API_URL,
    EMAIL_PROVIDER,
    GMAIL_APP_PASSWORD,
    REPLY_TO_EMAIL,
    RESUME_PDF_PATH,
    SENDER_EMAIL,
    SENDER_NAME,
)


def _load_resume_attachment(resume_path: Path = RESUME_PDF_PATH) -> dict[str, str]:
    if not resume_path.exists():
        raise FileNotFoundError(f"Resume PDF not found: {resume_path}")
    encoded = base64.b64encode(resume_path.read_bytes()).decode("ascii")
    return {"name": resume_path.name, "content": encoded}


def send_via_gmail_smtp(
    to_email: str,
    to_name: str,
    subject: str,
    plain_text: str,
    html_body: str,
    resume_path: Path = RESUME_PDF_PATH,
) -> tuple[bool, str, str]:
    """Send a single email with PDF resume attached via Gmail SMTP SSL."""
    if not GMAIL_APP_PASSWORD or GMAIL_APP_PASSWORD == "your_16_char_app_password_here":
        return False, "GMAIL_APP_PASSWORD is not configured in .env", ""

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"{SENDER_NAME} <{SENDER_EMAIL}>"
    msg["To"] = f"{to_name} <{to_email}>" if to_name else to_email
    msg["Reply-To"] = f"{SENDER_NAME} <{REPLY_TO_EMAIL}>"
    msg.set_content(plain_text)
    msg.add_alternative(html_body, subtype="html")

    pdf_bytes = resume_path.read_bytes()
    msg.add_attachment(
        pdf_bytes,
        maintype="application",
        subtype="pdf",
        filename=resume_path.name,
    )

    clean_password = GMAIL_APP_PASSWORD.replace(" ", "")
    ctx = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx, timeout=20) as smtp:
            smtp.login(SENDER_EMAIL, clean_password)
            smtp.send_message(msg)
        msg_id = str(msg.get("Message-ID", "gmail-smtp"))
        return True, f"Gmail SMTP sent -> {to_email}", msg_id
    except smtplib.SMTPAuthenticationError:
        return False, "Gmail auth failed — check 2-Step Verification & 16-char App Password", ""
    except Exception as exc:
        return False, f"Gmail SMTP error: {exc}", ""


def send_via_brevo(
    to_email: str,
    to_name: str,
    subject: str,
    plain_text: str,
    html_body: str,
    dry_run: bool = True,
    resume_path: Path = RESUME_PDF_PATH,
) -> tuple[bool, str, str]:
    """Unified sender (dispatches to Gmail SMTP or Brevo API based on EMAIL_PROVIDER)."""
    if not resume_path.exists():
        return False, f"missing-resume:{resume_path}", ""

    provider = EMAIL_PROVIDER if EMAIL_PROVIDER in ("gmail", "brevo") else "gmail"

    if dry_run:
        size_kb = resume_path.stat().st_size / 1024
        return (
            True,
            f"DRY-RUN OK [{provider.upper()}] | to={to_email} | reply-to={REPLY_TO_EMAIL} | attach={resume_path.name} ({size_kb:.1f} KB) | subj={subject[:58]}",
            "dry-run",
        )

    if provider == "gmail":
        return send_via_gmail_smtp(to_email, to_name, subject, plain_text, html_body, resume_path)

    if not BREVO_API_KEY or BREVO_API_KEY == "your_brevo_api_key_here":
        return False, "BREVO_API_KEY is not configured in .env", ""

    payload = {
        "sender": {"name": SENDER_NAME, "email": SENDER_EMAIL},
        "replyTo": {"name": SENDER_NAME, "email": REPLY_TO_EMAIL},
        "to": [{"email": to_email, "name": to_name or to_email.split("@")[0]}],
        "subject": subject,
        "textContent": plain_text,
        "htmlContent": html_body,
        "attachment": [_load_resume_attachment(resume_path)],
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BREVO_API_URL,
        data=data,
        method="POST",
        headers={
            "api-key": BREVO_API_KEY,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )

    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
            body = json.loads(raw) if raw else {}
            msg_id = str(body.get("messageId", ""))
            return True, f"HTTP {resp.status} sent (messageId={msg_id})", msg_id
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="ignore")
        return False, f"HTTP {exc.code}: {err_body[:300]}", ""
    except Exception as exc:
        return False, f"error: {exc}", ""
