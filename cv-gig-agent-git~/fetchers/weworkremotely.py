import feedparser
import requests
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id, canonicalize_url, WorkType
from config import MAX_ITEMS_PER_SOURCE, ENABLE_WEWORKREMOTELY

class WeWorkRemotelyFetcher(BaseFetcher):
    name = "WeWorkRemotely"

    FEEDS = [
        "https://weworkremotely.com/categories/remote-machine-learning-jobs.rss",
        "https://weworkremotely.com/categories/remote-programming-jobs.rss"
    ]

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }

    def fetch(self) -> List[JobItem]:
        if not ENABLE_WEWORKREMOTELY:
            return []

        jobs: List[JobItem] = []
        seen_urls = set()

        for feed_url in self.FEEDS:
            try:
                response = requests.get(feed_url, headers=self.HEADERS, timeout=8)
                if response.status_code != 200:
                    continue

                feed = feedparser.parse(response.content)
                for entry in feed.entries[:MAX_ITEMS_PER_SOURCE]:
                    raw_link = entry.get("link", "")
                    clean_link = canonicalize_url(raw_link)
                    if not clean_link or clean_link in seen_urls:
                        continue
                    seen_urls.add(clean_link)

                    title = entry.get("title", "Untitled Job")
                    raw_desc = entry.get("summary", "")
                    cleaned_desc = clean_html(raw_desc)
                    published = entry.get("published", "")

                    work_type = WorkType.FULL_TIME_REMOTE
                    title_lower = title.lower()
                    if "contract" in title_lower or "freelance" in title_lower:
                        work_type = WorkType.SHORT_TERM_CONTRACT
                    elif any(w in title_lower for w in ["annotation", "label", "data trainer"]):
                        work_type = WorkType.AI_DATA_CONTRACT

                    job = JobItem(
                        id=generate_job_id(self.name, clean_link, title),
                        title=title,
                        source=self.name,
                        source_domain="weworkremotely.com",
                        url=clean_link,
                        canonical_url=clean_link,
                        description=cleaned_desc[:2500],
                        published_at=published,
                        company="WWR Employer",
                        budget_or_salary="Not Specified",
                        salary="Not Specified",
                        budget="Not Specified",
                        location="Remote",
                        discovery_method="rss_feed",
                        work_type=work_type
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[WeWorkRemotelyFetcher] Error fetching '{feed_url}': {e}")

        return jobs
