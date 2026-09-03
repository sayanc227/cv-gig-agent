import feedparser
import requests
import re
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id
from config import MAX_ITEMS_PER_SOURCE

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
        jobs: List[JobItem] = []
        seen_urls = set()

        for feed_url in self.SUBREDDITS:
            try:
                response = requests.get(feed_url, headers=self.HEADERS, timeout=12)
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

                    link = entry.get("link", "")
                    if not link or link in seen_urls:
                        continue
                    seen_urls.add(link)

                    # Extract Budget if specified like $XX or $XX/hr
                    budget_match = re.search(r"(\$[\d,]+(?:\s*-\s*\$[\d,]+)?(?:\s*/\s*hr|\s*/\s*hour)?)", title + " " + cleaned_desc, re.IGNORECASE)
                    budget = budget_match.group(1) if budget_match else "Not Specified"

                    clean_title = re.sub(r"^\[hiring\]\s*", "", title, flags=re.IGNORECASE).strip()

                    job = JobItem(
                        id=generate_job_id(self.name, link, title),
                        title=clean_title,
                        source="Reddit",
                        url=link,
                        description=cleaned_desc[:2500],
                        published_at=entry.get("published", ""),
                        company="Reddit Employer",
                        budget_or_salary=budget,
                        location="Remote"
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[RedditFreelanceFetcher] Error fetching '{feed_url}': {e}")

        return jobs
