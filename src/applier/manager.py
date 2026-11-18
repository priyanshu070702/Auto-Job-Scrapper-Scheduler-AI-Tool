import os
import uuid
import time
from typing import List, Dict, Any, Optional
from config import PROJECT_ROOT, CANDIDATE_INFO
from src.models import Job, JobMatch
from src.deduplicator import JobDeduplicator
from src.scrapers.base import logger
from src.applier.generator import generate_cover_letter, get_resume_path, get_screening_answers
from src.applier.ats_applier import ATSApplier
from src.applier.email_applier import EmailApplier
from src.applier.browser_applier import BrowserApplier, REVIEW_HTML_PATH
from src.applier.browser_session import get_browser_context
from src.applier.linkedin_auto_applier import LinkedInAutoApplier
from src.applier.naukri_auto_applier import NaukriAutoApplier

class ApplicationManager:
    """Orchestrates job applications across ATS APIs, recruiter emails, LinkedIn Easy Apply, and Naukri."""

    def __init__(self):
        self.deduplicator = JobDeduplicator()
        self.ats_applier = ATSApplier()
        self.email_applier = EmailApplier()
        self.browser_applier = BrowserApplier()

    def prepare_package_for_match(self, match: JobMatch) -> Dict[str, Any]:
        """Prepares a structured application package for a job match without submitting."""
        job = match.job
        profile_id = match.profile_id
        app_id = str(uuid.uuid4())[:12]
        resume_path = get_resume_path(profile_id)
        cover_letter = generate_cover_letter(job, profile_id)
        screening_answers = get_screening_answers(job, profile_id)

        # Detect channel
        if self.ats_applier.is_greenhouse_url(job.url):
            channel = "greenhouse"
        elif self.ats_applier.is_lever_url(job.url):
            channel = "lever"
        elif self.email_applier.extract_apply_email(job):
            channel = "email"
        elif "linkedin.com" in job.url.lower():
            channel = "linkedin"
        elif "naukri.com" in job.url.lower():
            channel = "naukri"
        else:
            channel = "web"

        return {
            "application_id": app_id,
            "job": job,
            "profile_id": profile_id,
            "profile_name": match.profile_name,
            "match_score": match.match_score,
            "matched_skills": match.matched_skills,
            "freshness_badge": match.freshness_badge,
            "summary_reason": match.summary_reason,
            "resume_path": resume_path,
            "cover_letter": cover_letter,
            "screening_answers": screening_answers,
            "channel": channel,
            "status": "PENDING_REVIEW"
        }

    def process_matches(
        self,
        matches: List[JobMatch],
        auto_submit_ats: bool = True,
        auto_send_email: bool = False,
        auto_browser: bool = False,
        headless: bool = False
    ) -> Dict[str, Any]:
        """Processes a list of matched jobs and routes them to appropriate application channels."""
        results = {
            "total": len(matches),
            "submitted_ats": 0,
            "submitted_email": 0,
            "submitted_linkedin": 0,
            "submitted_naukri": 0,
            "prepared_web": 0,
            "skipped_already_applied": 0,
            "packages": []
        }

        # Initialize browser context if browser auto-apply is enabled
        pw = None
        browser_context = None
        browser_page = None

        if auto_browser:
            pw, browser_context = get_browser_context(headless=headless)
            if browser_context:
                browser_page = browser_context.new_page()

        try:
            for match in matches:
                job = match.job
                profile_id = match.profile_id

                # Skip if already applied
                if self.deduplicator.is_already_applied(job.id, job.url):
                    results["skipped_already_applied"] += 1
                    continue

                app_id = str(uuid.uuid4())[:12]
                resume_path = get_resume_path(profile_id)
                cover_letter = generate_cover_letter(job, profile_id)
                screening_answers = get_screening_answers(job, profile_id)

                package = {
                    "application_id": app_id,
                    "job": job,
                    "profile_id": profile_id,
                    "profile_name": match.profile_name,
                    "match_score": match.match_score,
                    "resume_path": resume_path,
                    "cover_letter": cover_letter,
                    "screening_answers": screening_answers,
                    "channel": "web",
                    "status": "PENDING_REVIEW"
                }

                # 1. Check Greenhouse ATS
                if self.ats_applier.is_greenhouse_url(job.url):
                    package["channel"] = "greenhouse"
                    if auto_submit_ats:
                        success, msg = self.ats_applier.apply_greenhouse(
                            job.url, screening_answers, resume_path, cover_letter
                        )
                        status = "APPLIED" if success else "FAILED"
                        package["status"] = status
                        self.deduplicator.record_application(
                            app_id, job.id, job.company, job.title, job.url,
                            profile_id, os.path.basename(resume_path), "greenhouse",
                            status, cover_letter, notes=msg
                        )
                        if success:
                            results["submitted_ats"] += 1
                            results["packages"].append(package)
                            continue

                # 2. Check Lever ATS
                elif self.ats_applier.is_lever_url(job.url):
                    package["channel"] = "lever"
                    if auto_submit_ats:
                        success, msg = self.ats_applier.apply_lever(
                            job.url, screening_answers, resume_path, cover_letter
                        )
                        status = "APPLIED" if success else "FAILED"
                        package["status"] = status
                        self.deduplicator.record_application(
                            app_id, job.id, job.company, job.title, job.url,
                            profile_id, os.path.basename(resume_path), "lever",
                            status, cover_letter, notes=msg
                        )
                        if success:
                            results["submitted_ats"] += 1
                            results["packages"].append(package)
                            continue

                # 3. Check Direct Email Apply
                apply_email = self.email_applier.extract_apply_email(job)
                if apply_email:
                    package["channel"] = f"email:{apply_email}"
                    if auto_send_email:
                        success, msg = self.email_applier.send_application_email(
                            apply_email, job, cover_letter, resume_path
                        )
                        status = "APPLIED" if success else "FAILED"
                        package["status"] = status
                        self.deduplicator.record_application(
                            app_id, job.id, job.company, job.title, job.url,
                            profile_id, os.path.basename(resume_path), "email",
                            status, cover_letter, notes=msg
                        )
                        if success:
                            results["submitted_email"] += 1
                            results["packages"].append(package)
                            continue

                # 4. Check LinkedIn Easy Apply
                if auto_browser and browser_page and "linkedin.com" in job.url.lower():
                    package["channel"] = "linkedin_easy_apply"
                    li_applier = LinkedInAutoApplier(browser_page)
                    success, msg = li_applier.apply(job, resume_path)
                    status = "APPLIED" if success else "FAILED"
                    package["status"] = status
                    self.deduplicator.record_application(
                        app_id, job.id, job.company, job.title, job.url,
                        profile_id, os.path.basename(resume_path), "linkedin",
                        status, cover_letter, notes=msg
                    )
                    if success:
                        results["submitted_linkedin"] += 1
                    else:
                        results["prepared_web"] += 1
                    results["packages"].append(package)
                    continue

                # 5. Check Naukri Apply
                if auto_browser and browser_page and "naukri.com" in job.url.lower():
                    package["channel"] = "naukri_apply"
                    nk_applier = NaukriAutoApplier(browser_page)
                    success, msg = nk_applier.apply(job, resume_path)
                    status = "APPLIED" if success else "FAILED"
                    package["status"] = status
                    self.deduplicator.record_application(
                        app_id, job.id, job.company, job.title, job.url,
                        profile_id, os.path.basename(resume_path), "naukri",
                        status, cover_letter, notes=msg
                    )
                    if success:
                        results["submitted_naukri"] += 1
                    else:
                        results["prepared_web"] += 1
                    results["packages"].append(package)
                    continue

                # 6. Standard Web Form / Easy Apply fallback
                self.deduplicator.record_application(
                    app_id, job.id, job.company, job.title, job.url,
                    profile_id, os.path.basename(resume_path), package["channel"],
                    "PENDING_REVIEW", cover_letter, notes="Prepared for 1-click apply"
                )
                results["prepared_web"] += 1
                results["packages"].append(package)

        finally:
            if browser_context:
                try:
                    browser_context.close()
                except Exception:
                    pass
            if pw:
                try:
                    pw.stop()
                except Exception:
                    pass

        # Generate HTML Review Dashboard for all processed packages
        if results["packages"]:
            self.browser_applier.generate_review_dashboard(results["packages"])

        return results
