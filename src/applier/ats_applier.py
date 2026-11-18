import os
import re
import mimetypes
import uuid
import urllib.request
import urllib.parse
from typing import Dict, Any, Optional, Tuple
from src.scrapers.base import FALLBACK_SSL_CONTEXT, logger
from src.models import Job

class ATSApplier:
    """Handles direct automated submissions to Greenhouse and Lever ATS systems."""

    @staticmethod
    def is_greenhouse_url(url: str) -> bool:
        return "greenhouse.io" in url.lower()

    @staticmethod
    def is_lever_url(url: str) -> bool:
        return "jobs.lever.co" in url.lower()

    @staticmethod
    def parse_greenhouse_url(url: str) -> Optional[Tuple[str, str]]:
        """Extracts (board_token, job_id) from a Greenhouse job URL."""
        # Example patterns:
        # https://boards.greenhouse.io/embed/job_app?for=company&token=123456
        # https://boards.greenhouse.io/company/jobs/123456
        # https://job-boards.greenhouse.io/company/jobs/123456
        m = re.search(r'greenhouse\.io/(?:embed/job_app\?for=([^&]+)&token=(\d+)|(?:v1/boards/)?([^/]+)/jobs/(\d+))', url)
        if m:
            if m.group(1) and m.group(2):
                return m.group(1), m.group(2)
            if m.group(3) and m.group(4):
                return m.group(3), m.group(4)
        return None

    @staticmethod
    def parse_lever_url(url: str) -> Optional[Tuple[str, str]]:
        """Extracts (company, job_id) from a Lever job URL."""
        # Example pattern: https://jobs.lever.co/company/abcdef-1234-5678
        m = re.search(r'jobs\.lever\.co/([^/]+)/([a-f0-9\-]+)', url)
        if m:
            return m.group(1), m.group(2)
        return None

    def apply_greenhouse(
        self,
        url: str,
        applicant_data: Dict[str, Any],
        resume_path: str,
        cover_letter: str
    ) -> Tuple[bool, str]:
        """Submits application directly to Greenhouse API."""
        parsed = self.parse_greenhouse_url(url)
        if not parsed:
            return False, "Could not extract Greenhouse board and job ID."

        board_token, job_id = parsed
        api_url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs/{job_id}/applications"

        fields = {
            "first_name": applicant_data.get("first_name", "Priyanshu"),
            "last_name": applicant_data.get("last_name", "Dhapodkar"),
            "email": applicant_data.get("email", ""),
            "phone": applicant_data.get("phone", ""),
            "cover_letter_text": cover_letter,
            "urls[LinkedIn]": applicant_data.get("linkedin", ""),
            "urls[GitHub]": applicant_data.get("github", ""),
        }

        return self._send_multipart(api_url, fields, resume_path)

    def apply_lever(
        self,
        url: str,
        applicant_data: Dict[str, Any],
        resume_path: str,
        cover_letter: str
    ) -> Tuple[bool, str]:
        """Submits application directly to Lever API."""
        parsed = self.parse_lever_url(url)
        if not parsed:
            return False, "Could not extract Lever company and job ID."

        company, job_id = parsed
        api_url = f"https://api.lever.co/v0/postings/{company}/{job_id}"

        fields = {
            "name": applicant_data.get("full_name", "Priyanshu Dhapodkar"),
            "email": applicant_data.get("email", ""),
            "phone": applicant_data.get("phone", ""),
            "comments": cover_letter,
            "urls[LinkedIn]": applicant_data.get("linkedin", ""),
            "urls[GitHub]": applicant_data.get("github", ""),
        }

        return self._send_multipart(api_url, fields, resume_path)

    def _send_multipart(
        self,
        api_url: str,
        fields: Dict[str, str],
        resume_path: Optional[str] = None
    ) -> Tuple[bool, str]:
        """Encodes multipart form-data and submits via urllib with fallback SSL."""
        boundary = f"----WebKitFormBoundary{uuid.uuid4().hex[:16]}"
        body_parts = []

        # Text fields
        for name, value in fields.items():
            if value is None:
                continue
            body_parts.append(f"--{boundary}\r\n".encode("utf-8"))
            body_parts.append(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
            body_parts.append(f"{value}\r\n".encode("utf-8"))

        # Resume file upload
        if resume_path and os.path.exists(resume_path):
            filename = os.path.basename(resume_path)
            mime_type = mimetypes.guess_type(resume_path)[0] or "application/pdf"
            try:
                with open(resume_path, "rb") as f:
                    file_bytes = f.read()

                body_parts.append(f"--{boundary}\r\n".encode("utf-8"))
                body_parts.append(
                    f'Content-Disposition: form-data; name="resume"; filename="{filename}"\r\n'.encode("utf-8")
                )
                body_parts.append(f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8"))
                body_parts.append(file_bytes)
                body_parts.append(b"\r\n")
            except Exception as e:
                logger.warning(f"[ATSApplier] Could not read resume file {resume_path}: {e}")

        body_parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        payload = b"".join(body_parts)

        headers = {
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        }

        req = urllib.request.Request(api_url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, context=FALLBACK_SSL_CONTEXT, timeout=20) as resp:
                resp_text = resp.read().decode("utf-8", errors="replace")
                logger.info(f"[ATSApplier] Application submitted successfully to {api_url} (HTTP {resp.status})")
                return True, f"Submitted successfully (HTTP {resp.status})"
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode("utf-8", errors="replace")
            logger.warning(f"[ATSApplier] ATS returned HTTP {e.code}: {err_msg[:300]}")
            return False, f"HTTP {e.code}: {err_msg[:200]}"
        except Exception as e:
            logger.error(f"[ATSApplier] Submission error for {api_url}: {e}")
            return False, str(e)
