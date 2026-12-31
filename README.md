# Kishan Nishad — Automated Recruiter Cold-Email System & Resume Kit

Automated daily outreach pipeline for **remote internships & remote SWE / Full-Stack / AI roles** powered by **Brevo (300 free emails/day)**, SQLite deduplication, Excel/CSV import, two-criteria HR verification, and automatic PDF resume attachment.

## What's Inside
- `Kishan_Nishad_Resume_2027.pdf` — Final 1-page ATS-safe resume (attached to every outgoing email).
- `Kishan_Nishad_Resume_2027.html` & `.tex` — Editable HTML & Overleaf/LaTeX sources.
- `COLD_EMAIL_TEMPLATES.md` — Manual cold-email, LinkedIn DM & follow-up templates + resume audit.
- `main.py` — Unified CLI (`discover`, `import`, `verify`, `send`, `run-daily`, `status`, `export`).
- `db.py` — SQLite lead store with strict email deduplication & CSV/Excel (`.xlsx`) import/export.
- `verifier.py` — **2-criteria verification gate**:
  1. Genuine HR / Recruiter / Talent / Founder signal (blocks `noreply@`, `support@`, disposable domains, etc.).
  2. Live DNS MX / domain deliverability check.
- `discover.py` — Pulls remote dev/AI listings from **public, legal APIs & GitHub repos** (Remotive, RemoteOK, awesome-remote-job lists).
- `mailer.py` — **Brevo Transactional Email API** sender (`Reply-To: devkishannishad04@gmail.com`) with Base64 PDF attachment and daily send cap.
- `templates.py` — Personalized HTML + plain-text email builder with a 1-line opt-out footer.
- `.github/workflows/daily_outreach.yml` — Scheduled daily runner (defaults to safe `--dry-run`).

## Quick Setup (2 Minutes)
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Add your free **Brevo API key** (300 emails/day free at [brevo.com](https://www.brevo.com/)):
   - Verify `devkishannishad04@gmail.com` as a sender in Brevo.
   - Paste the key into `BREVO_API_KEY=...` inside `.env`.
3. *(Optional)* To import `.xlsx` Excel sheets directly:
   ```bash
   pip3 install -r requirements.txt
   ```

## Usage
```bash
# 1. Import recruiters from your Excel (.xlsx) or CSV sheet
python3 main.py import data/sample_recruiters.csv

# 2. Discover new remote jobs/recruiters from public APIs & GitHub repos
python3 main.py discover

# 3. Verify leads (2 criteria: genuine HR/Recruiter + DNS MX check)
python3 main.py verify

# 4. Preview emails safely (no emails sent, checks PDF attachment & Reply-To)
python3 main.py send --dry-run --limit 25

# 5. Go live via Brevo (after setting BREVO_API_KEY in .env)
python3 main.py send --live --limit 25

# 6. One-command daily pipeline + status + CSV export
python3 main.py run-daily --dry-run
python3 main.py status
python3 main.py export
```

## Notes on LinkedIn & Sender Safety
- This tool **does not scrape LinkedIn behind login walls**. Export your recruiter lists from LinkedIn/extensions into `.csv` or `.xlsx` and run `python3 main.py import <your_file.xlsx>`.
- Start `DAILY_SEND_LIMIT` at **20–30/day** before scaling up to protect deliverability and stay well below Brevo's **300/day** free cap.
- Every reply routes directly to **`devkishannishad04@gmail.com`**.
