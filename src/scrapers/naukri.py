import base64
import functools
import json
import secrets
import time
import urllib.request
import urllib.parse
from typing import List, Optional
from src.scrapers.base import BaseScraper, FALLBACK_SSL_CONTEXT, logger
from src.models import Job

# Naukri's public key for generating the dynamic nkparam cryptographic request token
NKPARAM_PUBLIC_KEY = (
    "MFwwDQYJKoZIhvcNAQEBBQADSwAwSAJBALrlQ+djR0RjJwBF1xuisHmdFv334MImK6LgzJhmLhN7"
    "B5yuEyaKoasgXQk3+OQglsOaBxEJ0j5PcTL3nbOvt80CAwEAAQ=="
)

def _read_der(data: bytes, i: int):
    length = data[i + 1]
    i += 2
    if length & 0x80:
        size = length & 0x7F
        length = int.from_bytes(data[i : i + size], "big")
        i += size
    return data[i : i + length], i + length

@functools.lru_cache(maxsize=1)
def _get_rsa_keys():
    key, _ = _read_der(base64.b64decode(NKPARAM_PUBLIC_KEY), 0)
    _, i = _read_der(key, 0)
    bit_string, _ = _read_der(key, i)
    rsa_key, _ = _read_der(bit_string[1:], 0)
    modulus, i = _read_der(rsa_key, 0)
    exponent, _ = _read_der(rsa_key, i)
    return int.from_bytes(modulus, "big"), int.from_bytes(exponent, "big")

def generate_nkparam(page: str = "srp") -> str:
    """Generates the cryptographic RSA token required by Naukri's job search API."""
    modulus, exponent = _get_rsa_keys()
    size = (modulus.bit_length() + 7) // 8
    message = f"v0|{int(time.time() * 1000)}|121_{page}".encode()
    padding = bytes(secrets.randbelow(255) + 1 for _ in range(size - 3 - len(message)))
    block = b"\x00\x02" + padding + b"\x00" + message
    cipher = pow(int.from_bytes(block, "big"), exponent, modulus)
    return base64.b64encode(cipher.to_bytes(size, "big")).decode()


class NaukriScraper(BaseScraper):
    name = "Naukri"
    SEARCH_URL = "https://www.naukri.com/jobapi/v3/search"

    # Targeted Indian queries focusing on Pune, Bangalore & Remote
    QUERIES = [
        # AI & LLM Profile
        {"keyword": "AI Engineer", "location": "Pune"},
        {"keyword": "Generative AI", "location": "Pune"},
        {"keyword": "LLM Python", "location": "India"},
        # Backend Java Profile
        {"keyword": "Spring Boot Developer", "location": "Pune"},
        {"keyword": "Java Backend Microservices", "location": "Pune"},
        {"keyword": "Java Spring Boot", "location": "India"},
        # Frontend React Profile
        {"keyword": "React Developer", "location": "Pune"},
        {"keyword": "Frontend Engineer React", "location": "Pune"},
        {"keyword": "Next.js TypeScript", "location": "India"},
    ]

    def scrape(self, max_per_query: int = 15) -> List[Job]:
        all_jobs: List[Job] = []
        seen_urls = set()

        for q in self.QUERIES:
            keyword = q["keyword"]
            location = q["location"]

            try:
                token = generate_nkparam("srp")
                headers = {
                    "appid": "109",
                    "systemid": "Naukri",
                    "nkparam": token,
                    "accept": "application/json",
                    "User-Agent": (
                        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/124.0.0.0 Safari/537.36"
                    ),
                    "Referer": "https://www.naukri.com/",
                }

                # Filter for fresh openings: jobAge=3 (past 3 days), sort='f' (freshness), experience=2 (~2.5 YOE target)
                params = {
                    "noOfResults": max_per_query,
                    "urlType": "search_by_keyword",
                    "searchType": "adv",
                    "keyword": keyword,
                    "location": location,
                    "pageNo": 1,
                    "jobAge": 3,
                    "sort": "f",
                    "experience": 2,
                }

                url = f"{self.SEARCH_URL}?{urllib.parse.urlencode(params)}"
                
                # Fetch safely
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, context=FALLBACK_SSL_CONTEXT, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8", errors="replace"))

                jobs_data = data.get("jobDetails", [])
                count = 0
                for item in jobs_data:
                    title = item.get("title", "").strip()
                    company = item.get("companyName", "Tech Company").strip()
                    jd_url = item.get("jdURL", "")
                    full_url = f"https://www.naukri.com{jd_url}" if jd_url.startswith("/") else jd_url
                    exp_text = item.get("experienceText", "")
                    skills_str = item.get("tagsAndSkills", "")
                    skills = [s.strip() for s in skills_str.split(",") if s.strip()]
                    raw_desc = item.get("jobDescription", "")

                    # Extract location label
                    loc = location
                    placeholders = item.get("placeholders", [])
                    for p in placeholders:
                        if p.get("type") == "location":
                            loc = p.get("label", location)

                    if not title or not full_url or full_url in seen_urls:
                        continue

                    seen_urls.add(full_url)
                    is_remote = "remote" in loc.lower() or "hybrid" in loc.lower()

                    job = Job(
                        title=title,
                        company=company,
                        location=loc,
                        url=full_url,
                        source="Naukri",
                        posted_at="Recent (< 3d)",
                        is_remote=is_remote,
                        tags=skills,
                        description=f"{title} at {company} in {loc} ({exp_text}). Skills: {skills_str}. {raw_desc}"
                    )
                    all_jobs.append(job)
                    count += 1

                logger.info(f"[{self.name}] '{keyword}' in '{location}': found {count} fresh jobs")
                time.sleep(1.0)
            except Exception as e:
                logger.warning(f"[{self.name}] Failed fetching '{keyword}' in '{location}': {e}")
                continue

        logger.info(f"[{self.name}] Total contributed: {len(all_jobs)} jobs")
        return all_jobs
