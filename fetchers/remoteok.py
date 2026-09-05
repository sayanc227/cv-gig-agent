import requests
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id, canonicalize_url, WorkType
from config import MAX_ITEMS_PER_SOURCE, ENABLE_REMOTEOK

class RemoteOKFetcher(BaseFetcher):
    name = "RemoteOK"

    TAGS = ["ai", "machine-learning", "computer-vision", "data-science"]
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)"
    }

    def fetch(self) -> List[JobItem]:
        if not ENABLE_REMOTEOK:
            return []

        jobs: List[JobItem] = []
        seen_urls = set()

        for tag in self.TAGS:
            url = f"https://remoteok.com/api?tag={tag}"
            try:
                response = requests.get(url, headers=self.HEADERS, timeout=8)
                if response.status_code != 200:
                    continue

                data = response.json()
                items = [x for x in data if isinstance(x, dict) and "position" in x]

                for item in items[:MAX_ITEMS_PER_SOURCE]:
                    raw_url = item.get("apply_url") or item.get("url") or ""
                    if not raw_url:
                        slug = item.get("slug", "")
                        raw_url = f"https://remoteok.com/remote-jobs/{slug}"

                    clean_link = canonicalize_url(raw_url)
                    if not clean_link or clean_link in seen_urls:
                        continue
                    seen_urls.add(clean_link)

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
                    tags_list = [str(t).lower() for t in item.get("tags", [])]

                    work_type = WorkType.FULL_TIME_REMOTE
                    if any(t in tags_list for t in ["contract", "freelance", "part-time"]):
                        work_type = WorkType.SHORT_TERM_CONTRACT
                    elif any(t in tags_list for t in ["annotation", "labeling", "data"]):
                        work_type = WorkType.AI_DATA_CONTRACT

                    job = JobItem(
                        id=generate_job_id(self.name, clean_link, title),
                        title=f"{title} at {company}",
                        source=self.name,
                        source_domain="remoteok.com",
                        url=clean_link,
                        canonical_url=clean_link,
                        description=cleaned_desc[:2500],
                        published_at=date,
                        company=company,
                        budget_or_salary=salary,
                        salary=salary,
                        budget=salary,
                        location=location,
                        discovery_method="public_api",
                        work_type=work_type
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[RemoteOKFetcher] Error fetching tag '{tag}': {e}")

        return jobs
