import sqlite3
import os
from typing import List, Set
from config import DB_PATH, DATA_DIR
from src.models import JobMatch
from src.scrapers.base import logger

class JobDeduplicator:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sent_jobs (
                    job_id TEXT PRIMARY KEY,
                    url TEXT NOT NULL,
                    title TEXT,
                    company TEXT,
                    profile_id TEXT,
                    match_score REAL,
                    sent_date TEXT NOT NULL
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_sent_url ON sent_jobs(url)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_sent_date ON sent_jobs(sent_date)")

    def filter_new_matches(self, matches: List[JobMatch]) -> List[JobMatch]:
        """Filters out jobs that were already sent to the user in previous runs."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT job_id, url FROM sent_jobs")
            rows = cursor.fetchall()
            seen_ids: Set[str] = {r[0] for r in rows}
            seen_urls: Set[str] = {r[1] for r in rows}

        new_matches = []
        for m in matches:
            if m.job.id not in seen_ids and m.job.url not in seen_urls:
                new_matches.append(m)

        filtered_count = len(matches) - len(new_matches)
        if filtered_count > 0:
            logger.info(f"[Deduplicator] Filtered out {filtered_count} previously sent jobs. {len(new_matches)} are brand new.")
        return new_matches

    def record_sent_jobs(self, matches: List[JobMatch], run_date: str):
        """Records successfully sent jobs in SQLite to prevent sending them again."""
        if not matches:
            return

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            for m in matches:
                cursor.execute("""
                    INSERT OR REPLACE INTO sent_jobs (job_id, url, title, company, profile_id, match_score, sent_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    m.job.id,
                    m.job.url,
                    m.job.title,
                    m.job.company,
                    m.profile_id,
                    m.match_score,
                    run_date
                ))
            conn.commit()

        logger.info(f"[Deduplicator] Logged {len(matches)} jobs to history database.")
