import re
from typing import List
from src.scrapers.base import BaseScraper, logger
from src.models import Job

class RemoteOKScraper(BaseScraper):
    name = "RemoteOK"
    URL = "https://remoteok.com/api"

    def scrape(self) -> List[Job]:
        data = self.fetch_url(self.URL, is_json=True)
        if not data or not isinstance(data, list):
            return []

        jobs: List[Job] = []
        # RemoteOK first item is metadata, jobs start from index 1
        for item in data[1:]:
            try:
                title = item.get("position", "").strip()
                company = item.get("company", "Tech Company").strip()
                url = item.get("apply_url") or item.get("url") or ""
                location = item.get("location", "Worldwide Remote").strip() or "Worldwide Remote"
                date_str = item.get("date", "Recent")[:10]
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
                    source="RemoteOK",
                    posted_at=date_str,
                    is_remote=True,
                    tags=tags,
                    description=clean_desc,
                    salary=f"${item.get('salary_min', '')} - ${item.get('salary_max', '')}".strip("$- ") or None
                ))
            except Exception:
                continue

        logger.info(f"[{self.name}] Scraped {len(jobs)} tech jobs")
        return jobs
