import feedparser
import requests
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id
from config import MAX_ITEMS_PER_SOURCE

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
        jobs: List[JobItem] = []
        seen_urls = set()

        for feed_url in self.FEEDS:
            try:
                response = requests.get(feed_url, headers=self.HEADERS, timeout=12)
                if response.status_code != 200:
                    continue

                feed = feedparser.parse(response.content)
                for entry in feed.entries[:MAX_ITEMS_PER_SOURCE]:
                    link = entry.get("link", "").split("?")[0]
                    if not link or link in seen_urls:
                        continue
                    seen_urls.add(link)

                    title = entry.get("title", "Untitled Job")
                    raw_desc = entry.get("summary", "")
                    cleaned_desc = clean_html(raw_desc)
                    published = entry.get("published", "")

                    job = JobItem(
                        id=generate_job_id(self.name, link, title),
                        title=title,
                        source=self.name,
                        url=link,
                        description=cleaned_desc[:2500],
                        published_at=published,
                        company="WWR Client",
                        budget_or_salary="Not Specified",
                        location="Remote"
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[WeWorkRemotelyFetcher] Error fetching '{feed_url}': {e}")

        return jobs
