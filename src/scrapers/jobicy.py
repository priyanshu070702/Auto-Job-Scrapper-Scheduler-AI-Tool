import re
from typing import List
from src.scrapers.base import BaseScraper, logger
from src.models import Job

class JobicyScraper(BaseScraper):
    name = "Jobicy"
    URL = "https://jobicy.com/api/v2/remote-jobs?count=50&industry=engineering"

    def scrape(self) -> List[Job]:
        data = self.fetch_url(self.URL, is_json=True)
        if not data or "jobs" not in data:
            return []

        jobs: List[Job] = []
        for item in data.get("jobs", []):
            try:
                title = item.get("jobTitle", "").strip()
                company = item.get("companyName", "Tech Company").strip()
                url = item.get("url", "").strip()
                geo = item.get("jobGeo", "Worldwide Remote").strip()
                pub_date = item.get("pubDate", "Recent")[:10]
                raw_desc = item.get("jobDescription", "") or item.get("jobExcerpt", "")
                clean_desc = re.sub(r'<[^>]+>', ' ', raw_desc)
                clean_desc = ' '.join(clean_desc.split())[:1500]

                if not title or not url:
                    continue

                jobs.append(Job(
                    title=title,
                    company=company,
                    location=f"Remote ({geo})",
                    url=url,
                    source="Jobicy",
                    posted_at=pub_date,
                    is_remote=True,
                    description=clean_desc,
                    salary=f"{item.get('salaryCurrency', '')} {item.get('salaryMin', '')}-{item.get('salaryMax', '')}".strip()
                ))
            except Exception:
                continue

        logger.info(f"[{self.name}] Scraped {len(jobs)} engineering jobs")
        return jobs
