import urllib.parse
import feedparser
import requests
import re
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id
from config import MAX_ITEMS_PER_SOURCE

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
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }

    def fetch(self) -> List[JobItem]:
        jobs: List[JobItem] = []
        seen_urls = set()

        for query in self.QUERIES:
            encoded_query = urllib.parse.quote(query)
            rss_url = f"https://www.upwork.com/ab/feed/jobs/rss?q={encoded_query}&sort=recency"

            try:
                response = requests.get(rss_url, headers=self.HEADERS, timeout=12)
                if response.status_code != 200:
                    continue

                feed = feedparser.parse(response.content)
                for entry in feed.entries[:MAX_ITEMS_PER_SOURCE]:
                    link = entry.get("link", "").split("?")[0] # Clean tracking params
                    if not link or link in seen_urls:
                        continue
                    seen_urls.add(link)

                    raw_desc = entry.get("summary", "")
                    cleaned_desc = clean_html(raw_desc)

                    # Extract Budget if mentioned in Upwork format
                    budget = "Not Specified"
                    budget_match = re.search(r"Budget\s*:\s*(\$[\d,]+)", cleaned_desc, re.IGNORECASE)
                    hourly_match = re.search(r"Hourly Range\s*:\s*(\$[\d\.\-]+(?:\s*-\s*\$[\d\.\-]+)?)", cleaned_desc, re.IGNORECASE)
                    if budget_match:
                        budget = budget_match.group(1)
                    elif hourly_match:
                        budget = f"Hourly: {hourly_match.group(1)}"

                    title = entry.get("title", "Untitled Gig").replace(" - Upwork", "").strip()
                    published = entry.get("published", "")

                    job = JobItem(
                        id=generate_job_id(self.name, link, title),
                        title=title,
                        source=self.name,
                        url=link,
                        description=cleaned_desc[:2500], # Keep prompt compact
                        published_at=published,
                        company="Upwork Client",
                        budget_or_salary=budget,
                        location="Remote / Worldwide"
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[UpworkRSSFetcher] Error fetching query '{query}': {e}")

        return jobs
