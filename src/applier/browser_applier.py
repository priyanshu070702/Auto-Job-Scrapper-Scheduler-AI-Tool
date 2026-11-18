import os
import json
from typing import Dict, Any, List
from config import PROJECT_ROOT, CANDIDATE_INFO
from src.scrapers.base import logger

REVIEW_HTML_PATH = os.path.join(PROJECT_ROOT, "data", "auto_apply_review.html")

CHANNEL_BADGES = {
    "linkedin": {"label": "LinkedIn Easy Apply", "bg": "#e0f2fe", "color": "#0369a1", "border": "#bae6fd"},
    "naukri": {"label": "Naukri Fast Apply", "bg": "#ffedd5", "color": "#c2410c", "border": "#fed7aa"},
    "greenhouse": {"label": "Greenhouse Direct", "bg": "#ecfdf5", "color": "#047857", "border": "#a7f3d0"},
    "lever": {"label": "Lever Direct", "bg": "#f0fdf4", "color": "#15803d", "border": "#bbf7d0"},
    "email": {"label": "Recruiter Email", "bg": "#f3e8ff", "color": "#7e22ce", "border": "#e9d5ff"},
    "web": {"label": "Company Portal", "bg": "#f1f5f9", "color": "#334155", "border": "#cbd5e1"},
}

PROFILE_BADGES = {
    "ai_engineer": {"label": "AI & GenAI", "emoji": "🤖", "color": "#4f46e5", "bg": "#eef2ff"},
    "backend_engineer": {"label": "Backend & Java", "emoji": "⚙️", "color": "#0891b2", "bg": "#ecfeff"},
    "frontend_engineer": {"label": "Frontend & React", "emoji": "🎨", "color": "#d97706", "bg": "#fffbeb"},
}

class BrowserApplier:
    """Manages web form applications and creates an interactive review & apply dashboard."""

    def generate_review_dashboard(self, application_packages: List[Dict[str, Any]], run_date: str = "") -> str:
        """Generates a responsive, interactive HTML dashboard for 1-click review and submission."""
        if not run_date:
            from datetime import datetime
            run_date = datetime.now().strftime("%B %d, %Y")

        # Counts by category
        ai_count = sum(1 for p in application_packages if p.get("profile_id") == "ai_engineer")
        backend_count = sum(1 for p in application_packages if p.get("profile_id") == "backend_engineer")
        frontend_count = sum(1 for p in application_packages if p.get("profile_id") == "frontend_engineer")
        total_count = len(application_packages)

        # Build client-side JSON lookup to prevent escaping issues
        client_data = {}
        cards_html = ""

        for idx, pkg in enumerate(application_packages, 1):
            app_id = pkg.get("application_id", f"app_{idx}")
            job = pkg["job"]
            profile_id = pkg.get("profile_id", "ai_engineer")
            profile_meta = PROFILE_BADGES.get(profile_id, PROFILE_BADGES["ai_engineer"])
            channel_id = pkg.get("channel", "web")
            # Normalize channel key for badge lookup
            chan_key = "email" if channel_id.startswith("email") else channel_id
            chan_meta = CHANNEL_BADGES.get(chan_key, CHANNEL_BADGES["web"])

            match_score = int(pkg.get("match_score", 0))
            score_bg = "#ecfdf5" if match_score >= 80 else ("#eff6ff" if match_score >= 70 else "#f8fafc")
            score_color = "#047857" if match_score >= 80 else ("#1d4ed8" if match_score >= 70 else "#475569")
            score_border = "#a7f3d0" if match_score >= 80 else ("#bfdbfe" if match_score >= 70 else "#e2e8f0")

            resume_path = pkg.get("resume_path", "")
            resume_filename = os.path.basename(resume_path)
            # Ensure nice readable name
            if resume_filename.endswith(".json"):
                resume_filename = resume_filename.replace(".json", ".pdf")

            cover_letter = pkg.get("cover_letter", "")
            cl_display = cover_letter.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")

            answers = pkg.get("screening_answers", {})
            notice_val = answers.get("notice_period", "30 Days (Immediate / Negotiable)")
            exp_val = answers.get("experience_total", "2.5 Years")
            loc_val = answers.get("location", "Pune, Maharashtra (Open to Remote / Relocation)")
            phone_val = answers.get("phone", CANDIDATE_INFO.get("phone", "+91 6268955512"))

            matched_skills = pkg.get("matched_skills", [])
            skills_html = "".join(
                f'<span style="display:inline-block;background:#f1f5f9;color:#334155;border:1px solid #e2e8f0;font-size:11px;font-weight:600;padding:2px 8px;border-radius:12px;margin:2px 4px 2px 0;">{s}</span>'
                for s in matched_skills[:6]
            )

            client_data[app_id] = {
                "id": app_id,
                "title": job.title,
                "company": job.company,
                "url": job.url,
                "cover_letter": cover_letter,
                "profile_id": profile_id,
                "channel": chan_key
            }

            cards_html += f"""
            <div class="job-card" id="card-{app_id}" data-id="{app_id}" data-profile="{profile_id}" data-platform="{chan_key}">
                <!-- Top Meta Badges -->
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:6px;">
                    <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
                        <span style="background:{chan_meta['bg']};color:{chan_meta['color']};border:1px solid {chan_meta['border']};font-size:11px;font-weight:700;padding:3px 8px;border-radius:6px;text-transform:uppercase;">
                            {chan_meta['label']}
                        </span>
                        <span style="background:{profile_meta['bg']};color:{profile_meta['color']};font-size:11px;font-weight:700;padding:3px 8px;border-radius:6px;">
                            {profile_meta['emoji']} {profile_meta['label']}
                        </span>
                        <span style="background:#fef3c7;color:#92400e;border:1px solid #fde68a;font-size:11px;font-weight:700;padding:3px 8px;border-radius:6px;">
                            Exp: 2-4 Yrs
                        </span>
                        <span style="background:#f3f4f6;color:#4b5563;font-size:11px;font-weight:600;padding:3px 8px;border-radius:6px;">
                            #{idx}
                        </span>
                    </div>
                    <div>
                        <span style="background:{score_bg};color:{score_color};border:1px solid {score_border};font-size:12px;font-weight:800;padding:4px 10px;border-radius:8px;">
                            {match_score}% Match
                        </span>
                    </div>
                </div>

                <!-- Job Title & Company -->
                <div style="margin-bottom:10px;">
                    <h2 style="margin:0 0 4px 0;font-size:18px;color:#0f172a;font-weight:700;line-height:1.3;">
                        <a href="{job.url}" target="_blank" style="color:#0f172a;text-decoration:none;">{job.title} &nearr;</a>
                    </h2>
                    <p style="margin:0;font-size:13px;color:#475569;">
                        <strong style="color:#1e293b;">{job.company}</strong> &bull; 📍 {job.location} &bull; <span style="color:#64748b;">Source: {job.source}</span>
                    </p>
                </div>

                <!-- Matched Skills Pills -->
                {f'<div style="margin-bottom:12px;">{skills_html}</div>' if skills_html else ''}

                <!-- Quick Apply Helper Box -->
                <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:12px 14px;margin-bottom:14px;font-size:13px;color:#334155;">
                    <div style="display:flex;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:6px;">
                        <strong style="color:#0f172a;">📄 Recommended Resume:</strong>
                        <span style="background:#e0f2fe;color:#0369a1;border:1px solid #bae6fd;padding:2px 8px;border-radius:4px;font-family:monospace;font-weight:700;">
                            {resume_filename}
                        </span>
                    </div>
                    <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(180px, 1fr));gap:6px;margin-top:6px;font-size:12px;color:#475569;">
                        <div>⚡ <strong>Total Exp:</strong> {exp_val}</div>
                        <div>⚡ <strong>Notice Period:</strong> {notice_val}</div>
                        <div>⚡ <strong>Location:</strong> {loc_val}</div>
                        <div>⚡ <strong>Contact:</strong> {phone_val}</div>
                    </div>
                </div>

                <!-- Tailored Pitch / Cover Letter Accordion -->
                <details style="background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;padding:10px 14px;margin-bottom:14px;">
                    <summary style="font-weight:700;font-size:13px;color:#1e40af;cursor:pointer;user-select:none;">
                        📝 View Tailored Pitch / Cover Letter (Click to expand)
                    </summary>
                    <div style="margin-top:12px;font-size:12px;line-height:1.65;color:#334155;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:14px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,monospace;max-height:280px;overflow-y:auto;">
                        {cl_display}
                    </div>
                    <div style="margin-top:10px;text-align:right;">
                        <button id="btn-copy-{app_id}" onclick="copyPitch('{app_id}')" class="btn-copy">
                            📋 Copy Tailored Pitch to Clipboard
                        </button>
                    </div>
                </details>

                <!-- Action Footer -->
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;padding-top:12px;border-top:1px solid #f1f5f9;">
                    <div style="display:flex;gap:8px;">
                        <button id="btn-applied-{app_id}" onclick="toggleApplied('{app_id}')" class="btn-secondary">
                            Mark Applied
                        </button>
                        <button id="btn-saved-{app_id}" onclick="toggleSaved('{app_id}')" class="btn-secondary">
                            ⭐ Save
                        </button>
                    </div>
                    <div>
                        <a href="{job.url}" target="_blank" class="btn-primary">
                            🚀 Open & Apply Now &rarr;
                        </a>
                    </div>
                </div>
            </div>
            """

        client_json = json.dumps(client_data)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JobHunter AI - Daily Application & Screening Dashboard</title>
    <style>
        * {{ box-sizing: border-box; }}
        body {{
            margin: 0;
            padding: 0;
            background-color: #f1f5f9;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            color: #0f172a;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            padding: 24px 16px 80px 16px;
        }}
        .header {{
            background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
            color: #ffffff;
            padding: 26px 24px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }}
        .header h1 {{
            margin: 0 0 6px 0;
            font-size: 24px;
            font-weight: 800;
        }}
        .header p {{
            margin: 0;
            font-size: 14px;
            color: #dbeafe;
        }}
        .candidate-bar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-top: 14px;
            padding-top: 12px;
            border-top: 1px solid rgba(255, 255, 255, 0.2);
            flex-wrap: wrap;
            gap: 8px;
            font-size: 13px;
        }}
        /* Filter Controls */
        .controls-card {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 16px;
            margin-bottom: 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }}
        .tabs-row {{
            display: flex;
            gap: 6px;
            overflow-x: auto;
            padding-bottom: 8px;
            margin-bottom: 12px;
            border-bottom: 1px solid #f1f5f9;
        }}
        .tab-btn {{
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 8px 14px;
            border-radius: 6px;
            font-size: 13px;
            font-weight: 600;
            color: #475569;
            cursor: pointer;
            white-space: nowrap;
            transition: all 0.15s ease;
        }}
        .tab-btn:hover {{
            background: #e2e8f0;
        }}
        .tab-btn.active {{
            background: #2563eb;
            color: #ffffff;
            border-color: #2563eb;
        }}
        .search-row {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}
        .search-input {{
            flex: 1;
            min-width: 220px;
            padding: 10px 14px;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            font-size: 14px;
            outline: none;
        }}
        .search-input:focus {{
            border-color: #2563eb;
            box-shadow: 0 0 0 3px rgba(37,99,235,0.1);
        }}
        .select-filter {{
            padding: 10px 14px;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            font-size: 13px;
            color: #334155;
            background: #ffffff;
            outline: none;
        }}
        /* Cards */
        .job-card {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 16px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .job-card:hover {{
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.08);
        }}
        .job-card.is-applied {{
            border-color: #86efac;
            background: #f0fdf4;
            opacity: 0.88;
        }}
        .job-card.is-saved {{
            border-left: 4px solid #f59e0b;
        }}
        /* Buttons */
        .btn-primary {{
            display: inline-block;
            background: #2563eb;
            color: #ffffff;
            font-size: 13px;
            font-weight: 700;
            padding: 9px 18px;
            border-radius: 6px;
            text-decoration: none;
            transition: background 0.15s ease;
        }}
        .btn-primary:hover {{
            background: #1d4ed8;
        }}
        .btn-secondary {{
            background: #ffffff;
            border: 1px solid #cbd5e1;
            color: #334155;
            font-size: 12px;
            font-weight: 600;
            padding: 8px 12px;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.15s ease;
        }}
        .btn-secondary:hover {{
            background: #f1f5f9;
        }}
        .btn-secondary.active {{
            background: #10b981;
            color: #ffffff;
            border-color: #10b981;
        }}
        .btn-copy {{
            background: #f8fafc;
            border: 1px solid #cbd5e1;
            color: #0f172a;
            font-size: 12px;
            font-weight: 700;
            padding: 7px 14px;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.15s ease;
        }}
        .btn-copy:hover {{
            background: #e2e8f0;
        }}
        /* Toast Notification */
        .toast {{
            position: fixed;
            bottom: 24px;
            right: 24px;
            background: #0f172a;
            color: #ffffff;
            padding: 12px 20px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 600;
            box-shadow: 0 10px 15px -3px rgba(0,0,0,0.2);
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.25s ease, transform 0.25s ease;
            transform: translateY(10px);
            z-index: 9999;
        }}
        .toast.show {{
            opacity: 1;
            pointer-events: auto;
            transform: translateY(0);
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <div style="display:inline-block;background:rgba(255,255,255,0.2);padding:3px 10px;border-radius:12px;font-size:11px;font-weight:700;letter-spacing:0.5px;margin-bottom:8px;">
                ⚡ JOBHUNTER AI &bull; APPLICATION RADAR
            </div>
            <h1>Daily Job Review & Apply Dashboard</h1>
            <p>Curated 2.5+ YOE Openings &bull; {run_date} &bull; Total {total_count} Opportunities</p>

            <div class="candidate-bar">
                <div>
                    <strong>Candidate:</strong> {CANDIDATE_INFO['name']} (Software Engineer 2 @ Fiserv)
                </div>
                <div>
                    📍 Pune &bull; ✉️ {CANDIDATE_INFO['email']} &bull; 📞 {CANDIDATE_INFO['phone']}
                </div>
            </div>
        </div>

        <!-- Filter Controls -->
        <div class="controls-card">
            <!-- Tabs -->
            <div class="tabs-row">
                <button class="tab-btn active" data-tab="all" onclick="setTab('all')">
                    All Openings ({total_count})
                </button>
                <button class="tab-btn" data-tab="ai" onclick="setTab('ai')">
                    🤖 AI & GenAI ({ai_count})
                </button>
                <button class="tab-btn" data-tab="backend" onclick="setTab('backend')">
                    ⚙️ Backend & Java ({backend_count})
                </button>
                <button class="tab-btn" data-tab="frontend" onclick="setTab('frontend')">
                    🎨 Frontend & React ({frontend_count})
                </button>
                <button class="tab-btn" data-tab="applied" onclick="setTab('applied')">
                    ✅ Applied (<span id="applied-count">0</span>)
                </button>
                <button class="tab-btn" data-tab="saved" onclick="setTab('saved')">
                    ⭐ Saved (<span id="saved-count">0</span>)
                </button>
            </div>

            <!-- Search and Platform dropdown -->
            <div class="search-row">
                <input type="text" id="search-input" class="search-input" placeholder="🔍 Filter by title, company, skill (e.g. LangChain, Spring, React, Pune)..." oninput="filterJobs()">
                <select id="platform-select" class="select-filter" onchange="filterJobs()">
                    <option value="all">All Platforms</option>
                    <option value="linkedin">LinkedIn</option>
                    <option value="naukri">Naukri</option>
                    <option value="greenhouse">Greenhouse</option>
                    <option value="lever">Lever</option>
                    <option value="email">Recruiter Email</option>
                    <option value="web">Direct Web</option>
                </select>
            </div>
        </div>

        <!-- Cards List -->
        <div id="cards-container">
            {cards_html}
        </div>
    </div>

    <!-- Toast Notification -->
    <div id="toast" class="toast"></div>

    <!-- Client Data Payload -->
    <script id="packages-data" type="application/json">
        {client_json}
    </script>

    <script>
        const packagesData = JSON.parse(document.getElementById('packages-data').textContent);
        let activeTab = 'all';

        function showToast(msg) {{
            const toast = document.getElementById('toast');
            toast.textContent = msg;
            toast.classList.add('show');
            setTimeout(() => {{
                toast.classList.remove('show');
            }}, 2500);
        }}

        function copyPitch(id) {{
            const pkg = packagesData[id];
            if (!pkg || !pkg.cover_letter) return;

            navigator.clipboard.writeText(pkg.cover_letter).then(() => {{
                showToast('✅ Tailored pitch for ' + pkg.company + ' copied to clipboard!');
                const btn = document.getElementById('btn-copy-' + id);
                if (btn) {{
                    const orig = btn.innerHTML;
                    btn.innerHTML = '✅ Copied to Clipboard!';
                    btn.style.background = '#10b981';
                    btn.style.color = '#ffffff';
                    setTimeout(() => {{
                        btn.innerHTML = orig;
                        btn.style.background = '';
                        btn.style.color = '';
                    }}, 2000);
                }}
            }}).catch(() => {{
                alert('Could not copy pitch automatically. Please expand and copy manually.');
            }});
        }}

        function toggleApplied(id) {{
            let applied = JSON.parse(localStorage.getItem('jobhunter_applied') || '[]');
            const card = document.getElementById('card-' + id);
            const btn = document.getElementById('btn-applied-' + id);

            if (applied.includes(id)) {{
                applied = applied.filter(x => x !== id);
                if (card) card.classList.remove('is-applied');
                if (btn) {{
                    btn.textContent = 'Mark Applied';
                    btn.classList.remove('active');
                }}
                showToast('Application un-marked.');
            }} else {{
                applied.push(id);
                if (card) card.classList.add('is-applied');
                if (btn) {{
                    btn.textContent = '✅ Applied';
                    btn.classList.add('active');
                }}
                showToast('Marked as Applied! 🎯');
            }}

            localStorage.setItem('jobhunter_applied', JSON.stringify(applied));
            updateCounters();
            if (activeTab === 'applied') filterJobs();
        }}

        function toggleSaved(id) {{
            let saved = JSON.parse(localStorage.getItem('jobhunter_saved') || '[]');
            const card = document.getElementById('card-' + id);
            const btn = document.getElementById('btn-saved-' + id);

            if (saved.includes(id)) {{
                saved = saved.filter(x => x !== id);
                if (card) card.classList.remove('is-saved');
                if (btn) {{
                    btn.textContent = '⭐ Save';
                    btn.classList.remove('active');
                }}
                showToast('Removed from Saved.');
            }} else {{
                saved.push(id);
                if (card) card.classList.add('is-saved');
                if (btn) {{
                    btn.textContent = '★ Saved';
                    btn.classList.add('active');
                }}
                showToast('Saved to Shortlist! ⭐');
            }}

            localStorage.setItem('jobhunter_saved', JSON.stringify(saved));
            updateCounters();
            if (activeTab === 'saved') filterJobs();
        }}

        function setTab(tab) {{
            activeTab = tab;
            document.querySelectorAll('.tab-btn').forEach(btn => {{
                btn.classList.toggle('active', btn.dataset.tab === tab);
            }});
            filterJobs();
        }}

        function filterJobs() {{
            const searchVal = document.getElementById('search-input').value.toLowerCase().trim();
            const platformVal = document.getElementById('platform-select').value;
            const appliedList = JSON.parse(localStorage.getItem('jobhunter_applied') || '[]');
            const savedList = JSON.parse(localStorage.getItem('jobhunter_saved') || '[]');

            document.querySelectorAll('.job-card').forEach(card => {{
                const id = card.dataset.id;
                const profile = card.dataset.profile;
                const platform = card.dataset.platform;
                const text = card.textContent.toLowerCase();

                const matchesSearch = !searchVal || text.includes(searchVal);
                const matchesPlatform = platformVal === 'all' || platform === platformVal;

                let matchesTab = true;
                if (activeTab === 'ai') matchesTab = profile === 'ai_engineer';
                else if (activeTab === 'backend') matchesTab = profile === 'backend_engineer';
                else if (activeTab === 'frontend') matchesTab = profile === 'frontend_engineer';
                else if (activeTab === 'applied') matchesTab = appliedList.includes(id);
                else if (activeTab === 'saved') matchesTab = savedList.includes(id);

                if (matchesSearch && matchesPlatform && matchesTab) {{
                    card.style.display = 'block';
                }} else {{
                    card.style.display = 'none';
                }}
            }});
        }}

        function updateCounters() {{
            const appliedList = JSON.parse(localStorage.getItem('jobhunter_applied') || '[]');
            const savedList = JSON.parse(localStorage.getItem('jobhunter_saved') || '[]');

            const appliedCounter = document.getElementById('applied-count');
            const savedCounter = document.getElementById('saved-count');
            if (appliedCounter) appliedCounter.textContent = appliedList.length;
            if (savedCounter) savedCounter.textContent = savedList.length;

            // Reflect saved and applied classes on load
            appliedList.forEach(id => {{
                const card = document.getElementById('card-' + id);
                const btn = document.getElementById('btn-applied-' + id);
                if (card) card.classList.add('is-applied');
                if (btn) {{
                    btn.textContent = '✅ Applied';
                    btn.classList.add('active');
                }}
            }});

            savedList.forEach(id => {{
                const card = document.getElementById('card-' + id);
                const btn = document.getElementById('btn-saved-' + id);
                if (card) card.classList.add('is-saved');
                if (btn) {{
                    btn.textContent = '★ Saved';
                    btn.classList.add('active');
                }}
            }});
        }}

        // Initialize on load
        window.addEventListener('DOMContentLoaded', () => {{
            updateCounters();
        }});
    </script>
</body>
</html>"""

        os.makedirs(os.path.dirname(REVIEW_HTML_PATH), exist_ok=True)
        with open(REVIEW_HTML_PATH, "w", encoding="utf-8") as f:
            f.write(html)

        logger.info(f"[BrowserApplier] Generated review dashboard at: {REVIEW_HTML_PATH}")
        return html
