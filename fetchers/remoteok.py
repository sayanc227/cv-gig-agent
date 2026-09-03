import requests
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id
from config import MAX_ITEMS_PER_SOURCE

class RemoteOKFetcher(BaseFetcher):
    name = "RemoteOK"

    TAGS = ["ai", "machine-learning", "computer-vision", "data-science"]
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)"
    }

    def fetch(self) -> List[JobItem]:
        jobs: List[JobItem] = []
        seen_urls = set()

        for tag in self.TAGS:
            url = f"https://remoteok.com/api?tag={tag}"
            try:
                response = requests.get(url, headers=self.HEADERS, timeout=12)
                if response.status_code != 200:
                    continue

                data = response.json()
                # First element in RemoteOK API is usually metadata / legal disclaimer
                items = [x for x in data if isinstance(x, dict) and "position" in x]

                for item in items[:MAX_ITEMS_PER_SOURCE]:
                    apply_url = item.get("apply_url") or item.get("url") or ""
                    if not apply_url:
                        slug = item.get("slug", "")
                        apply_url = f"https://remoteok.com/remote-jobs/{slug}"

                    if apply_url in seen_urls:
                        continue
                    seen_urls.add(apply_url)

                    title = item.get("position", "Untitled Position")
                    company = item.get("company", "Remote Company")
                    location = item.get("location", "Remote")
                    raw_desc = item.get("description", "")
                    cleaned_desc = clean_html(raw_desc)
                    salary_min = item.get("salary_min")
                    salary_max = item.get("salary_max")
                    salary = "Not Specified"
                    if salary_min or salary_max:
                        salary = f"${salary_min:,} - ${salary_max:,}" if salary_min and salary_max else f"${salary_min or salary_max:,}"

                    date = item.get("date", "")

                    job = JobItem(
                        id=generate_job_id(self.name, apply_url, title),
                        title=f"{title} at {company}",
                        source=self.name,
                        url=apply_url,
                        description=cleaned_desc[:2500],
                        published_at=date,
                        company=company,
                        budget_or_salary=salary,
                        location=location
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[RemoteOKFetcher] Error fetching tag '{tag}': {e}")

        return jobs
