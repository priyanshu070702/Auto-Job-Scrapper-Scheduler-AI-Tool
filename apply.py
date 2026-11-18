#!/usr/bin/env python3
import os
import sys
import argparse
import subprocess

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run import load_dotenv
load_dotenv()

from config import CANDIDATE_INFO, PROFILES, PREVIEW_HTML_PATH
from src.deduplicator import JobDeduplicator
from src.applier.manager import ApplicationManager, REVIEW_HTML_PATH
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

def run_auto_apply(limit: int = 10, auto_submit: bool = True, open_dashboard: bool = True):
    logger.info("=" * 65)
    logger.info(f"🤖 Starting Auto-Apply Engine for {CANDIDATE_INFO['name']}")
    logger.info(f"Limit: {limit} jobs | Auto-Submit ATS: {auto_submit}")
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

    logger.info(f"Selected top {len(target_matches)} openings to prepare applications for.")

    # 3. Process applications
    manager = ApplicationManager()
    summary = manager.process_matches(
        target_matches,
        auto_submit_ats=auto_submit,
        auto_send_email=auto_submit
    )

    print("\n" + "=" * 65)
    print("⚡ AUTO-APPLY EXECUTION SUMMARY:")
    print(f"Total Processed:           {summary['total']}")
    print(f"Direct ATS Submitted:      {summary['submitted_ats']}")
    print(f"Recruiter Emails Sent:     {summary['submitted_email']}")
    print(f"Web Packages Prepared:     {summary['prepared_web']}")
    print(f"Skipped (Already Applied): {summary['skipped_already_applied']}")
    print(f"Review Dashboard:          {REVIEW_HTML_PATH}")
    print("=" * 65 + "\n")

    if open_dashboard and os.path.exists(REVIEW_HTML_PATH):
        try:
            subprocess.run(["open", REVIEW_HTML_PATH], check=False)
        except Exception:
            pass

def main():
    parser = argparse.ArgumentParser(description="JobHunter AI - Auto-Apply Assistant")
    parser.add_argument("--status", action="store_true", help="Show application history and statistics")
    parser.add_argument("--auto", action="store_true", help="Auto-apply to top matched openings")
    parser.add_argument("--review", action="store_true", help="Prepare applications and open review dashboard")
    parser.add_argument("--limit", type=int, default=10, help="Number of jobs to process (default: 10)")
    parser.add_argument("--no-open", action="store_true", help="Do not open browser dashboard automatically")

    args = parser.parse_args()

    if args.status:
        show_status()
    elif args.review:
        run_auto_apply(limit=args.limit, auto_submit=False, open_dashboard=not args.no_open)
    else:
        # Default behavior: run auto apply
        run_auto_apply(limit=args.limit, auto_submit=args.auto, open_dashboard=not args.no_open)

if __name__ == "__main__":
    main()
