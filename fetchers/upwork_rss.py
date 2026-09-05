import urllib.parse
import feedparser
import requests
import re
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id, canonicalize_url, WorkType
from config import MAX_ITEMS_PER_SOURCE, ENABLE_UPWORK

class UpworkRSSFetcher(BaseFetcher):
    name = "Upwork"

    QUERIES = [
        '"computer vision"',
        'yolo OR yolov8 OR yolov11',
        '"data annotation" OR "image annotation"',
        '"label studio" OR cvat OR roboflow',
        '"object detection" OR "instance segmentation"'
    ]

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    }

    def fetch(self) -> List[JobItem]:
        if not ENABLE_UPWORK:
            return []

        jobs: List[JobItem] = []
        seen_urls = set()

        for query in self.QUERIES:
            encoded_query = urllib.parse.quote(query)
            rss_url = f"https://www.upwork.com/ab/feed/jobs/rss?q={encoded_query}&sort=recency"

            try:
                response = requests.get(rss_url, headers=self.HEADERS, timeout=8)
                if response.status_code != 200:
                    continue

                feed = feedparser.parse(response.content)
                for entry in feed.entries[:MAX_ITEMS_PER_SOURCE]:
                    raw_link = entry.get("link", "")
                    clean_link = canonicalize_url(raw_link)
                    if not clean_link or clean_link in seen_urls:
                        continue
                    seen_urls.add(clean_link)

                    raw_desc = entry.get("summary", "")
                    cleaned_desc = clean_html(raw_desc)

                    # Extract Budget if mentioned in Upwork format
                    budget = "Not Specified"
                    work_type = WorkType.FREELANCE_GIG
                    budget_match = re.search(r"Budget\s*:\s*(\$[\d,]+)", cleaned_desc, re.IGNORECASE)
                    hourly_match = re.search(r"Hourly Range\s*:\s*(\$[\d\.\-]+(?:\s*-\s*\$[\d\.\-]+)?)", cleaned_desc, re.IGNORECASE)
                    if budget_match:
                        budget = budget_match.group(1)
                        work_type = WorkType.FIXED_PRICE_PROJECT
                    elif hourly_match:
                        budget = f"Hourly: {hourly_match.group(1)}"
                        work_type = WorkType.HOURLY_FREELANCE

                    title = entry.get("title", "Untitled Gig").replace(" - Upwork", "").strip()
                    published = entry.get("published", "")

                    job = JobItem(
                        id=generate_job_id(self.name, clean_link, title),
                        title=title,
                        source=self.name,
                        source_domain="upwork.com",
                        url=clean_link,
                        canonical_url=clean_link,
                        description=cleaned_desc[:2500],
                        published_at=published,
                        company="Upwork Client",
                        budget_or_salary=budget,
                        budget=budget,
                        salary=budget,
                        location="Remote / Worldwide",
                        discovery_method="rss_feed",
                        work_type=work_type
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[UpworkRSSFetcher] Error fetching query '{query}': {e}")

        return jobs
