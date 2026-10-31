import re
from typing import List
from src.scrapers.base import BaseScraper, logger
from src.models import Job

class ArbeitnowScraper(BaseScraper):
    name = "Arbeitnow"
    URL = "https://www.arbeitnow.com/api/job-board-api"

    def scrape(self) -> List[Job]:
        data = self.fetch_url(self.URL, is_json=True)
        if not data or "data" not in data:
            return []

        jobs: List[Job] = []
        for item in data.get("data", []):
            try:
                title = item.get("title", "").strip()
                company = item.get("company_name", "Tech Company").strip()
                url = item.get("url", "").strip()
                location = item.get("location", "Remote").strip()
                is_remote = bool(item.get("remote", False))
                tags = item.get("tags", [])
                raw_desc = item.get("description", "")
                clean_desc = re.sub(r'<[^>]+>', ' ', raw_desc)
                clean_desc = ' '.join(clean_desc.split())[:1500]

                if not title or not url:
                    continue

                jobs.append(Job(
                    title=title,
                    company=company,
                    location="Remote" if is_remote else location,
                    url=url,
                    source="Arbeitnow",
                    posted_at="Recent",
                    is_remote=is_remote,
                    tags=tags,
                    description=clean_desc
                ))
            except Exception:
                continue

        logger.info(f"[{self.name}] Scraped {len(jobs)} tech jobs")
        return jobs
