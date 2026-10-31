import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any

@dataclass
class Job:
    title: str
    company: str
    location: str
    url: str
    source: str  # linkedin, remotive, arbeitnow, jobicy, remoteok
    description: str = ""
    posted_at: str = "Recent"  # e.g. "5 hours ago", "2026-10-31"
    posted_timestamp: Optional[float] = None
    tags: List[str] = field(default_factory=list)
    is_remote: bool = False
    salary: Optional[str] = None
    id: str = ""

    def __post_init__(self):
        if not self.id:
            # Generate deterministic unique ID from normalized URL or company+title
            norm_url = self.url.strip().lower()
            if norm_url.startswith("http"):
                clean = norm_url.split("?")[0].rstrip("/")
                self.id = hashlib.sha256(clean.encode("utf-8")).hexdigest()[:16]
            else:
                raw = f"{self.company.lower()}_{self.title.lower()}"
                self.id = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

@dataclass
class JobMatch:
    job: Job
    profile_id: str
    profile_name: str
    match_score: float  # 0 to 100
    matched_skills: List[str]
    title_score: float
    freshness_score: float
    freshness_badge: str  # "⚡ Just Posted (< 12h)", "🔥 Posted Today", "Recent (1-3d)"
    summary_reason: str

@dataclass
class DailyDigest:
    run_date: str
    total_candidates_found: int
    total_matched: int
    matches_by_profile: Dict[str, List[JobMatch]]
