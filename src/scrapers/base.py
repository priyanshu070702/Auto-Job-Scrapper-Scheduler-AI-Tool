import urllib.request
import urllib.error
import json
import logging
from typing import List, Dict, Any, Optional
from src.models import Job

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("JobHunter")

class BaseScraper:
    name: str = "base"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/json,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

    def fetch_url(self, url: str, is_json: bool = False) -> Optional[Any]:
        """Fetch URL safely using standard library urllib."""
        try:
            req = urllib.request.Request(url, headers=self.headers)
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                content = resp.read().decode("utf-8", errors="replace")
                if is_json:
                    return json.loads(content)
                return content
        except urllib.error.HTTPError as e:
            logger.warning(f"[{self.name}] HTTP error {e.code} for URL: {url}")
            return None
        except Exception as e:
            logger.warning(f"[{self.name}] Request failed for {url}: {e}")
            return None

    def scrape(self) -> List[Job]:
        """Subclasses should implement this method."""
        raise NotImplementedError
