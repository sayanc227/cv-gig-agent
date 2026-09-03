import requests
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id
from config import MAX_ITEMS_PER_SOURCE

class JobicyFetcher(BaseFetcher):
    name = "Jobicy"

    TAGS = ["data-science", "artificial-intelligence", "python"]
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }

    def fetch(self) -> List[JobItem]:
        jobs: List[JobItem] = []
        seen_urls = set()

        for tag in self.TAGS:
            url = f"https://jobicy.com/api/v2/remote-jobs?count=20&tag={tag}"
            try:
                response = requests.get(url, headers=self.HEADERS, timeout=12)
                if response.status_code != 200:
                    continue

                data = response.json()
                items = data.get("jobs", [])

                for item in items[:MAX_ITEMS_PER_SOURCE]:
                    apply_url = item.get("url", "")
                    if not apply_url or apply_url in seen_urls:
                        continue
                    seen_urls.add(apply_url)

                    title = item.get("jobTitle", "Untitled")
                    company = item.get("companyName", "Company")
                    raw_desc = item.get("jobDescription", "")
                    cleaned_desc = clean_html(raw_desc)
                    salary = item.get("annualSalaryMin", "")
                    salary_max = item.get("annualSalaryMax", "")
                    salary_str = "Not Specified"
                    if salary or salary_max:
                        salary_str = f"${salary} - ${salary_max}" if salary and salary_max else f"${salary or salary_max}"

                    date = item.get("pubDate", "")
                    location = item.get("jobGeo", "Remote")

                    job = JobItem(
                        id=generate_job_id(self.name, apply_url, title),
                        title=f"{title} at {company}",
                        source=self.name,
                        url=apply_url,
                        description=cleaned_desc[:2500],
                        published_at=date,
                        company=company,
                        budget_or_salary=salary_str,
                        location=location
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[JobicyFetcher] Error fetching tag '{tag}': {e}")

        return jobs
