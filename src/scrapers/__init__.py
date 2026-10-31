import concurrent.futures
from typing import List
from src.scrapers.base import logger
from src.scrapers.linkedin import LinkedInScraper
from src.scrapers.naukri import NaukriScraper
from src.scrapers.remotive import RemotiveScraper
from src.scrapers.arbeitnow import ArbeitnowScraper
from src.scrapers.jobicy import JobicyScraper
from src.scrapers.remoteok import RemoteOKScraper
from src.models import Job

ALL_SCRAPERS = [
    NaukriScraper,
    LinkedInScraper,
    RemotiveScraper,
    ArbeitnowScraper,
    JobicyScraper,
    RemoteOKScraper,
]

def aggregate_all_jobs() -> List[Job]:
    """Runs all scrapers concurrently and aggregates recent job postings."""
    aggregated: List[Job] = []
    seen_ids = set()

    logger.info(f"Starting job aggregation across {len(ALL_SCRAPERS)} active scrapers...")

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        future_to_scraper = {
            executor.submit(scraper_cls().scrape): scraper_cls.name
            for scraper_cls in ALL_SCRAPERS
        }

        for future in concurrent.futures.as_completed(future_to_scraper):
            name = future_to_scraper[future]
            try:
                jobs = future.result()
                added = 0
                for job in jobs:
                    if job.id not in seen_ids:
                        seen_ids.add(job.id)
                        aggregated.append(job)
                        added += 1
                logger.info(f"[{name}] Contributed {added} unique jobs.")
            except Exception as e:
                logger.error(f"[{name}] Scraper execution failed: {e}")

    logger.info(f"Aggregation complete. Total unique raw candidates: {len(aggregated)}")
    return aggregated
