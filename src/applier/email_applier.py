import os
import re
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from typing import Optional, Tuple
from config import CANDIDATE_INFO
from src.scrapers.base import logger
from src.models import Job

class EmailApplier:
    """Applies to jobs where the employer accepts applications via email."""

    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "465"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_pass = os.getenv("SMTP_PASSWORD", "")
        self.from_email = self.smtp_user or CANDIDATE_INFO["email"]

    @staticmethod
    def extract_apply_email(job: Job) -> Optional[str]:
        """Extracts destination email from job URL (mailto) or description."""
        # 1. Check mailto in URL
        if job.url.startswith("mailto:"):
            return job.url.replace("mailto:", "").split("?")[0].strip()

        # 2. Check text for apply email pattern
        text = f"{job.url} {job.description}".lower()
        m = re.search(r'\b(apply|careers|jobs|recruitment|talent)@[a-zA-Z0-9\.\-]+\.[a-zA-Z]{2,}\b', text)
        if m:
            return m.group(0)

        # 3. Fallback generic email
        m_gen = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        if m_gen and not any(ign in m_gen.group(0) for ign in ["github", "linkedin", "example", "domain"]):
            return m_gen.group(0)

        return None

    def send_application_email(
        self,
        to_email: str,
        job: Job,
        cover_letter: str,
        resume_path: Optional[str] = None
    ) -> Tuple[bool, str]:
        """Sends an application email with resume attachment via SMTP."""
        if not self.smtp_user or not self.smtp_pass:
            return False, "SMTP credentials not configured in .env"

        subject = f"Application for {job.title} - {CANDIDATE_INFO['name']}"

        msg = MIMEMultipart()
        msg["From"] = f"{CANDIDATE_INFO['name']} <{self.from_email}>"
        msg["To"] = to_email
        msg["Subject"] = subject
        msg["Reply-To"] = CANDIDATE_INFO["email"]

        # Body
        msg.attach(MIMEText(cover_letter, "plain", "utf-8"))

        # Attach resume PDF if exists
        if resume_path and os.path.exists(resume_path):
            try:
                with open(resume_path, "rb") as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(resume_path))
                part["Content-Disposition"] = f'attachment; filename="{os.path.basename(resume_path)}"'
                msg.attach(part)
            except Exception as e:
                logger.warning(f"[EmailApplier] Failed to attach resume {resume_path}: {e}")

        # Dispatch via SMTP with SSL fallback
        try:
            ssl_ctx = ssl._create_unverified_context()
            ssl_ctx.check_hostname = False
            ssl_ctx.verify_mode = ssl.CERT_NONE

            if self.smtp_port == 465:
                server = smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=ssl_ctx, timeout=20)
            else:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=20)
                server.starttls(context=ssl_ctx)

            server.login(self.smtp_user, self.smtp_pass)
            server.sendmail(self.from_email, [to_email], msg.as_string())
            server.quit()
            logger.info(f"[EmailApplier] Application email sent successfully to {to_email} for '{job.title}'")
            return True, f"Sent email application to {to_email}"
        except Exception as e:
            logger.error(f"[EmailApplier] Failed to send email to {to_email}: {e}")
            return False, str(e)
