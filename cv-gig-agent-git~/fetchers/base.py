import re
import hashlib
import urllib.parse
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from bs4 import BeautifulSoup

class WorkType:
    FREELANCE_GIG = "FREELANCE_GIG"
    FIXED_PRICE_PROJECT = "FIXED_PRICE_PROJECT"
    HOURLY_FREELANCE = "HOURLY_FREELANCE"
    SHORT_TERM_CONTRACT = "SHORT_TERM_CONTRACT"
    PART_TIME_REMOTE = "PART_TIME_REMOTE"
    AI_DATA_CONTRACT = "AI_DATA_CONTRACT"
    FULL_TIME_REMOTE = "FULL_TIME_REMOTE"
    INTERNSHIP = "INTERNSHIP"
    OTHER = "OTHER"

TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "ref", "source", "fbclid", "gclid", "gh_src", "subid", "sid", "sp_source",
    "trk", "trkinfo", "original_referer", "trackingid", "sc_cid", "midToken"
}

def canonicalize_url(raw_url: str) -> str:
    """Normalize and clean URL by stripping tracking parameters, fragments, and trailing slashes."""
    if not raw_url:
        return ""
    try:
        parsed = urllib.parse.urlparse(raw_url.strip())
        netloc = parsed.netloc.lower()
        if netloc.startswith("www."):
            netloc = netloc[4:]

        # Filter out tracking query parameters
        query_pairs = urllib.parse.parse_qsl(parsed.query, keep_blank_values=False)
        cleaned_query = [
            (k, v) for k, v in query_pairs if k.lower() not in TRACKING_PARAMS
        ]
        new_query = urllib.parse.urlencode(sorted(cleaned_query))

        path = parsed.path.rstrip("/")
        if not path and not new_query:
            path = "/"

        cleaned = urllib.parse.urlunparse((
            parsed.scheme.lower() or "https",
            netloc,
            path,
            "",
            new_query,
            ""  # Strip fragment
        ))
        return cleaned
    except Exception:
        return raw_url.split("#")[0].split("?")[0].strip()

def extract_domain(url: str) -> str:
    """Extract clean domain name from URL."""
    try:
        parsed = urllib.parse.urlparse(url)
        netloc = parsed.netloc.lower()
        if netloc.startswith("www."):
            netloc = netloc[4:]
        return netloc or "unknown"
    except Exception:
        return "unknown"

def clean_html(raw_html: str) -> str:
    """Strip HTML tags and normalize whitespace."""
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html, "html.parser")
    text = soup.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text

def generate_job_id(source: str, url: str, title: str) -> str:
    """Generate a reproducible unique ID for deduplication using canonical URL."""
    clean_u = canonicalize_url(url)
    unique_string = f"{source}:{clean_u or title.lower().strip()}"
    return hashlib.sha256(unique_string.encode("utf-8")).hexdigest()[:16]

@dataclass
class JobItem:
    id: str
    title: str
    source: str
    url: str
    description: str
    published_at: str
    company: str = "Unknown / Client"
    budget_or_salary: str = "Not Specified"
    location: str = "Remote"

    # Normalized V2 fields
    canonical_url: str = ""
    source_domain: str = ""
    salary: str = ""
    budget: str = ""
    contract_type: str = "Contract / Freelance"
    discovered_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    discovery_method: str = "direct_feed"
    description_quality: str = "HIGH"
    work_type: str = WorkType.OTHER

    # AI Evaluation & Application Intelligence (V2)
    match_score: int = 0
    should_apply: str = "MAYBE"  # YES, MAYBE, NO
    fit_verdict: str = "Pending"
    why_it_fits: str = ""
    biggest_skill_gap: str = ""
    relevant_portfolio_project: str = ""
    skills_to_emphasize: str = ""
    suggested_proposal_angle: str = ""
    suggested_opening_message: str = ""
    suggested_deliverable: str = ""
    delivery_confidence: str = "MEDIUM"  # HIGH, MEDIUM, LOW
    estimated_difficulty: str = "MODERATE"  # EASY, MODERATE, HARD
    budget_assessment: str = "Reasonable"

    # Legacy compatibility fields
    gaps_or_notes: str = ""
    proposal_hook: str = ""

    def __post_init__(self):
        if not self.canonical_url:
            self.canonical_url = canonicalize_url(self.url)
        if not self.source_domain:
            self.source_domain = extract_domain(self.canonical_url or self.url)
        if not self.salary and self.budget_or_salary:
            self.salary = self.budget_or_salary
        if not self.budget and self.budget_or_salary:
            self.budget = self.budget_or_salary
        if not self.proposal_hook and self.suggested_opening_message:
            self.proposal_hook = self.suggested_opening_message
        if not self.gaps_or_notes and self.biggest_skill_gap:
            self.gaps_or_notes = self.biggest_skill_gap

class BaseFetcher:
    """Base interface for all job/gig source fetchers."""
    name: str = "Base"

    def fetch(self) -> List[JobItem]:
        raise NotImplementedError("Subclasses must implement fetch()")
