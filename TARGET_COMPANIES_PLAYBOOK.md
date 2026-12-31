# Target Companies — Recruiter & Referral Outreach Playbook (29 Companies)

Every company below is already loaded in [`data/target_companies_outreach.csv`](data/target_companies_outreach.csv) with **2 personas per company** (`University Recruiter / HR` + `Software Engineer Referral`), official careers links, and a custom hook matched to your real achievements.

## How to Fill Real Emails in 15 Minutes (No Spam, High Reply Rate)
Use these quick Google / LinkedIn search queries to find **2–3 real people per company** (paste their verified email over `REPLACE_WITH_EMAIL@...`):

### 1. Find Campus / University Recruiters
```text
site:linkedin.com/in ("University Recruiter" OR "Campus Recruiter" OR "Early Career Recruiter" OR "Talent Acquisition") ("Google" OR "Microsoft" OR "Adobe" OR "Razorpay" OR "Flipkart") India
```

### 2. Find Alumni / Community Referrals (Highest Reply Rate!)
```text
site:linkedin.com/in ("GL Bajaj" OR "GirlScript" OR "GSSoC" OR "Code Vipassana") ("Google" OR "Microsoft" OR "Amazon" OR "IBM" OR "Adobe" OR "Flipkart" OR "Goldman Sachs")
```

### 3. Your Strongest Hooks by Company Group
- **AI Labs (Anthropic, OpenAI, Mistral AI):** Lead with **Prompt-Shield** (`96.0% F1, 0% FP, 555 scans/sec CPU`, RAG/ChromaDB) and **FraudGenome** (on-premise **Mistral-7B**!).
- **Big Tech (Google, Microsoft, Amazon, Meta, Adobe, Atlassian, Salesforce, NVIDIA, Cisco, Qualcomm, IBM):**
  - Google → **Global Rank #1 Code Vipassana (S14 & S15)** + Google Student Ambassador
  - Microsoft → **Prompt-Shield (Microsoft Build AI Hackathon)**
  - Amazon → **Amazon ML Summer School Finalist**
  - Flipkart → **Flipkart GRiD Semi-Finalist**
  - Adobe → **WebHurry (53 on-device PDF/OCR/document tools, #38 PH)**
  - IBM → **IBM SkillsBuild × AICTE AI/ML Intern**
  - Cisco → **eRakshak Cybersecurity Hackathon Winner** + Prompt-Shield
  - Qualcomm / NVIDIA → On-device AI + **555 scans/sec CPU** + C/C++ + LunarTrace radar model
- **Indian Fintech / Startups (Razorpay, PhonePe, CRED, Paytm, Zerodha, Groww, Swiggy, Zomato, Freshworks, Zoho):** Lead with **FraudGenome** (111:1 imbalanced FinTech fraud ML), **WebHurry** (#38 PH solo), and **Devengers** (`8.1K active users, 47K views, 137K events in 15 days` solo).
- **Banks (Bank of India, Goldman Sachs, JPMorgan Chase, Morgan Stanley):** Lead with **FraudGenome** (built for **Bank of India × IIT Hyderabad PSB CyberShield**, RBI/DPDP-compliant Mistral-7B explanations) + **YGPA 8.4/10** + **CS50x 100%**.

## Run the Pipeline Safely
```bash
# After replacing REPLACE_WITH_EMAIL@... with real verified emails:
python3 main.py import data/target_companies_outreach.csv
python3 main.py verify
python3 main.py send --dry-run --limit 25   # inspect every email first!
python3 main.py send --live --limit 25      # sends via Brevo w/ PDF resume attached
```
*(Placeholder rows starting with `REPLACE_WITH_EMAIL@` are safe — never run `--live` on fake placeholders; replace only the rows where you've found a real email!)*
