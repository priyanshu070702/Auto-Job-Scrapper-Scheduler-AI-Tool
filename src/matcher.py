import re
from typing import List, Dict, Optional, Tuple
from config import JobProfile, PROFILES, MIN_MATCH_SCORE
from src.models import Job, JobMatch

class ResumeMatcher:
    def __init__(self, profiles: List[JobProfile] = PROFILES):
        self.profiles = profiles

    def evaluate_job(self, job: Job) -> Optional[JobMatch]:
        """Matches a job against all 3 resume profiles and returns the best match if above threshold."""
        best_match: Optional[JobMatch] = None
        best_score = -1.0

        full_text = f"{job.title} {job.description} {' '.join(job.tags)}".lower()

        # Check for immediate disqualifiers
        if self._is_disqualified(job.title.lower(), full_text):
            return None

        for profile in self.profiles:
            score, matched_skills, title_score, freshness_score, badge = self._score_profile(job, profile, full_text)
            if score >= MIN_MATCH_SCORE and score > best_score:
                best_score = score
                reason = self._generate_reason(profile, matched_skills, title_score)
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

    def _is_disqualified(self, title_lower: str, full_text: str) -> bool:
        # Exclude executive / lead / 8+ years or non-tech jobs
        disqualifying_titles = [
            "vice president", "vp of", "director of", "head of", "principal engineer",
            "chief", "cto", "cio", "unpaid intern", "marketing manager", "sales representative",
            "recruiter", "account executive", "legal counsel", "product manager"
        ]
        for term in disqualifying_titles:
            if term in title_lower:
                return True

        # Check for extreme experience requirements (e.g. 8+ years, 10+ years)
        exp_matches = re.findall(r'(\d+)\+?\s*(?:to\s*(\d+))?\s*(?:years?|yrs?)\s*(?:of)?\s*(?:exp|experience)', full_text)
        for match in exp_matches:
            try:
                min_exp = int(match[0])
                if min_exp >= 7:
                    return True
            except ValueError:
                pass

        return False

    def _score_profile(self, job: Job, profile: JobProfile, full_text: str) -> Tuple[float, List[str], float, float, str]:
        title_lower = job.title.lower()

        # 1. Title Scoring (max 40)
        title_score = 0.0
        for target in profile.target_titles:
            t_low = target.lower()
            if t_low in title_lower:
                title_score = max(title_score, 40.0)
                break
            # partial match: tokens
            tokens = [tk for tk in t_low.split() if tk not in ["engineer", "developer", "software"]]
            if tokens and all(tk in title_lower for tk in tokens):
                title_score = max(title_score, 30.0)

        # 2. Skill Overlap Scoring (max 45)
        matched_skills = []
        skill_score = 0.0

        for skill in profile.primary_skills:
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, full_text):
                matched_skills.append(skill)
                skill_score += 7.0

        for skill in profile.secondary_skills:
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, full_text) and skill not in matched_skills:
                matched_skills.append(skill)
                skill_score += 2.5

        skill_score = min(skill_score, 45.0)

        # 3. Experience & Level Alignment (max 10)
        exp_score = 5.0  # default mid-level
        if any(term in title_lower for term in ["junior", "associate", "se 2", "sde 2", "sde-2", "mid", "engineer 2", "se ii"]):
            exp_score = 10.0
        elif any(term in full_text for term in ["2-4 years", "2 to 4 years", "2+ years", "3+ years"]):
            exp_score = 10.0

        # 4. Freshness Scoring & Badge (max 5)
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

        return total_score, matched_skills, title_score, freshness_score, badge

    def _generate_reason(self, profile: JobProfile, matched_skills: List[str], title_score: float) -> str:
        reasons = []
        if title_score >= 30:
            reasons.append("Direct title alignment")
        if matched_skills:
            top_skills = ", ".join(matched_skills[:4])
            reasons.append(f"Skills matched: {top_skills}")
        return " | ".join(reasons) if reasons else "Matches candidate experience level and core stack."
