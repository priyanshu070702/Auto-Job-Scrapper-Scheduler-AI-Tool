# 🎯 JobHunter AI – Automated Daily Tech Job Radar & Auto-Apply Assistant

An intelligent, customizable job hunting and application assistant that scrapes fresh tech openings across multiple job boards, scores and filters them against your multi-domain resume profiles, prevents duplicates with SQLite, emails a daily HTML digest with an **attached interactive application dashboard**, and optionally automates applications.

---

## 🌟 Key Features

- **Multi-Profile Resume Matching**: Configure one or more target profiles (e.g., AI/LLM Engineer, Backend Engineer, Frontend Engineer) with weighted scoring across job titles, tech stack overlap, experience fit, and posting freshness.
- **Strict Experience & Seniority Filtering**: Calibrated to your years of experience (`CANDIDATE_EXP_YEARS`, `MAX_ALLOWED_MIN_EXP`) to automatically filter out mismatched senior/lead roles or overly junior postings.
- **Multi-Source Job Aggregator**:
  - **LinkedIn Guest Job Search**: Fetches fresh postings filtered by keywords, location, experience level, and recent timeframe (24–72 hours) without requiring paid APIs.
  - **Naukri.com**: Native API scraper with dynamic cryptographic token generation and age/experience filters.
  - **Remotive & RemoteOK**: Global remote engineering and tech openings.
  - **Arbeitnow & Jobicy**: Live software and engineering job APIs.
- **SQLite Deduplication Engine**: Tracks all previously sent jobs and application statuses in `data/job_history.db` so you never receive duplicate listings or apply to the same role twice.
- **Daily HTML Email Digest + Attached Interactive Dashboard**:
  - Sends a mobile-friendly email grouped by profile, showing match scores, matched skills, experience tags, and recommended resume files.
  - Automatically attaches a standalone **`JobHunter_Apply_Dashboard_<Date>.html`** file to each email so you can filter jobs by role/platform, search keywords, copy tailored cover letters in 1 click, and track applied/saved roles directly in your browser.
- **Multi-Channel Auto-Apply Engine (`apply.py`)**:
  - **Direct ATS Submissions**: Submits applications via Greenhouse and Lever APIs.
  - **Recruiter Email Outreach**: Sends tailored cover letters with your matched PDF resume via SMTP when a recruiter email is detected.
  - **Browser Automation (Optional)**: Uses Playwright with a persistent local browser session to assist with LinkedIn Easy Apply and Naukri Fast Apply.

---

## 📁 Repository Structure

```text
job-hunter-ai/
├── run.py                              # Main entrypoint: scrape, match, dedupe, build dashboard, email
├── apply.py                            # Auto-apply CLI: review dashboard, ATS/email/browser apply, status
├── config.py                           # Candidate info, job profiles, experience limits, locations
├── scheduler.py                        # Built-in Python daily scheduler loop
├── setup_launchd.sh                    # macOS LaunchAgent installer (runs daily at 9:00 AM)
├── setup_cron.sh                       # Unix/macOS crontab installer (runs daily at 9:00 AM)
├── requirements.txt                    # Optional Python packages
├── .env.example                        # Template for SMTP & schedule environment variables
├── .github/
│   └── workflows/
│       └── daily_job_hunter.yml        # GitHub Actions workflow for scheduled cloud runs
├── data/
│   ├── job_history.db                  # SQLite database (auto-created) for sent jobs & applications
│   ├── latest_job_digest.html          # Local preview of the latest generated email digest
│   ├── auto_apply_review.html          # Local copy of the interactive review & apply dashboard
│   └── resumes/                        # Place your PDF resumes here (e.g. ai_engineer.pdf)
└── src/
    ├── models.py                       # Dataclasses: Job, JobMatch, DailyDigest
    ├── matcher.py                      # Multi-profile scoring & experience/title filtering
    ├── deduplicator.py                 # SQLite history & application state store
    ├── notifier.py                     # HTML email generator, dashboard attachment & SMTP sender
    ├── scrapers/
    │   ├── base.py                     # Base HTTP client & logging
    │   ├── linkedin.py                 # LinkedIn guest search scraper
    │   ├── naukri.py                   # Naukri search scraper
    │   ├── remotive.py                 # Remotive API scraper
    │   ├── arbeitnow.py                # Arbeitnow API scraper
    │   ├── jobicy.py                   # Jobicy API scraper
    │   └── remoteok.py                 # RemoteOK API scraper
    └── applier/
        ├── manager.py                  # Routes matched jobs to ATS, email, browser, or dashboard
        ├── generator.py                # Tailored cover letter & screening answer generator
        ├── ats_applier.py              # Greenhouse & Lever submission handlers
        ├── email_applier.py            # Direct recruiter SMTP application sender
        ├── browser_applier.py          # Interactive HTML review dashboard generator
        ├── browser_session.py          # Persistent Playwright session manager
        ├── linkedin_auto_applier.py    # LinkedIn Easy Apply automation
        └── naukri_auto_applier.py      # Naukri Fast Apply automation
```

---

## 🛠️ Setup & Customization Guide

### 1. Clone & Set Up Python Environment
The core scraper, matcher, and email digest pipeline uses Python 3's standard library (no mandatory external packages). If you plan to use browser automation (`apply.py --login` / `--auto`), create a virtual environment and install Playwright:

```bash
git clone <your-repo-url>
cd job-hunter-ai

python3 -m venv venv
source venv/bin/activate

# Optional helper packages (for .env / scraping utilities)
pip install -r requirements.txt

# Optional: Required only for LinkedIn/Naukri Playwright browser automation
pip install playwright
playwright install chromium
```

### 2. Configure Your Candidate Profile (`config.py`)
Open `config.py` and replace the example values with your own details:
- **`CANDIDATE_INFO`**: Update `name`, `email`, `phone`, `location`, `experience_years`, `linkedin`, `github`, `education`, and work history.
- **`PROFILES`**: Edit or add `JobProfile` entries with your target job titles, `primary_skills`, and `secondary_skills`.
- **Experience Calibration**: Adjust `CANDIDATE_EXP_YEARS`, `TARGET_EXP_MIN`, `TARGET_EXP_MAX`, and `MAX_ALLOWED_MIN_EXP` to match your experience level.
- **`LOCATIONS`**: Customize your preferred cities, countries, or `"Remote"`.

### 3. Add Your Resumes (`data/resumes/`)
Place your PDF resumes inside `data/resumes/`, named to match each profile's `id` in `config.py`:
- `data/resumes/ai_engineer.pdf`
- `data/resumes/backend_engineer.pdf`
- `data/resumes/frontend_engineer.pdf`

### 4. Customize Cover Letters & Screening Answers (`src/applier/generator.py`)
Edit `generate_cover_letter()` and `get_screening_answers()` in `src/applier/generator.py` so that generated pitches, project highlights, notice period, and compensation expectations reflect your background.

### 5. Configure Email Delivery (`.env`)
1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
2. Generate an SMTP password (for Gmail, turn on 2-Step Verification and create an App Password at [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)).
3. Update `.env` with your credentials:
   ```ini
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=465
   SMTP_USER=your.email@gmail.com
   SMTP_PASSWORD=your_16_char_app_password
   RECIPIENT_EMAIL=your.email@gmail.com

   DAILY_JOB_TARGET=40
   RUN_TIME=09:00
   ```

---

## 🚀 Usage

### Daily Job Digest & Dashboard
- **Preview locally (no email sent):**
  ```bash
  python3 run.py --preview --count 40
  ```
  Inspect the generated files in your browser:
  - Email digest preview: `data/latest_job_digest.html`
  - Interactive application dashboard: `data/auto_apply_review.html`

- **Send email digest + attached dashboard:**
  ```bash
  python3 run.py --send --count 40
  ```

- **Include previously sent jobs (skip deduplication):**
  ```bash
  python3 run.py --preview --force --count 40
  ```

### Application Assistant (`apply.py`)
- **Generate and open the interactive review dashboard:**
  ```bash
  python3 apply.py --review --limit 20
  ```
- **One-time login setup for LinkedIn & Naukri (requires Playwright):**
  ```bash
  python3 apply.py --login
  ```
  Log into your accounts in the opened Chromium window, then press `Enter` in the terminal to save cookies to `data/browser_session/`.
- **Run auto-apply (ATS APIs, recruiter emails, and browser Easy Apply):**
  ```bash
  python3 apply.py --auto --limit 10
  ```
- **Check tracked application status:**
  ```bash
  python3 apply.py --status
  ```

---

## ⏰ Daily Automation Options

Choose whichever scheduling option works best for you:

### Option A: macOS LaunchAgent (Recommended on macOS)
Installs a native macOS LaunchAgent in `~/Library/LaunchAgents/` to run daily at 9:00 AM (you can customize the plist label and count inside `setup_launchd.sh`):
```bash
./setup_launchd.sh
```

### Option B: Cron (macOS / Linux)
Adds a daily 9:00 AM cron job logging output to `data/cron.log`:
```bash
./setup_cron.sh
```

### Option C: Background Python Scheduler
Runs a continuous Python process that triggers daily at `RUN_TIME` (default `09:00`):
```bash
python3 scheduler.py
```

### Option D: GitHub Actions (Cloud Automation)
1. Push your customized fork to a **private** GitHub repository (make sure `.env` and `data/browser_session/` remain ignored by `.gitignore`).
2. Add Repository Secrets in **Settings -> Secrets and variables -> Actions**:
   - `SMTP_USER`: Your sender email address
   - `SMTP_PASSWORD`: Your SMTP / App password
   - `RECIPIENT_EMAIL`: Destination email address
   - *(Optional)* `SMTP_HOST` and `SMTP_PORT`
3. Update `.github/workflows/daily_job_hunter.yml` schedule/defaults if needed; it runs daily via cron and supports manual triggers (`workflow_dispatch`).
