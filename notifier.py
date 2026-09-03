import requests
import html
from typing import List
from fetchers.base import JobItem
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, MIN_MATCH_SCORE_ALERT

class TelegramNotifier:
    """Sends clean, instant alerts directly to your phone via a free Telegram Bot."""

    def __init__(self, bot_token: str = TELEGRAM_BOT_TOKEN, chat_id: str = TELEGRAM_CHAT_ID):
        self.bot_token = bot_token
        self.chat_id = chat_id

    def is_configured(self) -> bool:
        return bool(self.bot_token and self.chat_id)

    def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """Send raw text message to configured chat."""
        if not self.is_configured():
            print("[TelegramNotifier] Token or Chat ID not set. Skipping notification.")
            return False

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": False
        }

        try:
            resp = requests.post(url, json=payload, timeout=15)
            if resp.status_code == 200:
                return True
            else:
                print(f"[TelegramNotifier] Error {resp.status_code}: {resp.text}")
                return False
        except Exception as e:
            print(f"[TelegramNotifier] Network exception: {e}")
            return False

    def notify_job(self, job: JobItem) -> bool:
        """Send a single high-fit job alert."""
        safe_title = html.escape(job.title)
        safe_company = html.escape(job.company)
        safe_source = html.escape(job.source)
        safe_budget = html.escape(job.budget_or_salary)
        safe_why = html.escape(job.why_it_fits)
        safe_pitch = html.escape(job.proposal_hook)
        safe_url = html.escape(job.url)

        msg = (
            f"🎯 <b>NEW COMPUTER VISION GIG FOUND!</b>\n\n"
            f"📌 <b>Title:</b> {safe_title}\n"
            f"🏢 <b>Source:</b> {safe_source} | <b>Client:</b> {safe_company}\n"
            f"💰 <b>Budget/Salary:</b> {safe_budget}\n"
            f"⭐ <b>Match Score:</b> <code>{job.match_score}%</code> ({job.fit_verdict})\n\n"
            f"💡 <b>Why It Fits You:</b>\n{safe_why}\n\n"
        )

        if job.proposal_hook:
            msg += (
                f"📝 <b>Tailored Proposal Pitch:</b>\n"
                f"<i>\"{safe_pitch}\"</i>\n\n"
            )

        msg += f"👉 <a href=\"{safe_url}\"><b>[Open Job Listing & Apply]</b></a>"

        return self.send_message(msg, parse_mode="HTML")

    def notify_batch(self, jobs: List[JobItem]) -> int:
        """Send notifications for all jobs exceeding MIN_MATCH_SCORE_ALERT."""
        eligible_jobs = [j for j in jobs if j.match_score >= MIN_MATCH_SCORE_ALERT]
        if not eligible_jobs:
            print(f"[TelegramNotifier] No jobs reached the alert threshold (>={MIN_MATCH_SCORE_ALERT}%).")
            return 0

        sent_count = 0
        for job in eligible_jobs:
            success = self.notify_job(job)
            if success:
                sent_count += 1
        return sent_count
