import re
import hashlib
from dataclasses import dataclass
from typing import Optional, List
from bs4 import BeautifulSoup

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

    # AI evaluation fields (populated after agent analysis)
    match_score: int = 0
    fit_verdict: str = "Pending"
    why_it_fits: str = ""
    gaps_or_notes: str = ""
    proposal_hook: str = ""

def clean_html(raw_html: str) -> str:
    """Strip HTML tags and normalize whitespace."""
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html, "html.parser")
    text = soup.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text

def generate_job_id(source: str, url: str, title: str) -> str:
    """Generate a reproducible unique ID for deduplication."""
    unique_string = f"{source}:{url or title}"
    return hashlib.sha256(unique_string.encode("utf-8")).hexdigest()[:16]

class BaseFetcher:
    """Base interface for all job/gig source fetchers."""
    name: str = "Base"

    def fetch(self) -> List[JobItem]:
        raise NotImplementedError("Subclasses must implement fetch()")
