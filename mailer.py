"""Brevo (formerly Sendinblue) Transactional Email sender with PDF resume attachment.
Free tier: 300 emails/day. Replies automatically route to REPLY_TO_EMAIL (devkishannishad04@gmail.com).
"""
from __future__ import annotations

import base64
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

from config import (
    BREVO_API_KEY,
    BREVO_API_URL,
    REPLY_TO_EMAIL,
    RESUME_PDF_PATH,
    SENDER_EMAIL,
    SENDER_NAME,
)


def _load_resume_attachment(resume_path: Path = RESUME_PDF_PATH) -> dict[str, str]:
    if not resume_path.exists():
        raise FileNotFoundError(f"Resume PDF not found: {resume_path}")
    encoded = base64.b64encode(resume_path.read_bytes()).decode("ascii")
    return {
        "name": resume_path.name,
        "content": encoded,
    }


def send_via_brevo(
    to_email: str,
    to_name: str,
    subject: str,
    plain_text: str,
    html_body: str,
    dry_run: bool = True,
    resume_path: Path = RESUME_PDF_PATH,
) -> tuple[bool, str, str]:
    """Send a single email with attached PDF resume via Brevo API.
    Returns (success, response_summary, message_id).
    """
    if not resume_path.exists():
        return False, f"missing-resume:{resume_path}", ""

    if dry_run:
        size_kb = resume_path.stat().st_size / 1024
        return (
            True,
            f"DRY-RUN OK | to={to_email} | reply-to={REPLY_TO_EMAIL} | attach={resume_path.name} ({size_kb:.1f} KB) | subj={subject[:60]}",
            "dry-run",
        )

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
