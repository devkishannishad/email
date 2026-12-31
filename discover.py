"""Public, legal remote-job & recruiter email discovery.
Sources:
  - Remotive public JSON API (remote software/AI jobs)
  - RemoteOK public JSON API (remote software/AI jobs)
  - Curated public GitHub markdown repos that publish remote hiring / recruiter emails
NOTE: Does NOT scrape LinkedIn or bypass any login/anti-bot gate.
      Export LinkedIn recruiter contacts legally to .csv/.xlsx and run `python3 main.py import <file>`.
"""
from __future__ import annotations

import json
import re
import ssl
import urllib.request
from typing import Iterable

from config import CANDIDATE
from db import add_lead

EMAIL_FIND_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

# Public GitHub raw markdown sources known to list hiring / remote-friendly companies
GITHUB_RAW_SOURCES = [
    ("github:remote-jobs", "https://raw.githubusercontent.com/remoteintech/remote-jobs/main/README.md"),
    ("github:awesome-remote-job", "https://raw.githubusercontent.com/lukasz-madon/awesome-remote-job/master/README.md"),
]

# Keep discovery focused on roles matching Kishan's profile
MATCH_KEYWORDS = [k.lower() for k in CANDIDATE["target_keywords"]]


def _fetch_text(url: str, timeout: int = 12) -> str:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "KishanOutreachBot/1.0 (+https://github.com/devkishannishad/email)",
            "Accept": "application/json, text/plain, */*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def _matches_profile(text: str) -> bool:
    lower = text.lower()
    return any(kw in lower for kw in MATCH_KEYWORDS)


def _extract_emails(text: str) -> list[str]:
    found = EMAIL_FIND_RE.findall(text or "")
    seen: set[str] = set()
    unique: list[str] = []
    for e in found:
        le = e.lower()
        if le.endswith((".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif")):
            continue
        if le not in seen:
            seen.add(le)
            unique.append(le)
    return unique


def discover_remotive() -> int:
    added = 0
    try:
        raw = _fetch_text("https://remotive.com/api/remote-jobs?category=software-dev&limit=100")
        data = json.loads(raw)
        for job in data.get("jobs", []):
            title = str(job.get("title", ""))
            desc = str(job.get("description", ""))
            company = str(job.get("company_name", ""))
            url = str(job.get("url", ""))
            if not _matches_profile(f"{title} {desc}"):
                continue
            category = "internship" if "intern" in title.lower() else "remote-job"
            for email in _extract_emails(desc):
                if add_lead(
                    email=email,
                    company=company,
                    role_title="Recruiter / Hiring Team",
                    job_title=title[:120],
                    job_url=url,
                    source="remotive",
                    category=category,
                ):
                    added += 1
    except Exception as exc:
        print(f"[discover] Remotive warning: {exc}")
    return added


def discover_remoteok() -> int:
    added = 0
    try:
        raw = _fetch_text("https://remoteok.com/api")
        data = json.loads(raw)
        for item in data[1:120] if isinstance(data, list) else []:
            if not isinstance(item, dict):
                continue
            title = str(item.get("position", ""))
            desc = str(item.get("description", ""))
            company = str(item.get("company", ""))
            url = str(item.get("url", ""))
            if not _matches_profile(f"{title} {desc}"):
                continue
            category = "internship" if "intern" in title.lower() else "remote-job"
            for email in _extract_emails(desc):
                if add_lead(
                    email=email,
                    company=company,
                    role_title="Recruiter / Hiring Team",
                    job_title=title[:120],
                    job_url=url,
                    source="remoteok",
                    category=category,
                ):
                    added += 1
    except Exception as exc:
        print(f"[discover] RemoteOK warning: {exc}")
    return added


def discover_github_sources(sources: Iterable[tuple[str, str]] = GITHUB_RAW_SOURCES) -> int:
    added = 0
    for src_name, url in sources:
        try:
            text = _fetch_text(url)
            for email in _extract_emails(text):
                if add_lead(
                    email=email,
                    role_title="Recruiter / Hiring Team",
                    job_title="Remote Software / AI Role",
                    job_url=url,
                    source=src_name,
                    category="remote-job",
                ):
                    added += 1
        except Exception as exc:
            print(f"[discover] {src_name} warning: {exc}")
    return added


def run_discovery() -> dict[str, int]:
    results = {
        "remotive": discover_remotive(),
        "remoteok": discover_remoteok(),
        "github": discover_github_sources(),
    }
    results["total_added"] = sum(results.values())
    return results
