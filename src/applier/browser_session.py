import os
import sys
import site
import time
from typing import Optional

# Ensure all macOS user and homebrew site packages are in sys.path
candidate_paths = [
    site.getusersitepackages(),
    os.path.expanduser("~/Library/Python/3.12/lib/python/site-packages"),
    os.path.expanduser("~/Library/Python/3.9/lib/python/site-packages"),
    "/opt/homebrew/lib/python3.12/site-packages",
    "/usr/local/lib/python3.12/site-packages",
]
for p in candidate_paths:
    if p and os.path.exists(p) and p not in sys.path:
        sys.path.insert(0, p)

# Check local virtualenv site-packages
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
venv_site = os.path.join(base_dir, "venv", "lib", f"python{sys.version_info.major}.{sys.version_info.minor}", "site-packages")
if os.path.exists(venv_site) and venv_site not in sys.path:
    sys.path.insert(0, venv_site)

from config import PROJECT_ROOT
from src.scrapers.base import logger

SESSION_DIR = os.path.join(PROJECT_ROOT, "data", "browser_session")

def get_browser_context(headless: bool = False):
    """Launches or connects to persistent Playwright browser context."""
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        logger.error(f"[BrowserSession] Could not import Playwright: {e}")
        return None, None

    os.makedirs(SESSION_DIR, exist_ok=True)
    pw = sync_playwright().start()

    # Launch with persistent user directory so LinkedIn and Naukri sessions stay logged in
    context = pw.chromium.launch_persistent_context(
        user_data_dir=SESSION_DIR,
        headless=headless,
        viewport={"width": 1280, "height": 800},
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-setuid-sandbox",
        ],
        user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )

    return pw, context

def setup_login_session():
    """Opens visible browser window for the user to log in to LinkedIn & Naukri once."""
    print("\n" + "=" * 65)
    print("🔑 ONE-TIME LOGIN SETUP FOR LINKEDIN & NAUKRI")
    print("=" * 65)
    print("Opening browser with persistent profile at:")
    print(f"📁 {SESSION_DIR}")
    print("\nPlease log into:")
    print("  1. LinkedIn (https://www.linkedin.com/login)")
    print("  2. Naukri (https://www.naukri.com/nlogin/login)")
    print("-" * 65)

    pw, context = get_browser_context(headless=False)
    if not context:
        print("❌ Could not launch browser. Make sure Playwright and Chromium are installed.")
        return

    page_li = context.new_page()
    page_li.goto("https://www.linkedin.com/login")

    page_nk = context.new_page()
    page_nk.goto("https://www.naukri.com/nlogin/login")

    input("\n👉 Once you have successfully logged into both accounts, press [ENTER] here to save session... ")

    print("\n✅ Session successfully saved! You can now run automated applications without logging in again.")
    context.close()
    pw.stop()
