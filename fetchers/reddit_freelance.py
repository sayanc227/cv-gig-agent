import feedparser
import requests
import re
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id, canonicalize_url, WorkType
from config import MAX_ITEMS_PER_SOURCE, ENABLE_REDDIT

class RedditFreelanceFetcher(BaseFetcher):
    name = "RedditFreelance"

    SUBREDDITS = [
        "https://www.reddit.com/r/forhire/new.rss",
        "https://www.reddit.com/r/freelance_forhire/new.rss"
    ]

    KEYWORDS = [
        "vision", "yolo", "annotation", "dataset", "opencv", "ai", "machine learning",
        "deep learning", "python", "model", "image", "label", "segmentation", "detection"
    ]

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)"
    }

    def fetch(self) -> List[JobItem]:
        if not ENABLE_REDDIT:
            return []

        jobs: List[JobItem] = []
        seen_urls = set()

        for feed_url in self.SUBREDDITS:
            try:
                response = requests.get(feed_url, headers=self.HEADERS, timeout=8)
                if response.status_code != 200:
                    continue

                feed = feedparser.parse(response.content)
                for entry in feed.entries[:MAX_ITEMS_PER_SOURCE * 2]:
                    title = entry.get("title", "")
                    # Only look for [Hiring] posts, ignore [For Hire]
                    if not re.search(r"\[hiring\]", title, re.IGNORECASE):
                        continue

                    # Pre-filter for relevant domain terms
                    title_lower = title.lower()
                    raw_desc = entry.get("summary", "")
                    cleaned_desc = clean_html(raw_desc)
                    desc_lower = cleaned_desc.lower()

                    if not any(kw in title_lower or kw in desc_lower for kw in self.KEYWORDS):
                        continue

                    raw_link = entry.get("link", "")
                    clean_link = canonicalize_url(raw_link)
                    if not clean_link or clean_link in seen_urls:
                        continue
                    seen_urls.add(clean_link)

                    # Extract Budget if specified like $XX or $XX/hr
                    budget_match = re.search(r"(\$[\d,]+(?:\s*-\s*\$[\d,]+)?(?:\s*/\s*hr|\s*/\s*hour)?)", title + " " + cleaned_desc, re.IGNORECASE)
                    budget = budget_match.group(1) if budget_match else "Not Specified"

                    work_type = WorkType.FREELANCE_GIG
                    if "/hr" in budget.lower() or "/hour" in budget.lower():
                        work_type = WorkType.HOURLY_FREELANCE
                    elif any(w in title_lower for w in ["fixed", "project"]):
                        work_type = WorkType.FIXED_PRICE_PROJECT

                    clean_title = re.sub(r"^\[hiring\]\s*", "", title, flags=re.IGNORECASE).strip()

                    job = JobItem(
                        id=generate_job_id("Reddit", clean_link, title),
                        title=clean_title,
                        source="Reddit",
                        source_domain="reddit.com",
                        url=clean_link,
                        canonical_url=clean_link,
                        description=cleaned_desc[:2500],
                        published_at=entry.get("published", ""),
                        company="Direct Reddit Client",
                        budget_or_salary=budget,
                        budget=budget,
                        salary=budget,
                        location="Remote",
                        discovery_method="rss_feed",
                        work_type=work_type
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[RedditFreelanceFetcher] Error fetching '{feed_url}': {e}")

        return jobs
