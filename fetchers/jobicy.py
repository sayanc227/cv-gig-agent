import requests
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id, canonicalize_url, WorkType
from config import MAX_ITEMS_PER_SOURCE, ENABLE_JOBICY

class JobicyFetcher(BaseFetcher):
    name = "Jobicy"

    TAGS = ["data-science", "artificial-intelligence", "python"]
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }

    def fetch(self) -> List[JobItem]:
        if not ENABLE_JOBICY:
            return []

        jobs: List[JobItem] = []
        seen_urls = set()

        for tag in self.TAGS:
            url = f"https://jobicy.com/api/v2/remote-jobs?count=20&tag={tag}"
            try:
                response = requests.get(url, headers=self.HEADERS, timeout=8)
                if response.status_code != 200:
                    continue

                data = response.json()
                items = data.get("jobs", [])

                for item in items[:MAX_ITEMS_PER_SOURCE]:
                    raw_url = item.get("url", "")
                    clean_link = canonicalize_url(raw_url)
                    if not clean_link or clean_link in seen_urls:
                        continue
                    seen_urls.add(clean_link)

                    title = item.get("jobTitle", "Untitled")
                    company = item.get("companyName", "Company")
                    raw_desc = item.get("jobDescription", "")
                    cleaned_desc = clean_html(raw_desc)
                    salary = item.get("annualSalaryMin", "")
                    salary_max = item.get("annualSalaryMax", "")
                    salary_str = "Not Specified"
                    if salary or salary_max:
                        salary_str = f"${salary} - ${salary_max}" if salary and salary_max else f"${salary or salary_max}"

                    job_type = item.get("jobType", "").lower()
                    work_type = WorkType.FULL_TIME_REMOTE
                    if "contract" in job_type or "freelance" in job_type:
                        work_type = WorkType.SHORT_TERM_CONTRACT
                    elif "part-time" in job_type:
                        work_type = WorkType.PART_TIME_REMOTE
                    elif any(w in title.lower() for w in ["annotation", "label", "data trainer"]):
                        work_type = WorkType.AI_DATA_CONTRACT

                    date = item.get("pubDate", "")
                    location = item.get("jobGeo", "Remote")

                    job = JobItem(
                        id=generate_job_id(self.name, clean_link, title),
                        title=f"{title} at {company}",
                        source=self.name,
                        source_domain="jobicy.com",
                        url=clean_link,
                        canonical_url=clean_link,
                        description=cleaned_desc[:2500],
                        published_at=date,
                        company=company,
                        budget_or_salary=salary_str,
                        salary=salary_str,
                        budget=salary_str,
                        location=location,
                        discovery_method="public_api",
                        work_type=work_type
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[JobicyFetcher] Error fetching tag '{tag}': {e}")

        return jobs
