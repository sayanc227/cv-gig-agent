import re
import urllib.parse
import requests
from typing import List
from .base import BaseFetcher, JobItem, clean_html, generate_job_id, canonicalize_url, extract_domain, WorkType
from config import (
    MAX_ITEMS_PER_SOURCE,
    ENABLE_GOOGLE_DISCOVERY,
    ENABLE_LINKEDIN_DISCOVERY,
    ENABLE_WELLFOUND_DISCOVERY,
    ENABLE_GREENHOUSE_DISCOVERY,
    ENABLE_LEVER_DISCOVERY,
    ENABLE_INDEED_DISCOVERY
)

class MetaDiscoveryFetcher(BaseFetcher):
    """
    Google & Search Engine Meta-Discovery Layer (V2).
    Indexes job boards (Greenhouse, Lever, LinkedIn, Wellfound, Indeed)
    and discovers remote CV/AI-data gigs across the public web.
    """
    name = "MetaDiscovery"

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    }

    def _build_queries(self) -> List[tuple]:
        """Build targeted search queries with their corresponding target source label."""
        queries = []

        if ENABLE_GREENHOUSE_DISCOVERY:
            queries.append(('site:boards.greenhouse.io "computer vision" (remote OR contract)', "Greenhouse"))
            queries.append(('site:boards.greenhouse.io "image annotation" remote', "Greenhouse"))

        if ENABLE_LEVER_DISCOVERY:
            queries.append(('site:jobs.lever.co "computer vision" (remote OR contract)', "Lever"))
            queries.append(('site:jobs.lever.co "data annotation" remote', "Lever"))

        if ENABLE_WELLFOUND_DISCOVERY:
            queries.append(('site:wellfound.com/jobs "computer vision"', "Wellfound"))
            queries.append(('site:wellfound.com/jobs "data annotation" remote', "Wellfound"))

        if ENABLE_LINKEDIN_DISCOVERY:
            queries.append(('site:linkedin.com/jobs "computer vision" remote contract', "LinkedIn"))
            queries.append(('site:linkedin.com/jobs "image annotation" remote', "LinkedIn"))

        if ENABLE_INDEED_DISCOVERY:
            queries.append(('site:indeed.com "computer vision" remote contract', "Indeed"))

        if ENABLE_GOOGLE_DISCOVERY:
            queries.append(('"YOLO" freelance (remote OR contract)', "GoogleDiscovery"))
            queries.append(('"computer vision" freelance contract', "GoogleDiscovery"))
            queries.append(('"image annotation" freelance remote', "GoogleDiscovery"))
            queries.append(('"AI data trainer" remote contract', "GoogleDiscovery"))
            queries.append(('"object detection" freelance project', "GoogleDiscovery"))

        return queries

    def _search_ddg_html(self, query: str, max_results: int = 5) -> List[dict]:
        """Fallback search using DuckDuckGo HTML endpoint without external dependencies."""
        results = []
        try:
            url = "https://html.duckduckgo.com/html/"
            data = {"q": query, "b": ""}
            resp = requests.post(url, data=data, headers=self.HEADERS, timeout=8)
            if resp.status_code == 200:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(resp.text, "html.parser")
                for link_elem in soup.select(".result__title a")[:max_results]:
                    href = link_elem.get("href", "")
                    title = link_elem.get_text(separator=" ").strip()
                    # DDG HTML redirects through /l/?uddg=...
                    if "/l/?uddg=" in href:
                        match = re.search(r"uddg=([^&]+)", href)
                        if match:
                            href = urllib.parse.unquote(match.group(1))

                    snippet_elem = link_elem.find_parent(".result").select_one(".result__snippet") if link_elem.find_parent(".result") else None
                    snippet = snippet_elem.get_text(separator=" ").strip() if snippet_elem else ""

                    if href and href.startswith("http"):
                        results.append({"url": href, "title": title, "snippet": snippet})
        except Exception:
            pass
        return results

    def _execute_search(self, query: str, max_results: int = 5) -> List[dict]:
        """Execute search using duckduckgo-search if available, falling back to html scraper."""
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                ddg_res = list(ddgs.text(query, max_results=max_results))
                if ddg_res:
                    return [{"url": r.get("href") or r.get("url", ""), "title": r.get("title", ""), "snippet": r.get("body", "")} for r in ddg_res]
        except Exception:
            pass

        return self._search_ddg_html(query, max_results=max_results)

    def fetch(self) -> List[JobItem]:
        jobs: List[JobItem] = []
        seen_canonical = set()
        queries = self._build_queries()

        for query_str, source_label in queries:
            try:
                results = self._execute_search(query_str, max_results=4)
                for item in results:
                    raw_url = item.get("url", "")
                    clean_u = canonicalize_url(raw_url)
                    if not clean_u or clean_u in seen_canonical:
                        continue
                    seen_canonical.add(clean_u)

                    title = item.get("title", "Untitled Position").strip()
                    snippet = item.get("snippet", "")
                    domain = extract_domain(clean_u)

                    # Work-type heuristic based on source and snippet
                    work_type = WorkType.SHORT_TERM_CONTRACT
                    text_lower = (title + " " + snippet).lower()
                    if "freelance" in text_lower or "gig" in text_lower or "fixed" in text_lower:
                        work_type = WorkType.FREELANCE_GIG
                    elif "annotation" in text_lower or "label" in text_lower:
                        work_type = WorkType.AI_DATA_CONTRACT
                    elif "contract" in text_lower:
                        work_type = WorkType.SHORT_TERM_CONTRACT
                    elif "part-time" in text_lower:
                        work_type = WorkType.PART_TIME_REMOTE
                    else:
                        work_type = WorkType.FULL_TIME_REMOTE

                    # Attempt clean company extraction from title (e.g. "Computer Vision Engineer at ABC")
                    company = source_label
                    if " at " in title:
                        company = title.split(" at ")[-1].split(" - ")[0].split(" | ")[0].strip()
                    elif " - " in title:
                        company = title.split(" - ")[0].strip()

                    job = JobItem(
                        id=generate_job_id(source_label, clean_u, title),
                        title=title,
                        source=source_label,
                        url=clean_u,
                        canonical_url=clean_u,
                        source_domain=domain,
                        description=snippet or f"Remote computer vision / data opportunity indexed from {domain}.",
                        published_at="Recent",
                        company=company,
                        budget_or_salary="Not Specified",
                        location="Remote",
                        discovery_method="meta_search",
                        work_type=work_type
                    )
                    jobs.append(job)
            except Exception as e:
                print(f"[MetaDiscovery] Query error for '{query_str}': {e}")

        return jobs
