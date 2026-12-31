"""Unified CLI for Kishan Nishad's automated recruiter cold-email outreach system.

Usage:
  python3 main.py status
  python3 main.py import data/sample_recruiters.csv
  python3 main.py discover
  python3 main.py verify [--skip-dns]
  python3 main.py send [--dry-run | --live] [--limit 25]
  python3 main.py run-daily [--dry-run | --live] [--limit 25]
  python3 main.py export [data/outreach_export.csv]
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from config import (
    BREVO_FREE_HARD_CAP,
    DAILY_SEND_LIMIT,
    DATA_DIR,
    DRY_RUN_DEFAULT,
    REPLY_TO_EMAIL,
    RESUME_PDF_PATH,
    SEND_DELAY_SECONDS,
)
from db import (
    count_sent_today,
    export_csv,
    fetch_ready_to_send,
    fetch_unverified,
    get_stats,
    import_leads_from_file,
    init_db,
    mark_sent,
    update_verification,
)
from discover import run_discovery
from mailer import send_via_brevo
from templates import build_email
from verifier import verify_lead


def cmd_status(_args: argparse.Namespace) -> None:
    stats = get_stats()
    print("=== Outreach Status ===")
    print(f"Total leads:   {stats.get('total', 0)}")
    print(f"Pending:       {stats.get('pending', 0)}")
    print(f"Ready to send: {stats.get('ready', 0)}")
    print(f"Rejected:      {stats.get('rejected', 0)}")
    print(f"Sent (total):  {stats.get('sent', 0)}")
    print(f"Failed:        {stats.get('failed', 0)}")
    print(f"Sent today:    {stats.get('sent_today', 0)} / {DAILY_SEND_LIMIT} (Brevo free cap: {BREVO_FREE_HARD_CAP})")
    print(f"Reply-To:      {REPLY_TO_EMAIL}")
    print(f"Resume PDF:    {RESUME_PDF_PATH.name} ({'OK' if RESUME_PDF_PATH.exists() else 'MISSING!'})")


def cmd_import(args: argparse.Namespace) -> None:
    file_path = Path(args.file)
    added, skipped = import_leads_from_file(file_path, source=f"sheet:{file_path.name}")
    print(f"Imported from {file_path}: added={added}, skipped(duplicates/invalid)={skipped}")


def cmd_discover(_args: argparse.Namespace) -> None:
    print("Searching public remote-job APIs & GitHub hiring repos...")
    results = run_discovery()
    for src, count in results.items():
        print(f"  {src}: +{count}")


def cmd_verify(args: argparse.Namespace) -> None:
    pending = fetch_unverified()
    if not pending:
        print("No pending leads to verify.")
        return
    passed = 0
    rejected = 0
    for row in pending:
        ok, reason = verify_lead(
            email=row["email"],
            role_title=row["role_title"],
            source=row["source"],
            check_dns=not args.skip_dns,
        )
        update_verification(row["id"], ok, reason)
        mark = "PASS" if ok else "DROP"
        print(f"  [{mark}] {row['email']} ({row['role_title'] or 'no title'}) -> {reason}")
        if ok:
            passed += 1
        else:
            rejected += 1
    print(f"Verification complete: passed={passed}, rejected={rejected}")


def cmd_send(args: argparse.Namespace) -> None:
    if args.live and args.dry_run:
        sys.exit("Pass either --live or --dry-run, not both.")
    dry_run = False if args.live else (True if args.dry_run else DRY_RUN_DEFAULT)

    requested_limit = min(args.limit or DAILY_SEND_LIMIT, BREVO_FREE_HARD_CAP)
    sent_today = count_sent_today()
    remaining = max(0, requested_limit - sent_today) if not dry_run else requested_limit

    if not dry_run and remaining == 0:
        print(f"Daily cap reached ({sent_today}/{requested_limit}). Try again tomorrow.")
        return

    leads = fetch_ready_to_send(remaining)
    if not leads:
        print("No verified leads ready to send. Run `import` / `discover` and `verify` first.")
        return

    mode = "dry-run" if dry_run else "live"
    print(f"Sending {len(leads)} email(s) in {mode.upper()} mode (Reply-To: {REPLY_TO_EMAIL})...")
    sent_ok = 0
    failed = 0
    for i, lead in enumerate(leads, start=1):
        subject, plain_text, html_body = build_email(lead)
        ok, summary, msg_id = send_via_brevo(
            to_email=lead["email"],
            to_name=lead["name"],
            subject=subject,
            plain_text=plain_text,
            html_body=html_body,
            dry_run=dry_run,
        )
        mark_sent(lead["id"], lead["email"], subject, mode, "sent" if ok else "failed", summary, msg_id)
        print(f"  [{i}/{len(leads)}] {'OK' if ok else 'FAIL'} {summary}")
        if ok:
            sent_ok += 1
        else:
            failed += 1
        if not dry_run and i < len(leads) and SEND_DELAY_SECONDS > 0:
            time.sleep(SEND_DELAY_SECONDS)

    print(f"Done ({mode}): ok={sent_ok}, failed={failed}")


def cmd_export(args: argparse.Namespace) -> None:
    out_path = Path(args.output or (DATA_DIR / "outreach_export.csv"))
    count = export_csv(out_path)
    print(f"Exported {count} lead(s) to {out_path}")


def cmd_test_templates(args: argparse.Namespace) -> None:
    """Send all email templates once to a test inbox (never touches the real lead queue)."""
    to_email = args.to.strip()
    dry_run = False if args.live else True
    samples = [
        ("Recruiter / HR", {
            "name": "Talent Team", "company": "Razorpay", "role_title": "Talent Acquisition",
            "job_title": "SDE / Full-Stack / AI Intern", "job_url": "https://razorpay.com/tech/", "category": "internship",
        }),
        ("Startup Founder / CTO", {
            "name": "Alex", "company": "Vercel", "role_title": "Founder & CTO",
            "job_title": "Remote Engineering Intern", "job_url": "https://vercel.com/careers", "category": "remote-job",
        }),
        ("Employee Referral", {
            "name": "Priya Sharma", "company": "Google", "role_title": "Software Engineer (Referral)",
            "job_title": "Software Engineering Intern", "job_url": "https://www.google.com/about/careers/applications/", "category": "referral",
        }),
        ("Professor / Research Lab", {
            "name": "Prof. Sunita Sarawagi", "company": "IIT Bombay", "role_title": "Professor, CSE (ML/NLP/DB)",
            "job_title": "Research Internship", "job_url": "https://www.cse.iitb.ac.in/~sunita/", "category": "research",
        }),
        ("Incubator / Startup Hub", {
            "name": "T-Hub Team", "company": "T-Hub Hyderabad", "role_title": "Incubator Team",
            "job_title": "Portfolio Startup Intern", "job_url": "https://www.t-hub.co/contact-us", "category": "incubator",
        }),
    ]
    mode = "LIVE" if not dry_run else "DRY-RUN"
    print(f"Sending all {len(samples)} templates to {to_email} ({mode})...")
    for i, (label, lead) in enumerate(samples, start=1):
        subject, plain_text, html_body = build_email(lead)
        tagged_subject = f"[TEST: {label}] {subject}"
        ok, summary, _ = send_via_brevo(
            to_email=to_email,
            to_name="Kishan (Test)",
            subject=tagged_subject,
            plain_text=plain_text,
            html_body=html_body,
            dry_run=dry_run,
        )
        print(f"  [{i}/{len(samples)}] {'OK' if ok else 'FAIL'} ({label}) -> {summary}")
        if not dry_run and i < len(samples):
            time.sleep(2)


def cmd_run_daily(args: argparse.Namespace) -> None:
    cmd_discover(args)
    cmd_verify(args)
    cmd_send(args)
    cmd_status(args)


def main() -> None:
    init_db()
    parser = argparse.ArgumentParser(description="Kishan Nishad automated recruiter cold-email system")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Show lead & daily send stats")
    p_status.set_defaults(func=cmd_status)

    p_import = sub.add_parser("import", help="Import recruiters from .csv or .xlsx")
    p_import.add_argument("file", help="Path to CSV or Excel (.xlsx) file")
    p_import.set_defaults(func=cmd_import)

    p_discover = sub.add_parser("discover", help="Discover remote job recruiter emails from public sources")
    p_discover.set_defaults(func=cmd_discover)

    p_verify = sub.add_parser("verify", help="Verify pending leads (HR signal + DNS MX check)")
    p_verify.add_argument("--skip-dns", action="store_true", help="Skip DNS MX lookup")
    p_verify.set_defaults(func=cmd_verify)

    p_send = sub.add_parser("send", help="Send cold emails via Brevo with PDF resume attached")
    p_send.add_argument("--dry-run", action="store_true", help="Preview without actually sending")
    p_send.add_argument("--live", action="store_true", help="Actually send emails via Brevo")
    p_send.add_argument("--limit", type=int, default=None, help="Max emails to send today")
    p_send.set_defaults(func=cmd_send)

    p_export = sub.add_parser("export", help="Export all leads to CSV")
    p_export.add_argument("output", nargs="?", default=None, help="Output CSV path")
    p_export.set_defaults(func=cmd_export)

    p_test = sub.add_parser("test-templates", help="Send all 5 templates to a test inbox")
    p_test.add_argument("--to", default="knishad0004@gmail.com", help="Test recipient email")
    p_test.add_argument("--live", action="store_true", help="Actually send via Brevo (otherwise dry-run)")
    p_test.set_defaults(func=cmd_test_templates)

    p_daily = sub.add_parser("run-daily", help="Run discover -> verify -> send -> status")
    p_daily.add_argument("--dry-run", action="store_true", help="Preview without actually sending")
    p_daily.add_argument("--live", action="store_true", help="Actually send emails via Brevo")
    p_daily.add_argument("--skip-dns", action="store_true", help="Skip DNS MX lookup")
    p_daily.add_argument("--limit", type=int, default=None, help="Max emails to send today")
    p_daily.set_defaults(func=cmd_run_daily)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
