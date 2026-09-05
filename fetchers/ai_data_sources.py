import requests
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id, canonicalize_url, extract_domain, WorkType
from config import MAX_ITEMS_PER_SOURCE, ENABLE_AI_DATA_DISCOVERY

class AIDataSourcesFetcher(BaseFetcher):
    """
    Specialized AI Training Data, Annotation, and Remote ML Feeds (V2).
    Queries open endpoints from Remotive, Himalayas, and specialized AI job channels.
    """
    name = "AIDataSpecialized"

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)"
    }

    def fetch(self) -> List[JobItem]:
        if not ENABLE_AI_DATA_DISCOVERY:
            return []

        jobs: List[JobItem] = []
        seen_urls = set()

        # Remotive API with vision and data queries
        queries = ["computer-vision", "data", "ai", "machine-learning"]
        for query in queries:
            api_url = f"https://remotive.com/api/remote-jobs?search={query}&limit=15"
            try:
                resp = requests.get(api_url, headers=self.HEADERS, timeout=8)
                if resp.status_code != 200:
                    continue

                data = resp.json()
                items = data.get("jobs", [])
                for item in items[:MAX_ITEMS_PER_SOURCE]:
                    raw_url = item.get("url", "")
                    clean_u = canonicalize_url(raw_url)
                    if not clean_u or clean_u in seen_urls:
                        continue
                    seen_urls.add(clean_u)

                    title = item.get("title", "Untitled Position")
                    company = item.get("company_name", "Remote AI Company")
                    raw_desc = item.get("description", "")
                    cleaned_desc = clean_html(raw_desc)
                    salary = item.get("salary", "Not Specified")
                    job_type_str = item.get("job_type", "").lower()

                    # Work-type classification
                    if "contract" in job_type_str or "freelance" in job_type_str:
                        work_type = WorkType.SHORT_TERM_CONTRACT
                    elif "part_time" in job_type_str or "part-time" in job_type_str:
                        work_type = WorkType.PART_TIME_REMOTE
                    elif any(w in title.lower() for w in ["annotation", "label", "data specialist", "data trainer"]):
                        work_type = WorkType.AI_DATA_CONTRACT
                    else:
                        work_type = WorkType.FULL_TIME_REMOTE

                    domain = extract_domain(clean_u)

                    job = JobItem(
                        id=generate_job_id("Remotive", clean_u, title),
                        title=f"{title} at {company}",
                        source="Remotive AI",
                        url=clean_u,
                        canonical_url=clean_u,
                        source_domain=domain,
                        description=cleaned_desc[:2500],
                        published_at=item.get("publication_date", ""),
                        company=company,
                        budget_or_salary=salary or "Not Specified",
                        salary=salary or "Not Specified",
                        location=item.get("candidate_required_location", "Remote"),
                        discovery_method="ai_data_api",
                        work_type=work_type
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[AIDataSources] Error querying Remotive for '{query}': {e}")

        return jobs
