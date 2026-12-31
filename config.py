"""Central configuration for Kishan Nishad's automated cold-email outreach system."""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


def _load_dotenv(env_path: Path) -> None:
    """Tiny zero-dependency .env loader."""
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


_load_dotenv(BASE_DIR / ".env")

DB_PATH = DATA_DIR / "outreach.db"
RESUME_PDF_PATH = BASE_DIR / "Kishan_Nishad_Resume_2027.pdf"

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "").strip()

# Email provider: "gmail" (recommended for <=50/day — best inbox rate) or "brevo" (up to 300/day free)
EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "gmail").strip().lower()
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "").strip()

SENDER_EMAIL = os.getenv("SENDER_EMAIL", "devkishannishad04@gmail.com").strip()
SENDER_NAME = os.getenv("SENDER_NAME", "Kishan Nishad").strip()
REPLY_TO_EMAIL = os.getenv("REPLY_TO_EMAIL", "devkishannishad04@gmail.com").strip()

DAILY_SEND_LIMIT = int(os.getenv("DAILY_SEND_LIMIT", "25"))
BREVO_FREE_HARD_CAP = 300
SEND_DELAY_SECONDS = float(os.getenv("SEND_DELAY_SECONDS", "4"))
DRY_RUN_DEFAULT = os.getenv("DRY_RUN", "true").lower() in ("1", "true", "yes")

# Candidate profile used for dynamic personalization
CANDIDATE = {
    "name": "Kishan Nishad",
    "email": "devkishannishad04@gmail.com",
    "phone": "+91-88105-91392",
    "portfolio": "https://kishannishad.vercel.app",
    "github": "https://github.com/code-with-kishan",
    "linkedin": "https://www.linkedin.com/in/kishannishad",
    "college": "GL Bajaj Group of Institutions (B.Tech CSE '29, YGPA: 8.4/10)",
    "target_keywords": [
        "intern", "internship", "software", "swe", "sde", "full-stack",
        "fullstack", "backend", "frontend", "ai", "ml", "machine learning",
        "rag", "llm", "python", "typescript", "javascript", "react", "next.js",
        "node", "junior", "graduate", "fresher", "new grad", "engineer",
    ],
}
