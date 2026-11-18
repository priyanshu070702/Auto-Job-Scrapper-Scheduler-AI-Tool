import os
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from typing import List, Dict, Optional
from config import CANDIDATE_INFO, PREVIEW_HTML_PATH
from src.models import JobMatch
from src.scrapers.base import logger

SECTION_METADATA = {
    "ai_engineer": {
        "title": "AI & GenAI Engineering",
        "emoji": "🤖",
        "badge_color": "#4f46e5",
        "bg_light": "#eef2ff",
        "description": "Agentic AI, LLMs, RAG, Azure OpenAI, FastAPI & Python roles"
    },
    "backend_engineer": {
        "title": "Backend & Distributed Systems",
        "emoji": "⚙️",
        "badge_color": "#0891b2",
        "bg_light": "#ecfeff",
        "description": "Java, Spring Boot, Spring Batch, Microservices & PostgreSQL roles"
    },
    "frontend_engineer": {
        "title": "Frontend & UI Engineering",
        "emoji": "🎨",
        "badge_color": "#d97706",
        "bg_light": "#fffbeb",
        "description": "React.js, Next.js, TypeScript, Redux & Web Performance roles"
    }
}

class EmailNotifier:
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "465"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_pass = os.getenv("SMTP_PASSWORD", "")
        self.to_email = os.getenv("RECIPIENT_EMAIL", CANDIDATE_INFO["email"])

    def generate_html_digest(self, matches_by_profile: Dict[str, List[JobMatch]], run_date: str, has_dashboard: bool = True) -> str:
        total_jobs = sum(len(m_list) for m_list in matches_by_profile.values())

        sections_html = ""
        for prof_id, meta in SECTION_METADATA.items():
            matches = matches_by_profile.get(prof_id, [])
            if not matches:
                continue

            cards_html = ""
            for m in matches:
                skill_pills = "".join(
                    f'<span style="display:inline-block;background:#f3f4f6;color:#374151;font-size:11px;font-weight:600;padding:2px 8px;border-radius:12px;margin:2px 4px 2px 0;">{s}</span>'
                    for s in m.matched_skills[:5]
                )

                score_color = "#10b981" if m.match_score >= 70 else "#3b82f6"

                cards_html += f"""
                <div style="background:#ffffff;border:1px solid #e5e7eb;border-radius:8px;padding:16px;margin-bottom:14px;box-shadow:0 1px 2px rgba(0,0,0,0.05);">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px;">
                        <div>
                            <span style="display:inline-block;background:{meta['bg_light']};color:{meta['badge_color']};font-size:11px;font-weight:700;padding:2px 8px;border-radius:4px;text-transform:uppercase;margin-bottom:4px;">
                                {m.freshness_badge}
                            </span>
                            <span style="display:inline-block;background:#ecfdf5;color:#047857;border:1px solid #a7f3d0;font-size:11px;font-weight:700;padding:2px 8px;border-radius:4px;margin-bottom:4px;margin-left:4px;">
                                {m.summary_reason.split(' | ')[0] if m.summary_reason else 'Exp: 2-4 Yrs'}
                            </span>
                            <h3 style="margin:4px 0 2px 0;font-size:16px;color:#111827;font-weight:700;">
                                <a href="{m.job.url}" target="_blank" style="color:#1e40af;text-decoration:none;">{m.job.title}</a>
                            </h3>
                            <p style="margin:0;font-size:13px;color:#4b5563;">
                                <strong>{m.job.company}</strong> &bull; <span style="color:#6b7280;">📍 {m.job.location}</span>
                            </p>
                        </div>
                        <div style="text-align:right;">
                            <span style="display:inline-block;background:#f0fdf4;border:1px solid #bbf7d0;color:{score_color};font-size:13px;font-weight:800;padding:3px 8px;border-radius:6px;">
                                {int(m.match_score)}% Match
                            </span>
                        </div>
                    </div>

                    <div style="margin:6px 0;font-size:12px;color:#4b5563;">
                        <span style="color:#6b7280;">Matched Stack:</span> {skill_pills}
                    </div>

                    <div style="background:#f8fafc;border-radius:6px;padding:8px 12px;margin:8px 0;font-size:12px;color:#334155;">
                        <strong>📄 Recommended Resume:</strong> <code style="background:#e0f2fe;color:#0369a1;padding:1px 6px;border-radius:4px;font-weight:700;">{prof_id}.pdf</code> &bull; 
                        <span style="color:#64748b;">Notice: 30d &bull; 2.5 YOE &bull; Pune / Remote</span>
                    </div>

                    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;padding-top:8px;border-top:1px dashed #f3f4f6;">
                        <span style="font-size:11px;color:#9ca3af;">Source: {m.job.source} &bull; {m.job.posted_at}</span>
                        <a href="{m.job.url}" target="_blank" style="background:#2563eb;color:#ffffff;padding:6px 14px;border-radius:6px;font-size:12px;font-weight:600;text-decoration:none;display:inline-block;">
                            Apply Opening &rarr;
                        </a>
                    </div>
                </div>
                """

            sections_html += f"""
            <div style="margin-top:28px;margin-bottom:20px;">
                <div style="display:flex;align-items:center;border-bottom:2px solid {meta['badge_color']};padding-bottom:8px;margin-bottom:16px;">
                    <span style="font-size:24px;margin-right:10px;">{meta['emoji']}</span>
                    <div>
                        <h2 style="margin:0;font-size:18px;color:#111827;font-weight:700;">{meta['title']} ({len(matches)} openings)</h2>
                        <p style="margin:2px 0 0 0;font-size:12px;color:#6b7280;">{meta['description']}</p>
                    </div>
                </div>
                {cards_html}
            </div>
            """

        dashboard_callout = """
        <!-- Attached Dashboard Notification Callout -->
        <div style="background:#eff6ff;border:2px solid #3b82f6;border-radius:10px;padding:16px 20px;margin:20px 24px 0 24px;">
            <div style="display:flex;align-items:center;">
                <span style="font-size:26px;margin-right:12px;line-height:1;">⚡</span>
                <div>
                    <h3 style="margin:0 0 4px 0;font-size:15px;color:#1e40af;font-weight:700;">
                        Interactive Application Dashboard Attached!
                    </h3>
                    <p style="margin:0;font-size:13px;color:#1e3a8a;line-height:1.4;">
                        We have attached <strong>JobHunter_Apply_Dashboard.html</strong> to this email. Open it in Chrome or Safari on your computer or phone to browse all {total_jobs} jobs with 1-click tailored pitch copying, recommended resumes, and application tracking!
                    </p>
                </div>
            </div>
        </div>
        """ if has_dashboard else ""

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Daily Job Radar Digest - {run_date}</title>
</head>
<body style="margin:0;padding:0;background-color:#f9fafb;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#1f2937;">
    <div style="max-width:720px;margin:20px auto;background:#ffffff;border-radius:12px;overflow:hidden;border:1px solid #e5e7eb;box-shadow:0 4px 6px -1px rgba(0,0,0,0.05);">
        
        <!-- Header -->
        <div style="background:linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);padding:28px 24px;color:#ffffff;text-align:left;">
            <div style="display:inline-block;background:rgba(255,255,255,0.2);padding:4px 10px;border-radius:20px;font-size:12px;font-weight:600;letter-spacing:0.5px;margin-bottom:8px;">
                🎯 AI RESUME JOB RADAR
            </div>
            <h1 style="margin:4px 0 6px 0;font-size:22px;font-weight:800;color:#ffffff;">Daily Job Openings Digest</h1>
            <p style="margin:0;font-size:14px;color:#dbeafe;line-height:1.4;">
                Curated for <strong>{CANDIDATE_INFO['name']}</strong> &bull; 2.5+ YOE Profile &bull; {run_date}
            </p>
        </div>

        {dashboard_callout}

        <!-- Quick Summary Bar -->
        <div style="background:#f8fafc;border-bottom:1px solid #e2e8f0;padding:14px 24px;display:flex;justify-content:space-around;text-align:center;margin-top:16px;">
            <div>
                <span style="display:block;font-size:20px;font-weight:800;color:#1e40af;">{total_jobs}</span>
                <span style="font-size:11px;color:#64748b;font-weight:600;text-transform:uppercase;">Fresh Jobs Found</span>
            </div>
            <div>
                <span style="display:block;font-size:20px;font-weight:800;color:#4f46e5;">{len(matches_by_profile.get('ai_engineer', []))}</span>
                <span style="font-size:11px;color:#64748b;font-weight:600;text-transform:uppercase;">AI / LLM</span>
            </div>
            <div>
                <span style="display:block;font-size:20px;font-weight:800;color:#0891b2;">{len(matches_by_profile.get('backend_engineer', []))}</span>
                <span style="font-size:11px;color:#64748b;font-weight:600;text-transform:uppercase;">Backend / Java</span>
            </div>
            <div>
                <span style="display:block;font-size:20px;font-weight:800;color:#d97706;">{len(matches_by_profile.get('frontend_engineer', []))}</span>
                <span style="font-size:11px;color:#64748b;font-weight:600;text-transform:uppercase;">Frontend / React</span>
            </div>
        </div>

        <!-- Job Listings -->
        <div style="padding:16px 24px;">
            {sections_html}
        </div>

        <!-- Footer -->
        <div style="background:#f9fafb;border-top:1px solid #e5e7eb;padding:20px 24px;text-align:center;font-size:12px;color:#6b7280;line-height:1.5;">
            <p style="margin:0 0 6px 0;">This email was automatically generated by <strong>JobHunter AI</strong> based on your 3 resumes (AI, Backend, Frontend).</p>
            <p style="margin:0;">Targeting Pune, Bangalore, India & Remote openings posted within the last 24-72 hours.</p>
        </div>

    </div>
</body>
</html>"""

        # Save local copy for preview
        os.makedirs(os.path.dirname(PREVIEW_HTML_PATH), exist_ok=True)
        with open(PREVIEW_HTML_PATH, "w", encoding="utf-8") as f:
            f.write(html)

        return html

    def dispatch(self, html_content: str, run_date: str, job_count: int, dashboard_html: Optional[str] = None) -> bool:
        """Sends the digest email with attached interactive HTML application dashboard."""
        if not self.smtp_user or not self.smtp_pass:
            logger.warning(
                f"[Notifier] SMTP credentials not set. Saved HTML digest preview to: {PREVIEW_HTML_PATH}\n"
                f"To send emails to {self.to_email}, configure SMTP_USER and SMTP_PASSWORD in your .env file."
            )
            return False

        subject = f"🎯 {job_count} Fresh Tech Jobs for You ({run_date}) - AI, Backend & Frontend (Dashboard Attached)"

        # Use MIMEMultipart("mixed") so we can attach both HTML email body and interactive dashboard file
        msg = MIMEMultipart("mixed")
        msg["Subject"] = subject
        msg["From"] = f"JobHunter AI <{self.smtp_user}>"
        msg["To"] = self.to_email

        # Attach email body
        msg.attach(MIMEText(html_content, "html", "utf-8"))

        # Attach interactive dashboard HTML file
        if dashboard_html:
            clean_date = run_date.replace(" ", "_").replace(",", "")
            filename = f"JobHunter_Apply_Dashboard_{clean_date}.html"
            part = MIMEApplication(dashboard_html.encode("utf-8"), Name=filename)
            part["Content-Disposition"] = f'attachment; filename="{filename}"'
            msg.attach(part)
            logger.info(f"[Notifier] Attached interactive dashboard file ({filename}) to email.")

        try:
            logger.info(f"[Notifier] Connecting to SMTP server {self.smtp_host}:{self.smtp_port}...")
            ssl_ctx = ssl._create_unverified_context()
            ssl_ctx.check_hostname = False
            ssl_ctx.verify_mode = ssl.CERT_NONE

            if self.smtp_port == 465:
                server = smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=ssl_ctx, timeout=15)
            else:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=15)
                server.starttls(context=ssl_ctx)

            server.login(self.smtp_user, self.smtp_pass)
            server.sendmail(self.smtp_user, [self.to_email], msg.as_string())
            server.quit()
            logger.info(f"[Notifier] Successfully sent email with {job_count} jobs to {self.to_email}!")
            return True
        except Exception as e:
            logger.error(f"[Notifier] Failed to send email: {e}")
            return False
