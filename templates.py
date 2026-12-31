"""Personalized cold-email templates for internships, remote SWE/AI roles, and startup founders."""
from __future__ import annotations

import html
from typing import Mapping, Any

from config import CANDIDATE


def build_email(lead: Mapping[str, Any]) -> tuple[str, str, str]:
    """Return (subject, plain_text_body, html_body)."""
    raw_name = (lead["name"] or "").strip()
    is_team_name = any(w in raw_name.lower() for w in ("team", "office", "desk", "cell", "center", "centre", "group", "lab", "admin", "program", "coordinators", "staff", "secretariat", "helpdesk", "enquiries"))
    greeting_name = raw_name if is_team_name else (raw_name.split()[0] if raw_name else "there")
    company = (lead["company"] or "").strip() or "your team"
    job_title = (lead["job_title"] or "").strip()
    role_title = (lead["role_title"] or "").lower()
    category = (lead["category"] or "internship").lower()

    is_founder = any(k in role_title for k in ("founder", "co-founder", "cto", "ceo"))
    is_referral = category == "referral" or "referral" in role_title
    is_research = category == "research" or any(k in role_title for k in ("professor", "faculty", "dr.", "pi", "lab"))
    is_incubator = category == "incubator" or any(k in role_title for k in ("incubator", "incubation", "venture", "accelerator", "fellowship"))

    if is_research:
        prof_name = raw_name if raw_name and not is_team_name else "Professor"
        salutation = f"Respected {prof_name},"
        role_desc = job_title or "Undergraduate Research Internship (AI / Security / Systems)"
        subject = f"Undergraduate Research Inquiry: {role_desc} — Kishan Nishad (YGPA 8.4, CS50x 100%)"
        intro = (
            f"I'm Kishan Nishad, a B.Tech CSE undergraduate at GL Bajaj Group of Institutions (2025–2029, YGPA: 8.4/10). "
            f"I'm writing to respectfully inquire about any undergraduate research internship, project assistantship, or summer fellowship "
            f"opportunities in your lab at {company} — focused on AI/ML, LLM Security, RAG, or Applied Systems."
        )
    elif is_incubator:
        salutation = f"Hi {greeting_name},"
        subject = f"Research / Startup Engineering Intern & Builder — Kishan Nishad (WebHurry #38 PH, Devengers 8.1K Users)"
        intro = (
            f"I'm Kishan Nishad, a B.Tech CSE undergrad (YGPA 8.4/10) and solo builder behind WebHurry (#38 Product Hunt) and DEVENGERS (8.1K active users in 15 days). "
            f"I'd love to connect with {company} or any portfolio startups looking for a fast-shipping Full-Stack / AI engineering intern or technical contributor."
        )
    elif is_referral:
        salutation = f"Hi {greeting_name},"
        role_desc = job_title or "Software Engineering / AI Internship"
        job_url = (lead["job_url"] or "").strip() if "job_url" in lead.keys() else ""
        job_ref = f" ({job_url})" if job_url else ""
        subject = f"Referral Request: {role_desc} at {company} — Kishan Nishad"
        intro = (
            f"I hope you're doing well! I'm Kishan Nishad, a CS undergraduate (B.Tech CSE '29, YGPA 8.4/10) "
            f"and IBM SkillsBuild × AICTE AI Intern. I'm applying for the {role_desc} role at {company}{job_ref} "
            f"and wanted to politely ask if you'd be open to referring me."
        )
    elif is_founder:
        salutation = f"Hi {greeting_name},"
        subject = f"Remote Builder for {company} — WebHurry (#38 PH) & Prompt-Shield (96% F1)"
        intro = (
            f"I've been following {company} and love how your team ships. "
            f"I'm Kishan Nishad, a CS undergrad (B.Tech '29, YGPA 8.4/10) and IBM SkillsBuild × AICTE AI Intern "
            f"reaching out for a remote engineering internship or junior role."
        )
    elif job_title:
        salutation = f"Hi {greeting_name},"
        subject = f"Application: {job_title} — Kishan Nishad (Prompt-Shield 96% F1 | Global #1 Code Vipassana)"
        intro = (
            f"I'm Kishan Nishad, a CS undergraduate (B.Tech CSE '29, YGPA 8.4/10) applying for the "
            f"{job_title} opportunity at {company}."
        )
    elif "intern" in category:
        salutation = f"Hi {greeting_name},"
        subject = f"Remote SWE / AI Intern — Kishan Nishad | Built WebHurry (#38 PH) & Prompt-Shield (96% F1)"
        intro = (
            f"I'm Kishan Nishad, a CS undergraduate (B.Tech CSE '29, YGPA 8.4/10) reaching out regarding "
            f"remote Software Engineering / Full-Stack / AI internship opportunities at {company}."
        )
    else:
        salutation = f"Hi {greeting_name},"
        subject = f"Remote SWE / Full-Stack / AI Engineer — Kishan Nishad (Harvard CS50x 100%, 12× Hackathon Winner)"
        intro = (
            f"I'm Kishan Nishad, a CS undergraduate (B.Tech CSE '29, YGPA 8.4/10) exploring "
            f"remote Software Engineering, Full-Stack, or AI/RAG roles at {company}."
        )

    closing_line = (
        f"I would be grateful for any opportunity to contribute to your research group — even remotely on an ongoing project or dataset benchmark. "
        f"Thank you for your time and consideration."
        if is_research
        else (
            f"Happy to share demos or collaborate with any startups in your cohort. Thanks for your time!"
            if is_incubator
            else (
                f"I've attached my resume and can send a tailored blurb if that makes the referral easy. "
                f"No worries at all if you don't have bandwidth — appreciate your time!"
                if is_referral
                else f"Would love 10 minutes to see if my skills can help {company} ship faster."
            )
        )
    )
    esc_closing_line = html.escape(closing_line)

    plain_text = f"""{salutation}

{intro}

A quick snapshot of what I've shipped end-to-end (0→1):
• WebHurry (webhurry.com): Built solo — 53 on-device PDF, AI, Office & Exam tools running 100% in-browser; ranked #38 on Product Hunt Launch Day.
• Prompt-Shield (github.com/code-with-kishan/Prompt_shield): 3-layer LLM prompt-injection firewall (RAG / ChromaDB / embeddings) achieving 96.0% F1, 0% false positives, and 555 scans/sec (CPU).
• DEVENGERS (devengers.org): Built solo — 8.1K active users, 47K views & 137K events in its first 15 days; scaled community to 11.2K+ LinkedIn followers (1.4M+ yearly impressions) and 40K+ hackathon participants.
• Credentials: Harvard CS50x (100%), Global Rank #1 Google Code Vipassana (S14 & S15), Amazon ML Summer School Finalist, Flipkart GRiD Semi-Finalist, 12× hackathon winner/finalist, 1,692 GitHub contributions (281-day streak).

My resume is attached as a PDF. Portfolio: {CANDIDATE['portfolio']}
{closing_line}

Best regards,
{CANDIDATE['name']}
{CANDIDATE['email']} | {CANDIDATE['phone']}
GitHub: {CANDIDATE['github']} | LinkedIn: {CANDIDATE['linkedin']}

---
If this isn't relevant to you, simply reply "no thanks" and I won't follow up.
"""

    esc_salutation = html.escape(salutation)
    esc_intro = html.escape(intro)
    esc_company = html.escape(company)

    html_body = f"""<!DOCTYPE html>
<html>
<body style="font-family: Arial, Helvetica, sans-serif; font-size: 14px; line-height: 1.5; color: #1a1a1a;">
  <p>{esc_salutation}</p>
  <p>{esc_intro}</p>
  <p>A quick snapshot of what I've shipped end-to-end (0&rarr;1):</p>
  <ul style="padding-left: 18px; margin-top: 6px; margin-bottom: 12px;">
    <li><strong>WebHurry (<a href="https://webhurry.com">webhurry.com</a>):</strong> Built solo &mdash; 53 on-device PDF, AI, Office &amp; Exam tools running 100% in-browser; ranked <strong>#38 on Product Hunt Launch Day</strong>.</li>
    <li><strong>Prompt-Shield (<a href="https://github.com/code-with-kishan/Prompt_shield">GitHub</a>):</strong> 3-layer LLM prompt-injection firewall (RAG / ChromaDB / embeddings) achieving <strong>96.0% F1, 0% false positives, and 555 scans/sec (CPU)</strong>.</li>
    <li><strong>DEVENGERS (<a href="https://devengers.org">devengers.org</a>):</strong> Built solo &mdash; <strong>8.1K active users, 47K views &amp; 137K events in 15 days</strong>; scaled community to 11.2K+ LinkedIn followers (1.4M+ yearly impressions) &amp; 40K+ hackathon participants.</li>
    <li><strong>Credentials:</strong> Harvard CS50x (100%), <strong>Global Rank #1</strong> Google Code Vipassana (S14 &amp; S15), <strong>Amazon ML Summer School Finalist</strong>, <strong>Flipkart GRiD Semi-Finalist</strong>, 12&times; hackathon winner/finalist, 1,692 GitHub contributions (281-day streak).</li>
  </ul>
  <p>My resume is attached as a PDF. Portfolio: <a href="{CANDIDATE['portfolio']}">{CANDIDATE['portfolio']}</a><br>
  {esc_closing_line}</p>
  <p>Best regards,<br>
  <strong>{CANDIDATE['name']}</strong><br>
  <a href="mailto:{CANDIDATE['email']}">{CANDIDATE['email']}</a> | {CANDIDATE['phone']}<br>
  <a href="{CANDIDATE['github']}">GitHub</a> | <a href="{CANDIDATE['linkedin']}">LinkedIn</a></p>
  <p style="font-size: 11px; color: #777777; margin-top: 20px; border-top: 1px solid #eeeeee; padding-top: 8px;">
    If this isn't relevant to you, simply reply &ldquo;no thanks&rdquo; and I won't follow up.
  </p>
</body>
</html>
"""
    return subject, plain_text, html_body
