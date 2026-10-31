import re
from typing import List
from src.scrapers.base import BaseScraper, logger
from src.models import Job

class RemotiveScraper(BaseScraper):
    name = "Remotive"
    URL = "https://remotive.com/api/remote-jobs?category=software-dev&limit=60"

    def scrape(self) -> List[Job]:
        data = self.fetch_url(self.URL, is_json=True)
        if not data or "jobs" not in data:
            return []

        jobs: List[Job] = []
        for item in data.get("jobs", []):
            try:
                title = item.get("title", "").strip()
                company = item.get("company_name", "Tech Company").strip()
                url = item.get("url", "").strip()
                location = item.get("candidate_required_location", "Worldwide Remote").strip()
                pub_date = item.get("publication_date", "Recent")[:10]  # YYYY-MM-DD
                tags = item.get("tags", [])
                raw_desc = item.get("description", "")
                clean_desc = re.sub(r'<[^>]+>', ' ', raw_desc)
                clean_desc = ' '.join(clean_desc.split())[:1500]

                if not title or not url:
                    continue

                jobs.append(Job(
                    title=title,
                    company=company,
                    location=f"Remote ({location})",
                    url=url,
                    source="Remotive",
                    posted_at=pub_date,
                    is_remote=True,
                    tags=tags,
                    description=clean_desc,
                    salary=item.get("salary", "")
                ))
            except Exception:
                continue

        logger.info(f"[{self.name}] Scraped {len(jobs)} software development jobs")
        return jobs
