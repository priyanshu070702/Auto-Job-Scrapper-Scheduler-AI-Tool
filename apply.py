#!/usr/bin/env python3
import os
import sys

# Auto-reexec inside project virtualenv (venv) if invoked with another python interpreter
base_dir = os.path.dirname(os.path.abspath(__file__))
venv_dir = os.path.join(base_dir, "venv")
venv_python = os.path.join(venv_dir, "bin", "python3")

if os.path.exists(venv_python):
    current_prefix = os.path.realpath(sys.prefix)
    target_prefix = os.path.realpath(venv_dir)
    if current_prefix != target_prefix:
        os.execv(venv_python, [venv_python] + sys.argv)

import site
import argparse
import subprocess

# Ensure all macOS user and homebrew site packages are in sys.path
candidate_paths = [
    site.getusersitepackages(),
    os.path.expanduser("~/Library/Python/3.12/lib/python/site-packages"),
    os.path.expanduser("~/Library/Python/3.9/lib/python/site-packages"),
    "/opt/homebrew/lib/python3.12/site-packages",
    "/usr/local/lib/python3.12/site-packages",
]
for p in candidate_paths:
    if p and os.path.exists(p) and p not in sys.path:
        sys.path.insert(0, p)

base_dir = os.path.dirname(os.path.abspath(__file__))
venv_site = os.path.join(base_dir, "venv", "lib", f"python{sys.version_info.major}.{sys.version_info.minor}", "site-packages")
if os.path.exists(venv_site) and venv_site not in sys.path:
    sys.path.insert(0, venv_site)

# Add project root to sys.path
sys.path.insert(0, base_dir)

from run import load_dotenv
load_dotenv()

from config import CANDIDATE_INFO, PROFILES, PREVIEW_HTML_PATH
from src.deduplicator import JobDeduplicator
from src.applier.manager import ApplicationManager, REVIEW_HTML_PATH
from src.applier.browser_session import setup_login_session
from src.matcher import ResumeMatcher
from src.scrapers import aggregate_all_jobs
from src.scrapers.base import logger

def show_status():
    dedup = JobDeduplicator()
    stats = dedup.get_application_stats()
    history = dedup.get_application_history(limit=15)

    print("\n" + "=" * 65)
    print("📊 JOBHUNTER AI - APPLICATION STATUS")
    print("=" * 65)
    print(f"Candidate: {CANDIDATE_INFO['name']} ({CANDIDATE_INFO['email']})")
    print(f"Total Applications Tracked: {stats['total']}")
    print(f"  • Submitted (Applied):     {stats['applied']}")
    print(f"  • Ready for Review:        {stats['pending']}")
    print(f"  • Failed / Retry:          {stats['failed']}")
    print("-" * 65)
    print("Recent Applications:")
    if not history:
        print("  No applications recorded yet.")
    for idx, item in enumerate(history, 1):
        status_icon = "✅" if item['status'] == 'APPLIED' else ("⏳" if item['status'] == 'PENDING_REVIEW' else "❌")
        print(f" {idx}. {status_icon} [{item['channel'].upper()}] {item['title'][:32]} @ {item['company'][:20]}")
        print(f"    Resume: {item['resume_file']} | Status: {item['status']} | Date: {item['applied_at']}")
        print(f"    URL: {item['job_url']}")
    print("=" * 65 + "\n")

def run_auto_apply(
    limit: int = 10,
    auto_submit: bool = True,
    auto_browser: bool = False,
    headless: bool = False,
    open_dashboard: bool = True
):
    logger.info("=" * 65)
    logger.info(f"🤖 Starting Auto-Apply Engine for {CANDIDATE_INFO['name']}")
    logger.info(f"Limit: {limit} jobs | Direct ATS: {auto_submit} | Browser (LinkedIn/Naukri): {auto_browser}")
    logger.info("=" * 65)

    # 1. Fetch recent jobs
    raw_jobs = aggregate_all_jobs()
    if not raw_jobs:
        logger.warning("No jobs found across scrapers.")
        return

    # 2. Match and score against the 3 resumes
    matcher = ResumeMatcher(PROFILES)
    matches = []
    for job in raw_jobs:
        match = matcher.evaluate_job(job)
        if match:
            matches.append(match)

    # Sort matches by score descending
    matches.sort(key=lambda x: (x.match_score, x.freshness_score), reverse=True)
    target_matches = matches[:limit]

    logger.info(f"Selected top {len(target_matches)} openings to process.")

    # 3. Process applications
    manager = ApplicationManager()
    summary = manager.process_matches(
        target_matches,
        auto_submit_ats=auto_submit,
        auto_send_email=auto_submit,
        auto_browser=auto_browser,
        headless=headless
    )

    print("\n" + "=" * 65)
    print("⚡ AUTO-APPLY EXECUTION SUMMARY:")
    print(f"Total Processed:             {summary['total']}")
    print(f"Direct ATS Submitted:        {summary['submitted_ats']}")
    print(f"Recruiter Emails Sent:       {summary['submitted_email']}")
    print(f"LinkedIn Easy Apply Done:    {summary['submitted_linkedin']}")
    print(f"Naukri Fast Apply Done:      {summary['submitted_naukri']}")
    print(f"Web Packages Prepared:       {summary['prepared_web']}")
    print(f"Skipped (Already Applied):   {summary['skipped_already_applied']}")
    print(f"Review Dashboard:            {REVIEW_HTML_PATH}")
    print("=" * 65 + "\n")

    if open_dashboard and os.path.exists(REVIEW_HTML_PATH):
        try:
            subprocess.run(["open", REVIEW_HTML_PATH], check=False)
        except Exception:
            pass

def main():
    parser = argparse.ArgumentParser(description="JobHunter AI - Auto-Apply Assistant")
    parser.add_argument("--login", action="store_true", help="Open browser to log in to LinkedIn & Naukri once")
    parser.add_argument("--status", action="store_true", help="Show application history and statistics")
    parser.add_argument("--auto", action="store_true", help="Auto-apply to ATS, emails, and browser Easy Apply")
    parser.add_argument("--browser", action="store_true", help="Enable automated browser application for LinkedIn & Naukri")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode (default: visible)")
    parser.add_argument("--review", action="store_true", help="Prepare applications and open review dashboard")
    parser.add_argument("--limit", type=int, default=10, help="Number of jobs to process (default: 10)")
    parser.add_argument("--no-open", action="store_true", help="Do not open browser dashboard automatically")

    args = parser.parse_args()

    if args.login:
        setup_login_session()
    elif args.status:
        show_status()
    elif args.review:
        run_auto_apply(limit=args.limit, auto_submit=False, auto_browser=False, open_dashboard=not args.no_open)
    else:
        # If --auto or --browser specified, enable automated browser applying
        browser_mode = args.browser or args.auto
        run_auto_apply(
            limit=args.limit,
            auto_submit=args.auto,
            auto_browser=browser_mode,
            headless=args.headless,
            open_dashboard=not args.no_open
        )

if __name__ == "__main__":
    main()
