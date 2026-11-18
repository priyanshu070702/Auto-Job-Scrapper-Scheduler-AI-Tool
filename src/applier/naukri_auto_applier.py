import os
import time
from typing import Tuple, Optional
from config import CANDIDATE_INFO
from src.scrapers.base import logger
from src.models import Job

class NaukriAutoApplier:
    """Automates Naukri 1-Click Fast Apply submissions using a persistent browser session."""

    def __init__(self, page):
        self.page = page

    def apply(self, job: Job, resume_path: Optional[str] = None) -> Tuple[bool, str]:
        """Navigates to a Naukri job and attempts direct application."""
        try:
            logger.info(f"[NaukriApplier] Navigating to: {job.url}")
            self.page.goto(job.url, timeout=30000, wait_until="domcontentloaded")
            time.sleep(2.5)

            # Check if already applied
            already_applied = (
                self.page.locator("text='Already Applied'").count() > 0 or
                self.page.locator(".already-applied").count() > 0 or
                self.page.locator("text='You have already applied'").count() > 0
            )
            if already_applied:
                logger.info(f"[NaukriApplier] Already applied to {job.title} on Naukri.")
                return True, "Already applied previously on Naukri"

            # Check if login is needed
            if self.page.locator("a:has-text('Login to apply')").count() > 0 or self.page.locator("text='Login to Apply'").count() > 0:
                return False, "Not logged in to Naukri. Run 'python apply.py --login' to authenticate."

            # Find apply button
            apply_btn = None
            selectors = [
                "#apply-button",
                "button#apply-button",
                "button:has-text('Apply')",
                ".apply-button",
                ".apply-message-button"
            ]

            for sel in selectors:
                loc = self.page.locator(sel)
                if loc.count() > 0 and loc.first.is_visible():
                    btn_text = loc.first.inner_text().strip()
                    if "company site" in btn_text.lower():
                        return False, "Job redirects to company career site (not direct Naukri apply)"
                    apply_btn = loc.first
                    break

            if not apply_btn:
                return False, "No direct 'Apply' button found on Naukri page"

            # Click Apply
            logger.info(f"[NaukriApplier] Clicking 'Apply' for {job.title}...")
            apply_btn.click()
            time.sleep(2.5)

            # Check for questionnaire / chatbot questions
            chat_container = self.page.locator(".bot-apply, .chatbot-container, .apply-dialog")
            if chat_container.count() > 0:
                logger.info("[NaukriApplier] Questionnaire detected. Answering screening questions...")
                time.sleep(1.5)

                # Select / click quick answer chips (e.g. Yes, 15-30 days, Pune)
                chips = self.page.locator(".chip, .option-item, button:has-text('Yes')")
                for i in range(min(5, chips.count())):
                    chip = chips.nth(i)
                    if chip.is_visible():
                        chip.click()
                        time.sleep(1.0)

                # Look for Save & Apply button
                save_btn = self.page.locator("button:has-text('Save and Apply'), button:has-text('Submit'), button:has-text('Apply')")
                if save_btn.count() > 0 and save_btn.first.is_visible():
                    save_btn.first.click()
                    time.sleep(2.5)

            # Check for success confirmation
            success_indicators = [
                "text='Applied successfully'",
                "text='Application sent'",
                "text='Successfully applied'",
                ".success-message",
                ".apply-success"
            ]
            for ind in success_indicators:
                if self.page.locator(ind).count() > 0:
                    logger.info(f"[NaukriApplier] Successfully applied to {job.title}!")
                    return True, "Application successfully submitted via Naukri 1-Click Apply!"

            return True, "Apply clicked (Naukri application triggered)"

        except Exception as e:
            logger.error(f"[NaukriApplier] Error applying to {job.title}: {e}")
            return False, str(e)
