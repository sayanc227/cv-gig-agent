import requests
import html
from typing import List
from fetchers.base import JobItem, WorkType
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, MIN_MATCH_SCORE_ALERT

class TelegramNotifier:
    """Sends clean, prioritized opportunity alerts directly to your phone via Telegram."""

    def __init__(self, bot_token: str = TELEGRAM_BOT_TOKEN, chat_id: str = TELEGRAM_CHAT_ID):
        self.bot_token = bot_token
        self.chat_id = chat_id

    def is_configured(self) -> bool:
        return bool(self.bot_token and self.chat_id)

    def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """Send raw text message to configured chat."""
        if not self.is_configured():
            print("[TelegramNotifier] Token or Chat ID not set. Skipping notification.", flush=True)
            return False

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": False
        }

        try:
            resp = requests.post(url, json=payload, timeout=12)
            if resp.status_code == 200:
                return True
            else:
                print(f"[TelegramNotifier] Error {resp.status_code}: {resp.text}", flush=True)
                return False
        except Exception as e:
            print(f"[TelegramNotifier] Network exception: {e}", flush=True)
            return False

    def notify_job(self, job: JobItem) -> bool:
        """Send a single high-fit job alert with V2 Application Intelligence."""
        safe_title = html.escape(job.title)
        safe_company = html.escape(job.company)
        safe_source = html.escape(job.source)
        safe_budget = html.escape(job.budget_or_salary)
        safe_why = html.escape(job.why_it_fits)
        safe_project = html.escape(job.relevant_portfolio_project)
        safe_deliverable = html.escape(job.suggested_deliverable)
        safe_pitch = html.escape(job.suggested_opening_message or job.proposal_hook)
        safe_url = html.escape(job.canonical_url or job.url)

        # Work-type icon
        if job.work_type in (WorkType.FREELANCE_GIG, WorkType.FIXED_PRICE_PROJECT):
            work_badge = "🥇 <b>FREELANCE / GIG PROJECT</b>"
        elif job.work_type in (WorkType.HOURLY_FREELANCE, WorkType.SHORT_TERM_CONTRACT):
            work_badge = "🥈 <b>HOURLY / SHORT-TERM CONTRACT</b>"
        elif job.work_type == WorkType.AI_DATA_CONTRACT:
            work_badge = "🥉 <b>AI DATA / ANNOTATION CONTRACT</b>"
        else:
            work_badge = "💼 <b>REMOTE TECHNICAL ROLE</b>"

        apply_text = "✅ <b>APPLY: YES</b>" if job.should_apply == "YES" else f"⚠️ <b>APPLY: {job.should_apply}</b>"

        msg = (
            f"🎯 <b>NEW OPPORTUNITY IDENTIFIED!</b>\n"
            f"{work_badge}\n\n"
            f"📌 <b>Title:</b> {safe_title}\n"
            f"🏢 <b>Platform:</b> {safe_source} | <b>Client:</b> {safe_company}\n"
            f"💰 <b>Pay:</b> {safe_budget}\n"
            f"⭐ <b>Match:</b> <code>{job.match_score}%</code> | {apply_text} | <b>Confidence:</b> {job.delivery_confidence}\n\n"
            f"💡 <b>Why You Can Win It:</b>\n{safe_why}\n\n"
        )

        if safe_project:
            msg += f"📂 <b>Reference Project:</b> <code>{safe_project}</code>\n"
        if safe_deliverable:
            msg += f"🤝 <b>Deliverable to Promise:</b> <i>\"{safe_deliverable}\"</i>\n\n"

        if safe_pitch:
            msg += (
                f"📝 <b>Suggested Opening Hook:</b>\n"
                f"<i>\"{safe_pitch}\"</i>\n\n"
            )

        msg += f"👉 <a href=\"{safe_url}\"><b>[Open Opportunity & Apply]</b></a>"

        return self.send_message(msg, parse_mode="HTML")

    def notify_batch(self, jobs: List[JobItem]) -> int:
        """Send notifications for all jobs exceeding MIN_MATCH_SCORE_ALERT (priority ordered)."""
        eligible_jobs = [j for j in jobs if j.match_score >= MIN_MATCH_SCORE_ALERT]
        if not eligible_jobs:
            print(f"[TelegramNotifier] No jobs reached the alert threshold (>={MIN_MATCH_SCORE_ALERT}%).", flush=True)
            return 0

        # Prioritize freelance and fixed-price gigs first in notifications
        sorted_eligible = sorted(
            eligible_jobs,
            key=lambda x: (
                0 if x.work_type in (WorkType.FREELANCE_GIG, WorkType.FIXED_PRICE_PROJECT) else (
                    1 if x.work_type in (WorkType.HOURLY_FREELANCE, WorkType.SHORT_TERM_CONTRACT) else 2
                ),
                -x.match_score
            )
        )

        sent_count = 0
        for job in sorted_eligible:
            success = self.notify_job(job)
            if success:
                sent_count += 1
        return sent_count
