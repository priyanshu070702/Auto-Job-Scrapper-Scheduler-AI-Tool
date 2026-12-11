#!/usr/bin/env python3
import time
import schedule_runner  # fallback or custom loop
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run import execute_job_radar
from src.scrapers.base import logger

# Desired run time in 24-hour format (e.g. "09:00" for 9:00 AM)
TARGET_TIME = os.getenv("RUN_TIME", "09:00")

def run_loop():
    logger.info(f"⏰ JobHunter AI daemon started. Scheduled to run daily at {TARGET_TIME}.")
    last_run_date = ""

    while True:
        now = datetime.now()
        current_time_str = now.strftime("%H:%M")
        today_str = now.strftime("%Y-%m-%d")

        if current_time_str == TARGET_TIME and last_run_date != today_str:
            logger.info(f"Triggering scheduled daily job run for {today_str}...")
            try:
                execute_job_radar(send_email=True, target_count=100)
                last_run_date = today_str
            except Exception as e:
                logger.error(f"Error during scheduled execution: {e}")

        # Sleep 30 seconds before next check
        time.sleep(30)

if __name__ == "__main__":
    run_loop()
