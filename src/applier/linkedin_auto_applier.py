import os
import time
import re
from typing import Tuple, Optional
from config import CANDIDATE_INFO
from src.scrapers.base import logger
from src.models import Job

class LinkedInAutoApplier:
    """Automates LinkedIn Easy Apply submissions using a persistent browser session."""

    def __init__(self, page):
        self.page = page

    def apply(self, job: Job, resume_path: Optional[str] = None) -> Tuple[bool, str]:
        """Navigates to a LinkedIn job and attempts Easy Apply."""
        try:
            logger.info(f"[LinkedInApplier] Navigating to: {job.url}")
            self.page.goto(job.url, timeout=30000, wait_until="domcontentloaded")
            time.sleep(2.5)

            # Check if already applied
            if self.page.locator("text='Applied'").count() > 0 or self.page.locator(".jobs-apply-button--applied").count() > 0:
                logger.info(f"[LinkedInApplier] Already applied to {job.title} on LinkedIn.")
                return True, "Already applied previously on LinkedIn"

            # Look for Easy Apply button
            apply_btn = None
            selectors = [
                "button.jobs-apply-button",
                "button:has-text('Easy Apply')",
                ".jobs-s-apply button",
                "button[aria-label*='Easy Apply']"
            ]

            for sel in selectors:
                loc = self.page.locator(sel)
                if loc.count() > 0 and loc.first.is_visible():
                    btn_text = loc.first.inner_text().strip()
                    if "Easy Apply" in btn_text:
                        apply_btn = loc.first
                        break
                    elif "Apply" in btn_text:
                        # External apply (redirects off LinkedIn)
                        return False, "Job uses external company ATS application (not Easy Apply)"

            if not apply_btn:
                return False, "No 'Easy Apply' button found on this job listing"

            # Click Easy Apply
            logger.info(f"[LinkedInApplier] Clicking 'Easy Apply' for {job.title}...")
            apply_btn.click()
            time.sleep(2.0)

            # Process modal steps (up to 8 steps)
            modal = self.page.locator(".jobs-easy-apply-modal, div[data-test-modal]")
            if modal.count() == 0:
                return False, "Easy Apply modal did not appear"

            for step in range(8):
                time.sleep(1.5)

                # 1. Upload Resume if requested
                file_inputs = self.page.locator("input[type='file']")
                if file_inputs.count() > 0 and resume_path and os.path.exists(resume_path):
                    try:
                        file_inputs.first.set_input_files(resume_path)
                        logger.info(f"[LinkedInApplier] Attached resume: {os.path.basename(resume_path)}")
                        time.sleep(1.0)
                    except Exception as e:
                        logger.warning(f"[LinkedInApplier] Could not attach file: {e}")

                # 2. Fill Phone Number
                phone_inputs = self.page.locator("input[id*='phoneNumber'], input[id*='phone']")
                if phone_inputs.count() > 0:
                    val = phone_inputs.first.input_value().strip()
                    if not val:
                        phone_inputs.first.fill(CANDIDATE_INFO["phone"])

                # 3. Handle Common Screening Numeric Questions
                num_inputs = self.page.locator("input[type='text'], input[type='number']")
                for idx in range(num_inputs.count()):
                    inp = num_inputs.nth(idx)
                    try:
                        if not inp.is_visible() or inp.input_value().strip():
                            continue
                        # Look at parent text or label
                        label_text = inp.evaluate("el => el.closest('div')?.innerText || ''").lower()
                        if any(kw in label_text for kw in ["year", "experience", "how many"]):
                            inp.fill("2.5")
                        elif "notice" in label_text:
                            inp.fill("30")
                    except Exception:
                        pass

                # 4. Handle Radio Buttons (Yes/No questions)
                radios = self.page.locator("input[type='radio']")
                if radios.count() > 0:
                    # Select 'Yes' for authorization to work
                    yes_labels = self.page.locator("label:has-text('Yes')")
                    if yes_labels.count() > 0 and yes_labels.first.is_visible():
                        try:
                            yes_labels.first.click()
                        except Exception:
                            pass

                # 5. Check if Submit button is present
                submit_btn = self.page.locator("button[aria-label*='Submit application'], button:has-text('Submit application')")
                if submit_btn.count() > 0 and submit_btn.first.is_visible():
                    logger.info("[LinkedInApplier] Found 'Submit application' button. Submitting...")
                    submit_btn.first.click()
                    time.sleep(3.0)

                    # Close confirmation modal if appears
                    dismiss_btn = self.page.locator("button[aria-label*='Dismiss'], button:has-text('Done')")
                    if dismiss_btn.count() > 0:
                        dismiss_btn.first.click()

                    return True, "Application successfully submitted via LinkedIn Easy Apply!"

                # 6. Check for Review button
                review_btn = self.page.locator("button[aria-label*='Review your application'], button:has-text('Review')")
                if review_btn.count() > 0 and review_btn.first.is_visible():
                    review_btn.first.click()
                    time.sleep(1.5)
                    continue

                # 7. Check for Next button
                next_btn = self.page.locator("button[aria-label*='Continue to next step'], button:has-text('Next')")
                if next_btn.count() > 0 and next_btn.first.is_visible():
                    next_btn.first.click()
                    time.sleep(1.5)
                    continue

                # If no progress buttons found, break
                break

            return False, "Could not complete all required questionnaire steps automatically."

        except Exception as e:
            logger.error(f"[LinkedInApplier] Error applying to {job.title}: {e}")
            return False, str(e)
