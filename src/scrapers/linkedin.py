import re
import urllib.parse
import time
from typing import List
from src.scrapers.base import BaseScraper, logger
from src.models import Job

class LinkedInScraper(BaseScraper):
    name = "LinkedIn"

    # Targeted search queries across the 3 resume specializations
    SEARCH_QUERIES = [
        # AI & LLM Engineering
        {"keywords": "AI Engineer", "location": "India"},
        {"keywords": "Generative AI LLM", "location": "India"},
        {"keywords": "AI Engineer", "location": "Pune, Maharashtra, India"},
        # Backend & Java/Spring Boot
        {"keywords": "Spring Boot Developer", "location": "India"},
        {"keywords": "Java Backend Engineer", "location": "Pune, Maharashtra, India"},
        {"keywords": "Backend Engineer Java Python", "location": "India"},
        # Frontend & React/Next.js
        {"keywords": "React Developer", "location": "India"},
        {"keywords": "Frontend Engineer Next.js", "location": "India"},
        {"keywords": "React Developer", "location": "Pune, Maharashtra, India"},
    ]

    def scrape(self, max_per_query: int = 15) -> List[Job]:
        all_jobs: List[Job] = []
        seen_urls = set()

        # f_TPR=r86400 -> Past 24 hours (super fresh)
        # f_TPR=r259200 -> Past 3 days
        time_filter = "r259200"

        for query_info in self.SEARCH_QUERIES:
            keywords = query_info["keywords"]
            location = query_info["location"]
            encoded_kw = urllib.parse.quote_plus(keywords)
            encoded_loc = urllib.parse.quote_plus(location)

            # LinkedIn guest API endpoint for infinite scroll / pagination
            # f_E=2,3 -> Entry level (0-2y) & Associate (2-4y) matching ~2.5 YOE
            url = (
                f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?"
                f"keywords={encoded_kw}&location={encoded_loc}&f_TPR={time_filter}&f_E=2%2C3&start=0"
            )

            html = self.fetch_url(url)
            if not html:
                continue

            query_jobs = self._parse_html(html)
            count = 0
            for j in query_jobs:
                if j.url not in seen_urls:
                    seen_urls.add(j.url)
                    all_jobs.append(j)
                    count += 1
                    if count >= max_per_query:
                        break

            logger.info(f"[{self.name}] '{keywords}' in '{location}': found {count} recent jobs")
            time.sleep(1.0)  # Gentle delay between queries

        return all_jobs

    def _parse_html(self, html: str) -> List[Job]:
        jobs = []
        # Split on list items
        card_chunks = re.split(r'<(?:li|div)[^>]*class="[^"]*base-card[^"]*"', html)
        for chunk in card_chunks[1:]:
            try:
                # Title
                title_match = re.search(
                    r'<h3[^>]*class="[^"]*base-search-card__title[^"]*"[^>]*>([\s\S]*?)</h3>',
                    chunk
                )
                # Company
                comp_match = re.search(
                    r'<h4[^>]*class="[^"]*base-search-card__subtitle[^"]*"[^>]*>([\s\S]*?)</h4>',
                    chunk
                )
                # Location
                loc_match = re.search(
                    r'<span[^>]*class="[^"]*job-search-card__location[^"]*"[^>]*>([\s\S]*?)</span>',
                    chunk
                )
                # URL link
                link_match = re.search(
                    r'<a[^>]*class="[^"]*base-card__full-link[^"]*"[^>]*href="([^"]+)"',
                    chunk
                )
                # Posted time
                time_match = re.search(
                    r'<time[^>]*datetime="([^"]+)"[^>]*>([\s\S]*?)</time>',
                    chunk
                )

                if title_match and link_match:
                    raw_title = re.sub(r'<[^>]+>', '', title_match.group(1)).strip()
                    raw_comp = re.sub(r'<[^>]+>', '', comp_match.group(1)).strip() if comp_match else "Company"
                    raw_loc = re.sub(r'<[^>]+>', '', loc_match.group(1)).strip() if loc_match else "India"
                    raw_link = link_match.group(1).split("?")[0]
                    raw_posted = time_match.group(2).strip() if time_match else "Recent"

                    is_remote = "remote" in raw_loc.lower() or "remote" in raw_title.lower()

                    job = Job(
                        title=raw_title,
                        company=raw_comp,
                        location=raw_loc,
                        url=raw_link,
                        source="LinkedIn",
                        posted_at=raw_posted,
                        is_remote=is_remote,
                        description=f"{raw_title} at {raw_comp} ({raw_loc}). Posted {raw_posted} on LinkedIn."
                    )
                    jobs.append(job)
            except Exception as e:
                continue

        return jobs
