import os
import json
from typing import Dict, Any, List
from config import PROJECT_ROOT, CANDIDATE_INFO
from src.models import JobMatch
from src.scrapers.base import logger

REVIEW_HTML_PATH = os.path.join(PROJECT_ROOT, "data", "auto_apply_review.html")

class BrowserApplier:
    """Manages web form applications and creates an interactive review dashboard."""

    def generate_review_dashboard(self, application_packages: List[Dict[str, Any]]) -> str:
        """Generates a responsive HTML dashboard for 1-click review and submission."""
        rows_html = ""
        for idx, pkg in enumerate(application_packages, 1):
            job = pkg["job"]
            profile_name = pkg["profile_name"]
            resume_name = os.path.basename(pkg["resume_path"])
            cover_letter = pkg["cover_letter"].replace("\n", "\\n").replace("'", "\\'")
            cl_display = pkg["cover_letter"].replace("\n", "<br>")

            answers = pkg["screening_answers"]

            rows_html += f"""
            <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:10px;padding:20px;margin-bottom:20px;box-shadow:0 1px 3px rgba(0,0,0,0.05);">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px;">
                    <div>
                        <span style="display:inline-block;background:#e0f2fe;color:#0369a1;font-size:11px;font-weight:700;padding:2px 8px;border-radius:4px;text-transform:uppercase;margin-bottom:6px;">
                            #{idx} &bull; {pkg['channel'].upper()} &bull; {profile_name}
                        </span>
                        <h2 style="margin:2px 0 4px 0;font-size:18px;color:#0f172a;">{job.title}</h2>
                        <p style="margin:0;font-size:14px;color:#475569;">
                            <strong>{job.company}</strong> &bull; 📍 {job.location} &bull; <span style="color:#2563eb;font-weight:600;">{pkg.get('match_score', 0)}% Match</span>
                        </p>
                    </div>
                    <div style="text-align:right;">
                        <a href="{job.url}" target="_blank" style="background:#2563eb;color:#ffffff;padding:8px 16px;border-radius:6px;font-size:13px;font-weight:600;text-decoration:none;display:inline-block;">
                            Open & Apply &rarr;
                        </a>
                    </div>
                </div>

                <!-- Matched Resume & Quick Answers -->
                <div style="background:#f8fafc;border-radius:8px;padding:12px 16px;margin:12px 0;font-size:13px;color:#334155;">
                    <div style="margin-bottom:6px;">
                        <strong>📄 Recommended Resume:</strong> <code style="background:#e2e8f0;padding:2px 6px;border-radius:4px;">{resume_name}</code>
                    </div>
                    <div>
                        <strong>⚡ Quick Answers:</strong> Notice: {answers['notice_period']} &bull; Total Exp: 2.5 YOE &bull; Location: {answers['location']}
                    </div>
                </div>

                <!-- Tailored Cover Letter -->
                <details style="margin-top:10px;background:#ffffff;border:1px solid #e2e8f0;border-radius:6px;padding:10px;">
                    <summary style="font-weight:600;font-size:13px;color:#1e40af;cursor:pointer;">
                        📝 View Tailored Cover Letter / Pitch (Click to expand)
                    </summary>
                    <div style="margin-top:10px;font-size:12px;line-height:1.6;color:#334155;background:#f1f5f9;padding:12px;border-radius:6px;">
                        {cl_display}
                    </div>
                    <button onclick="navigator.clipboard.writeText('{cover_letter}'); alert('Tailored cover letter copied to clipboard!');" 
                            style="margin-top:8px;background:#f8fafc;border:1px solid #cbd5e1;padding:6px 12px;border-radius:4px;font-size:12px;cursor:pointer;font-weight:600;color:#0f172a;">
                        📋 Copy Pitch to Clipboard
                    </button>
                </details>
            </div>
            """

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>JobHunter AI - Auto-Apply & Review Dashboard</title>
</head>
<body style="margin:0;padding:20px;background:#f1f5f9;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,sans-serif;">
    <div style="max-width:800px;margin:0 auto;">
        <div style="background:#1e3a8a;color:#ffffff;padding:24px;border-radius:10px;margin-bottom:24px;">
            <h1 style="margin:0 0 6px 0;font-size:22px;">⚡ Auto-Apply & Screening Dashboard</h1>
            <p style="margin:0;font-size:14px;color:#bfdbfe;">
                Tailored for <strong>{CANDIDATE_INFO['name']}</strong> &bull; Total {len(application_packages)} Openings Ready
            </p>
        </div>
        {rows_html}
    </div>
</body>
</html>"""

        os.makedirs(os.path.dirname(REVIEW_HTML_PATH), exist_ok=True)
        with open(REVIEW_HTML_PATH, "w", encoding="utf-8") as f:
            f.write(html)

        logger.info(f"[BrowserApplier] Generated review dashboard at: {REVIEW_HTML_PATH}")
        return html
