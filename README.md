# 🎯 JobHunter AI – Daily Automated Tech Job Radar

An intelligent, autonomous job hunting system tailored specifically for **Priyanshu Dhapodkar** based on in-depth analysis of three professional resumes:
1. **AI & GenAI / LLM Engineer** (Agentic AI, RAG, LangChain, Azure OpenAI, FastAPI, Python)
2. **Backend Engineer** (Java, Spring Boot, Spring Batch, REST Microservices, PostgreSQL, Redis)
3. **Frontend Engineer** (React.js, Next.js, TypeScript, Redux, react-i18next, Core Web Vitals)

The system automatically scans live job boards (LinkedIn, Remotive, Arbeitnow, Jobicy, RemoteOK), scores and deduplicates postings, and delivers **30–50 fresh openings daily** right to your inbox (`priyanshud070702work@gmail.com`).

---

## 🌟 Key Features

- **Multi-Resume Profile Matching**: Evaluates every job against each of your three domain specializations with weighted scoring across titles, tech stack overlap, and experience level (2.5+ YOE / SDE 2).
- **Multi-Source Real-Time Aggregator**:
  - **Naukri.com**: Scrapes fresh, live Indian tech jobs (targeting Pune, Bangalore, Hyderabad, Remote) via direct API integration with dynamic cryptographic RSA `nkparam` authentication.
  - **LinkedIn Guest Job Search**: Scrapes live postings in India (Pune, Bangalore, Hyderabad, Remote) filtered for the last 24–72 hours (`f_TPR=r86400` / `r259200`) without requiring LinkedIn login or paid APIs.
  - **Remotive & RemoteOK**: Curated global remote developer openings.
  - **Arbeitnow & Jobicy**: Live engineering and tech postings.
- **Auto-Apply Engine & Assistant**:
  - Automatically matches each job description to your exact corresponding resume (`ai_engineer.pdf`, `backend_engineer.pdf`, or `frontend_engineer.pdf`).
  - Generates custom, tailored cover letters connecting your Fiserv/Brainvire achievements directly to the employer's requirements.
  - Submits direct applications to Greenhouse & Lever ATS APIs, recruiter emails via SMTP, and creates an interactive 1-click apply dashboard for web forms.
  - Permanently tracks applications in SQLite (`APPLIED`, `PENDING_REVIEW`, `FAILED`) to avoid duplicate submissions.
- **SQLite Deduplication Engine**: Permanently remembers every job URL ever sent to you in `data/job_history.db`. You will **never** receive the same job twice!
- **Targeted Daily Volume (30–50 Jobs)**: Balanced distribution (~10–15 AI roles, ~10–15 Backend roles, ~10–15 Frontend roles).
- **Responsive HTML Email Digest**: Beautiful mobile-friendly email digest grouped by category with match score badges, top matching skills, location tags, and 1-click apply links.
- **Zero Mandatory Dependencies**: Runs entirely on standard Python 3. No brittle third-party dependencies required.

---

## 📁 Repository Structure

```
job-hunter-ai/
├── run.py                              # Main entrypoint: scrape, match, dedupe, email
├── config.py                           # Candidate info, profile keywords, match thresholds
├── scheduler.py                        # Built-in daily scheduler daemon
├── setup_cron.sh                       # One-click macOS cron setup
├── requirements.txt                    # Optional helper libraries
├── .env.example                        # Template for Gmail SMTP configuration
├── .github/
│   └── workflows/
│       └── daily_job_hunter.yml        # GitHub Actions workflow for free cloud automation
├── data/
│   ├── job_history.db                  # SQLite database tracking sent jobs
│   ├── latest_job_digest.html          # Local preview of the latest generated email
│   └── resumes/
│       ├── ai_engineer.json            # Parsed profile: AI / GenAI Engineer
│       ├── backend_engineer.json       # Parsed profile: Backend Engineer
│       └── frontend_engineer.json      # Parsed profile: Frontend Engineer
└── src/
    ├── models.py                       # Dataclasses: Job, JobMatch, JobProfile
    ├── matcher.py                      # Multi-profile scoring & experience filtering
    ├── deduplicator.py                 # SQLite deduplication store
    ├── notifier.py                     # Responsive HTML email generator & SMTP sender
    └── scrapers/
        ├── base.py                     # Base HTTP scraper with error handling
        ├── linkedin.py                 # LinkedIn guest scraper (India/Pune/Remote 24-72h)
        ├── remotive.py                 # Remotive developer jobs
        ├── arbeitnow.py                # Arbeitnow tech API
        ├── jobicy.py                   # Jobicy engineering API
        └── remoteok.py                 # RemoteOK API
```

---

## 🚀 Quick Start

### 1. Test Run (Preview Mode)
Generate an instant batch of 40 fresh jobs and inspect the HTML preview without sending an email:

```bash
cd /Users/priyanshu/.gemini/antigravity/scratch/job-hunter-ai
python3 run.py --preview --count 40
```

You can view the resulting email digest by opening `data/latest_job_digest.html` in your browser:
```bash
open data/latest_job_digest.html
```

---

### 2. Configure Email Sending (Gmail SMTP)

To have the script email the daily digest to `priyanshud070702work@gmail.com`:

1. Create a `.env` file from the template:
   ```bash
   cp .env.example .env
   ```
2. Generate a free **Google App Password**:
   - Go to your Google Account: [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
   - Ensure 2-Step Verification is ON.
   - Enter an app name (e.g. `Job Hunter AI`) and click **Create**.
   - Copy the 16-character password.
3. Edit `.env`:
   ```ini
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=465
   SMTP_USER=priyanshud070702work@gmail.com
   SMTP_PASSWORD=xxxx xxxx xxxx xxxx
   RECIPIENT_EMAIL=priyanshud070702work@gmail.com
   ```
4. Test sending an email:
   ```bash
   python3 run.py --send --count 40
   ```

---

## ⏰ Daily Automation Options

Choose the automation method that best fits your workflow:

### Option A: GitHub Actions (Recommended — Free & Always On in the Cloud)
If you push this repository to your GitHub account:
1. Add these Repository Secrets in **GitHub Settings -> Secrets and variables -> Actions**:
   - `SMTP_USER`: `priyanshud070702work@gmail.com`
   - `SMTP_PASSWORD`: Your 16-character Google App Password
   - `RECIPIENT_EMAIL`: `priyanshud070702work@gmail.com`
2. The workflow in `.github/workflows/daily_job_hunter.yml` will automatically run every day at **8:30 AM IST** (03:00 UTC), dispatch your daily digest, and commit the updated SQLite history!

### Option B: Local macOS Cron (Runs on your Mac)
Run the setup script:
```bash
./setup_cron.sh
```
This adds a crontab entry to run `python3 run.py --send --count 45` every morning at 8:30 AM.

### Option C: Python Daemon
Run the background scheduler:
```bash
python3 scheduler.py &
```
