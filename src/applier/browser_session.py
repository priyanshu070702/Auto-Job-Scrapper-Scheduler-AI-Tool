import os
import sys
import time
from typing import Optional
from config import PROJECT_ROOT
from src.scrapers.base import logger

SESSION_DIR = os.path.join(PROJECT_ROOT, "data", "browser_session")

def get_browser_context(headless: bool = False):
    """Launches or connects to persistent Playwright browser context."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        logger.error("[BrowserSession] Playwright is not installed. Run: pip install playwright && playwright install chromium")
        return None, None

    os.makedirs(SESSION_DIR, exist_ok=True)
    pw = sync_playwright().start()

    # Launch with persistent user directory so LinkedIn and Naukri sessions stay logged in
    context = pw.chromium.launch_persistent_context(
        user_data_dir=SESSION_DIR,
        headless=headless,
        channel="chrome" if os.path.exists("/Applications/Google Chrome.app") else None,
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
