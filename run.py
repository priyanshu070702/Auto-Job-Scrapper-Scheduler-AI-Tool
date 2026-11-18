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

import argparse
from datetime import datetime
from collections import defaultdict

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load .env file if present
def load_dotenv():
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))

load_dotenv()

from config import CANDIDATE_INFO, PROFILES, DAILY_TARGET_MIN, DAILY_TARGET_MAX, PREVIEW_HTML_PATH
from src.scrapers import aggregate_all_jobs
from src.matcher import ResumeMatcher
from src.deduplicator import JobDeduplicator
from src.notifier import EmailNotifier, logger

def execute_job_radar(send_email: bool = False, target_count: int = 45, force_all: bool = False):
    run_date = datetime.now().strftime("%B %d, %Y")
    logger.info("=" * 65)
    logger.info(f"🚀 Starting Daily Job Radar for {CANDIDATE_INFO['name']}")
    logger.info(f"Profiles: {[p.name for p in PROFILES]}")
    logger.info(f"Target count: {target_count} jobs (target range: {DAILY_TARGET_MIN}-{DAILY_TARGET_MAX})")
    logger.info("=" * 65)

    # 1. Fetch raw jobs
    raw_jobs = aggregate_all_jobs()
    if not raw_jobs:
        logger.warning("No jobs found across scrapers. Check network or scraper endpoints.")
        return

    # 2. Match and score against the 3 resumes
    matcher = ResumeMatcher(PROFILES)
    matches = []
    for job in raw_jobs:
        match = matcher.evaluate_job(job)
        if match:
            matches.append(match)

    logger.info(f"Matched {len(matches)} relevant opportunities from {len(raw_jobs)} candidates.")

    # 3. Deduplicate against past runs
    deduplicator = JobDeduplicator()
    if not force_all:
        fresh_matches = deduplicator.filter_new_matches(matches)
    else:
        logger.info("[Force Mode] Skipping deduplication filter.")
        fresh_matches = matches

    if not fresh_matches:
        logger.info("All matched jobs have already been sent in previous digests. You are completely up to date!")
        return

    # 4. Group by profile and balance selection (aiming for balanced 30-50 jobs)
    grouped = defaultdict(list)
    for m in fresh_matches:
        grouped[m.profile_id].append(m)

    # Sort each profile group by score descending
    for pid in grouped:
        grouped[pid].sort(key=lambda x: (x.match_score, x.freshness_score), reverse=True)

    # Balanced allocation: e.g. up to 15 per category
    per_profile_quota = max(10, target_count // len(PROFILES))
    final_selected = []
    final_grouped = {}

    for p in PROFILES:
        prof_jobs = grouped[p.id][:per_profile_quota]
        final_grouped[p.id] = prof_jobs
        final_selected.extend(prof_jobs)

    # If we still have room to reach target_count, fill from top remaining scored jobs
    if len(final_selected) < target_count:
        remaining_pool = []
        for p in PROFILES:
            remaining_pool.extend(grouped[p.id][per_profile_quota:])
        remaining_pool.sort(key=lambda x: x.match_score, reverse=True)
        extras = remaining_pool[:(target_count - len(final_selected))]
        for extra in extras:
            final_grouped[extra.profile_id].append(extra)
            final_selected.append(extra)

    total_final = len(final_selected)
    logger.info(f"Selected {total_final} top fresh openings across all 3 resumes:")
    for p in PROFILES:
        logger.info(f"  • {p.name}: {len(final_grouped.get(p.id, []))} jobs")

    # 5. Prepare application packages and generate interactive application dashboard
    from src.applier.manager import ApplicationManager
    from src.applier.browser_applier import BrowserApplier, REVIEW_HTML_PATH

    manager = ApplicationManager()
    packages = [manager.prepare_package_for_match(m) for m in final_selected]

    browser_applier = BrowserApplier()
    dashboard_html = browser_applier.generate_review_dashboard(packages, run_date=run_date)
    logger.info(f"⚡ Interactive Application Dashboard generated and saved to: {REVIEW_HTML_PATH}")

    # 6. Generate HTML Email Digest
    notifier = EmailNotifier()
    html_content = notifier.generate_html_digest(final_grouped, run_date, has_dashboard=True)
    logger.info(f"HTML digest generated and saved to: {PREVIEW_HTML_PATH}")

    # 7. Dispatch or Preview
    if send_email:
        success = notifier.dispatch(html_content, run_date, total_final, dashboard_html=dashboard_html)
        if success:
            deduplicator.record_sent_jobs(final_selected, run_date)
            logger.info("✨ Successfully recorded sent jobs in history database.")
    else:
        logger.info("ℹ️ Running in preview mode. To email these jobs, provide --send or set SMTP credentials in .env.")
        logger.info(f"📎 Dashboard ready for review at: {REVIEW_HTML_PATH}")
        # In preview/test mode, also optionally record if not testing
        print("\n" + "=" * 65)
        print("SAMPLE OF CURATED JOBS READY FOR EMAIL & DASHBOARD:")
        for idx, m in enumerate(final_selected[:8], 1):
            print(f"{idx}. [{m.profile_name[:12]}] {m.job.title} @ {m.job.company} ({m.job.location})")
            print(f"   Score: {int(m.match_score)}% | {m.freshness_badge} | URL: {m.job.url}")
        print("=" * 65 + "\n")

    return final_selected

def main():
    parser = argparse.ArgumentParser(description="JobHunter AI - Daily Automated Tech Job Radar")
    parser.add_argument("--send", action="store_true", help="Send email digest via SMTP")
    parser.add_argument("--preview", action="store_true", help="Generate HTML digest and preview locally")
    parser.add_argument("--count", type=int, default=40, help="Target number of jobs (default: 40, range 30-50)")
    parser.add_argument("--force", action="store_true", help="Ignore deduplication (include already sent jobs)")

    args = parser.parse_args()
    execute_job_radar(send_email=args.send, target_count=args.count, force_all=args.force)

if __name__ == "__main__":
    main()
