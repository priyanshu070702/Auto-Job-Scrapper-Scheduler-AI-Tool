import re
from typing import List, Dict, Optional, Tuple
from config import (
    JobProfile, PROFILES, MIN_MATCH_SCORE,
    CANDIDATE_EXP_YEARS, MAX_ALLOWED_MIN_EXP, TARGET_EXP_MAX
)
from src.models import Job, JobMatch

class ResumeMatcher:
    def __init__(self, profiles: List[JobProfile] = PROFILES):
        self.profiles = profiles

    def evaluate_job(self, job: Job) -> Optional[JobMatch]:
        """Matches a job against all 3 resume profiles and returns the best match if strictly fitted to 2.5 YOE."""
        full_text = f"{job.title} {job.description} {' '.join(job.tags)}".lower()

        # Strict disqualification: senior/lead roles or experience requirements exceeding ~2.5 YOE
        if self._is_disqualified(job.title, full_text):
            return None

        best_match: Optional[JobMatch] = None
        best_score = -1.0

        for profile in self.profiles:
            score, matched_skills, title_score, freshness_score, badge, exp_badge = self._score_profile(
                job, profile, full_text
            )
            if score >= MIN_MATCH_SCORE and score > best_score:
                best_score = score
                reason = self._generate_reason(profile, matched_skills, title_score, exp_badge)
                best_match = JobMatch(
                    job=job,
                    profile_id=profile.id,
                    profile_name=profile.name,
                    match_score=round(score, 1),
                    matched_skills=matched_skills,
                    title_score=title_score,
                    freshness_score=freshness_score,
                    freshness_badge=badge,
                    summary_reason=reason
                )

        return best_match

    def _is_disqualified(self, title: str, full_text: str) -> bool:
        title_lower = title.lower()

        # 1. Disqualify Senior, Leadership, and Non-Target Titles
        disqualifying_titles = [
            "lead", "principal", "architect", "director", "vice president", "vp", "avp",
            "head of", "chief", "cto", "cio", "staff engineer", "senior manager", "sr. manager",
            "general manager", "practice head", "partner", "founder", "walk-in", "job fair",
            "mega drive", "mass hiring", "unpaid intern", "marketing", "sales", "hr recruiter"
        ]
        for term in disqualifying_titles:
            pattern = r'\b' + re.escape(term) + r'\b'
            if re.search(pattern, title_lower):
                return True

        # 2. Check explicit range patterns: e.g. "5 to 8 years", "6-11 Yrs", "7-12 yrs"
        range_matches = re.findall(
            r'(\d+)\s*(?:-|to)\s*(\d+)\s*(?:years?|yrs?)',
            full_text
        )
        for min_str, max_str in range_matches:
            try:
                min_exp = float(min_str)
                max_exp = float(max_str)
                # Disqualify if minimum experience required is > 3.5 years (e.g. 5-8, 6-10, 7-12 yrs)
                if min_exp > MAX_ALLOWED_MIN_EXP:
                    return True
                # Disqualify if maximum experience required is < 1.0 (pure intern / high school)
                if max_exp < 1.0:
                    return True
            except ValueError:
                pass

        # 3. Check "N+ years" patterns: e.g. "5+ years", "6+ yrs", "8+ years"
        plus_matches = re.findall(r'(\d+)\+\s*(?:years?|yrs?)', full_text)
        for plus_str in plus_matches:
            try:
                min_exp = float(plus_str)
                if min_exp > MAX_ALLOWED_MIN_EXP:
                    return True
            except ValueError:
                pass

        return False

    def _score_profile(self, job: Job, profile: JobProfile, full_text: str) -> Tuple[float, List[str], float, float, str, str]:
        title_lower = job.title.lower()

        # 1. Title Scoring (max 40)
        title_score = 0.0
        for target in profile.target_titles:
            t_low = target.lower()
            if t_low in title_lower:
                title_score = max(title_score, 40.0)
                break
            tokens = [tk for tk in t_low.split() if tk not in ["engineer", "developer", "software"]]
            if tokens and all(tk in title_lower for tk in tokens):
                title_score = max(title_score, 30.0)

        # 2. Skill Overlap Scoring (max 40)
        matched_skills = []
        skill_score = 0.0

        for skill in profile.primary_skills:
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, full_text):
                matched_skills.append(skill)
                skill_score += 6.5

        for skill in profile.secondary_skills:
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, full_text) and skill not in matched_skills:
                matched_skills.append(skill)
                skill_score += 2.0

        skill_score = min(skill_score, 40.0)

        # 3. Precise Experience Alignment (max 15 pts) - Calibrated for 2.5 YOE
        exp_score = 7.0
        exp_badge = "Exp: 1-4 Yrs"

        # Prime sweet spot for 2.5 YOE:
        sweet_spot_patterns = [
            r'2\s*(?:-|to)\s*4\s*(?:years?|yrs?)',
            r'2\s*(?:-|to)\s*5\s*(?:years?|yrs?)',
            r'1\s*(?:-|to)\s*3\s*(?:years?|yrs?)',
            r'1\s*(?:-|to)\s*4\s*(?:years?|yrs?)',
            r'2\+\s*(?:years?|yrs?)',
            r'3\+\s*(?:years?|yrs?)',
            r'\b(?:sde\s*2|sde-2|software\s*engineer\s*2|se\s*2|engineer\s*2|associate)\b'
        ]
        for pat in sweet_spot_patterns:
            if re.search(pat, full_text):
                exp_score = 15.0
                exp_badge = "🎯 2-4 YOE (Direct Match)"
                break

        # 4. Freshness Scoring & Badge (max 5 pts)
        freshness_score = 2.0
        badge = "✨ Recent"
        posted_lower = job.posted_at.lower()

        if any(term in posted_lower for term in ["hour", "minute", "m ago", "h ago", "today"]):
            freshness_score = 5.0
            badge = "🔥 Posted Today"
        elif any(term in posted_lower for term in ["1 day", "2 day", "yesterday"]):
            freshness_score = 4.0
            badge = "⚡ Fresh (< 48h)"

        total_score = title_score + skill_score + exp_score + freshness_score
        total_score = min(total_score, 100.0)

        return total_score, matched_skills, title_score, freshness_score, badge, exp_badge

    def _generate_reason(self, profile: JobProfile, matched_skills: List[str], title_score: float, exp_badge: str) -> str:
        reasons = [exp_badge]
        if title_score >= 30:
            reasons.append("Target Title")
        if matched_skills:
            top_skills = ", ".join(matched_skills[:3])
            reasons.append(f"Stack: {top_skills}")
        return " | ".join(reasons)
