"""Two-criteria lead verifier:
1) Genuine HR / Recruiter / Talent / Hiring contact (rejects noreply, spam, disposable, generic junk)
2) Real deliverable domain (syntax + DNS MX record check)
"""
from __future__ import annotations

import re
import shutil
import socket
import subprocess

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")

# Local-parts we NEVER cold-email
BLOCKED_PREFIXES = (
    "noreply", "no-reply", "donotreply", "do-not-reply", "mailer-daemon",
    "postmaster", "abuse", "spam", "bounce", "unsubscribe", "notifications",
    "notification", "newsletter", "alerts", "billing", "invoice", "invoices",
    "support", "helpdesk", "legal", "privacy", "security", "press", "media",
    "sales", "marketing", "admin", "webmaster", "info", "feedback",
)

# Disposable / fake / test domains
BLOCKED_DOMAINS = {
    "example.com", "example.org", "test.com", "mailinator.com", "guerrillamail.com",
    "10minutemail.com", "tempmail.com", "yopmail.com", "trashmail.com",
    "throwawaymail.com", "sharklasers.com", "fakeinbox.com",
}

# Positive signals that a contact is a genuine recruiter / HR / hiring decision-maker
RECRUITER_LOCAL_KEYWORDS = (
    "hr", "career", "careers", "talent", "recruit", "recruiting", "recruiter",
    "jobs", "job", "hiring", "hire", "people", "staffing", "university",
    "campus", "intern", "internship", "founder", "cto", "engineering",
)

RECRUITER_TITLE_KEYWORDS = (
    "hr", "human resource", "talent", "recruit", "hiring", "people",
    "staffing", "founder", "co-founder", "cto", "ceo", "engineering manager",
    "head of engineering", "vp engineering", "tech lead", "university",
    "campus", "acquisition", "referral", "professor", "faculty",
    "research", "lab", "incubator", "incubation", "fellowship", "coordinator",
    "director", "cell", "startup",
)


def has_valid_mx(domain: str) -> tuple[bool, str]:
    """Verify domain accepts email via DNS MX lookup (fallback to A record)."""
    if shutil.which("dig"):
        try:
            out = subprocess.check_output(
                ["dig", "+short", "MX", domain],
                stderr=subprocess.DEVNULL,
                timeout=6,
                text=True,
            ).strip()
            if out:
                return True, "mx-ok"
        except Exception:
            pass
    # Fallback: check if host resolves at all
    try:
        socket.getaddrinfo(domain, None)
        return True, "a-record-ok"
    except socket.gaierror:
        return False, "domain-does-not-resolve"


def verify_lead(email: str, role_title: str = "", source: str = "manual", check_dns: bool = True) -> tuple[bool, str]:
    """Return (is_verified, reason)."""
    clean = (email or "").strip().lower()
    if not EMAIL_RE.match(clean):
        return False, "invalid-email-syntax"

    local, domain = clean.split("@", 1)
    if local.startswith("replace_with_"):
        return False, "placeholder-email-not-filled"
    if domain in BLOCKED_DOMAINS:
        return False, f"blocked-domain:{domain}"

    for bad in BLOCKED_PREFIXES:
        if local == bad or local.startswith(bad + ".") or local.startswith(bad + "+") or local.startswith(bad + "-"):
            return False, f"blocked-non-hr-prefix:{bad}"

    # Criteria 1: Must show recruiter/HR/hiring signal (via email local-part or role_title)
    role_lower = (role_title or "").lower()
    has_local_signal = any(k in local for k in RECRUITER_LOCAL_KEYWORDS)
    has_title_signal = any(k in role_lower for k in RECRUITER_TITLE_KEYWORDS)

    # Named corporate contacts imported from user's own sheet with a recruiter/founder title pass
    if not (has_local_signal or has_title_signal):
        return False, "no-hr-or-recruiter-signal"

    # Criteria 2: Deliverable domain (MX / DNS)
    if check_dns:
        mx_ok, mx_reason = has_valid_mx(domain)
        if not mx_ok:
            return False, f"dns-fail:{mx_reason}"
        return True, f"verified:{'title' if has_title_signal else 'email'}+{mx_reason}"

    return True, f"verified:{'title' if has_title_signal else 'email'}+dns-skipped"
