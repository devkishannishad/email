"""SQLite lead database with strict deduplication and CSV/Excel import & export."""
from __future__ import annotations

import csv
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    name TEXT DEFAULT '',
    company TEXT DEFAULT '',
    role_title TEXT DEFAULT '',
    job_title TEXT DEFAULT '',
    job_url TEXT DEFAULT '',
    source TEXT DEFAULT 'manual',
    category TEXT DEFAULT 'general',
    verified INTEGER DEFAULT 0,
    verify_reason TEXT DEFAULT '',
    status TEXT DEFAULT 'pending',
    created_at TEXT NOT NULL,
    sent_at TEXT DEFAULT '',
    message_id TEXT DEFAULT '',
    notes TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS send_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id INTEGER,
    email TEXT NOT NULL,
    subject TEXT NOT NULL,
    mode TEXT NOT NULL,
    status TEXT NOT NULL,
    response TEXT DEFAULT '',
    sent_at TEXT NOT NULL,
    FOREIGN KEY(lead_id) REFERENCES leads(id)
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _today_prefix() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA)


def add_lead(
    email: str,
    name: str = "",
    company: str = "",
    role_title: str = "",
    job_title: str = "",
    job_url: str = "",
    source: str = "manual",
    category: str = "general",
    notes: str = "",
) -> bool:
    """Insert a new lead if email does not already exist. Returns True if inserted."""
    clean_email = email.strip().lower()
    if not clean_email or "@" not in clean_email:
        return False
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO leads
            (email, name, company, role_title, job_title, job_url, source, category, created_at, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                clean_email,
                name.strip(),
                company.strip(),
                role_title.strip(),
                job_title.strip(),
                job_url.strip(),
                source.strip(),
                category.strip().lower() or "general",
                _now(),
                notes.strip(),
            ),
        )
        return cur.rowcount == 1


def _normalize_row(row: dict[str, Any]) -> dict[str, str]:
    lowered = {str(k).strip().lower().replace(" ", "_"): str(v or "").strip() for k, v in row.items() if k is not None}
    return {
        "email": lowered.get("email") or lowered.get("recruiter_email") or lowered.get("hr_email") or "",
        "name": lowered.get("name") or lowered.get("recruiter_name") or lowered.get("contact_name") or "",
        "company": lowered.get("company") or lowered.get("company_name") or lowered.get("organization") or "",
        "role_title": lowered.get("role_title") or lowered.get("title") or lowered.get("designation") or "Recruiter",
        "job_title": lowered.get("job_title") or lowered.get("position") or lowered.get("job") or "",
        "job_url": lowered.get("job_url") or lowered.get("url") or lowered.get("link") or "",
        "category": lowered.get("category") or lowered.get("type") or "internship",
        "notes": lowered.get("notes") or "",
    }


def import_leads_from_file(file_path: Path, source: str = "sheet") -> tuple[int, int]:
    """Import leads from a .csv or .xlsx file. Returns (added_count, skipped_count)."""
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    rows: list[dict[str, Any]] = []
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        with file_path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
    elif suffix in (".xlsx", ".xlsm"):
        try:
            import openpyxl  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "Reading .xlsx files requires openpyxl. Run: pip3 install openpyxl (or export your sheet as .csv)."
            ) from exc
        wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
        ws = wb.active
        all_rows = list(ws.iter_rows(values_only=True))
        if not all_rows:
            return 0, 0
        headers = [str(h or "").strip() for h in all_rows[0]]
        for vals in all_rows[1:]:
            rows.append(dict(zip(headers, vals)))
    else:
        raise ValueError(f"Unsupported file type: {suffix} (use .csv or .xlsx)")

    added = 0
    skipped = 0
    for raw in rows:
        norm = _normalize_row(raw)
        if add_lead(source=source, **norm):
            added += 1
        else:
            skipped += 1
    return added, skipped


def fetch_unverified() -> list[sqlite3.Row]:
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM leads WHERE status = 'pending' ORDER BY id ASC"
        ).fetchall()


def update_verification(lead_id: int, verified: bool, reason: str) -> None:
    new_status = "ready" if verified else "rejected"
    with get_conn() as conn:
        conn.execute(
            "UPDATE leads SET verified = ?, verify_reason = ?, status = ? WHERE id = ?",
            (1 if verified else 0, reason, new_status, lead_id),
        )


def fetch_ready_to_send(limit: int) -> list[sqlite3.Row]:
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM leads WHERE status = 'ready' AND verified = 1 ORDER BY id ASC LIMIT ?",
            (limit,),
        ).fetchall()


def count_sent_today() -> int:
    prefix = _today_prefix()
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS cnt FROM send_log WHERE mode = 'live' AND status = 'sent' AND sent_at LIKE ?",
            (f"{prefix}%",),
        ).fetchone()
        return int(row["cnt"]) if row else 0


def mark_sent(lead_id: int, email: str, subject: str, mode: str, status: str, response: str = "", message_id: str = "") -> None:
    ts = _now()
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO send_log (lead_id, email, subject, mode, status, response, sent_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (lead_id, email, subject, mode, status, response[:500], ts),
        )
        if mode == "live" and status == "sent":
            conn.execute(
                "UPDATE leads SET status = 'sent', sent_at = ?, message_id = ? WHERE id = ?",
                (ts, message_id, lead_id),
            )
        elif mode == "live" and status == "failed":
            conn.execute(
                "UPDATE leads SET status = 'failed', notes = ? WHERE id = ?",
                (response[:300], lead_id),
            )


def get_stats() -> dict[str, int]:
    with get_conn() as conn:
        rows = conn.execute("SELECT status, COUNT(*) AS cnt FROM leads GROUP BY status").fetchall()
        stats = {r["status"]: int(r["cnt"]) for r in rows}
        stats["total"] = sum(stats.values())
        stats["sent_today"] = count_sent_today()
        return stats


def export_csv(out_path: Path) -> int:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM leads ORDER BY id ASC").fetchall()
    if not rows:
        return 0
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(rows[0].keys())
        for r in rows:
            writer.writerow(list(r))
    return len(rows)
