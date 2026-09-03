import json
import re
import requests
from typing import Optional, List, Tuple
from fetchers.base import JobItem
from candidate_profile import CANDIDATE_PROFILE
from config import GEMINI_API_KEY, GEMINI_MODEL

class GigAnalysisAgent:
    """
    AI Agent that evaluates job postings against the candidate's Computer Vision
    and AI Data profile using the free Google Gemini Flash API.
    """

    def __init__(self, api_key: str = GEMINI_API_KEY, model: str = GEMINI_MODEL):
        self.api_key = api_key
        self.model = model
        self._active_model = None
        self._active_version = "v1"
        self._cached_models = None

    def analyze_job(self, job: JobItem) -> JobItem:
        """Evaluate a single job posting and populate analysis fields."""
        if not self.api_key:
            # If no API key provided yet, provide fallback heuristic scoring
            job.match_score = self._heuristic_score(job)
            job.fit_verdict = "Scored via Keyword Match (No Gemini Key set)"
            job.why_it_fits = "Matched key computer vision & data terms."
            return job

        prompt = f"""
You are an expert technical recruiter and freelance proposal coach for Computer Vision & AI Data Specialists.

EVALUATE THIS JOB POSTING AGAINST THE CANDIDATE'S PROFILE:

---
{CANDIDATE_PROFILE}
---

JOB DETAILS:
Title: {job.title}
Source: {job.source}
Budget / Salary: {job.budget_or_salary}
Location: {job.location}
Description:
{job.description[:2000]}

---
TASK:
1. Determine how well this job fits the candidate (0 to 100).
   - Rate 80-100: Direct match with Computer Vision, YOLO, RF-DETR, Object Detection, Instance Segmentation, Data Annotation, Dataset Engineering, Label Studio, CVAT, Roboflow, Model Evaluation/QA, Entry/Junior/Freelance friendly.
   - Rate 60-79: Good adjacent match (General Python ML, AI data curation, image processing, general data labeling/QA).
   - Rate 40-59: Potential stretch (Requires some additional tech like C++, Docker, or generic AI).
   - Rate 0-39: Irrelevant (Web development, React/Node, DevOps/Kubernetes Lead, Sales, purely LLM/NLP with no vision/data).
2. If match_score >= 60, generate a high-converting, personalized 2-3 paragraph Proposal Hook for the client that specifically references the candidate's real experience (e.g. YOLOv11 industrial inspection, RF-DETR aerial detection, YOLO26m-seg instance segmentation with class-level regression gating, Label Studio/CVAT annotation QA).
3. Return STRICT VALID JSON only with no markdown wrapping or backticks.

JSON FORMAT:
{{
  "match_score": 85,
  "fit_verdict": "Direct Match",
  "why_it_fits": "Brief 1-2 sentence explanation of why this matches candidate's exact CV/data skills.",
  "gaps_or_notes": "Any potential missing requirement or client warning.",
  "proposal_hook": "Ready-to-use proposal application pitch tailored to this gig."
}}
"""
        try:
            result = self._call_gemini_api(prompt)
            if result:
                job.match_score = int(result.get("match_score", 0))
                job.fit_verdict = result.get("fit_verdict", "Evaluated")
                job.why_it_fits = result.get("why_it_fits", "")
                job.gaps_or_notes = result.get("gaps_or_notes", "")
                job.proposal_hook = result.get("proposal_hook", "")
        except Exception as e:
            print(f"[GigAnalysisAgent] Error analyzing '{job.title}': {e}")
            job.match_score = self._heuristic_score(job)
            job.fit_verdict = "Fallback keyword evaluation"

        return job

    def _discover_available_models(self) -> List[Tuple[str, str]]:
        """
        Dynamically query Google AI Studio once to see which models and endpoints
        are active and authorized for this specific API key.
        """
        if self._cached_models is not None:
            return self._cached_models

        priority_names = [
            self.model,
            "gemini-3.8-flash",
            "gemini-3.5-flash",
            "gemini-3.1-flash-lite",
            "gemini-2.5-pro",
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-1.5-flash",
        ]

        discovered_pairs = []

        # Try both v1 and v1beta to discover authorized models
        for api_version in ["v1", "v1beta"]:
            list_url = f"https://generativelanguage.googleapis.com/{api_version}/models?key={self.api_key}"
            try:
                resp = requests.get(list_url, timeout=6)
                if resp.status_code == 200:
                    models_data = resp.json().get("models", [])
                    for m in models_data:
                        methods = m.get("supportedGenerationMethods", [])
                        if "generateContent" in methods:
                            clean_name = m.get("name", "").replace("models/", "")
                            if clean_name:
                                discovered_pairs.append((api_version, clean_name))
            except Exception:
                pass

        # Sort discovered pairs according to priority
        def sort_key(pair):
            ver, name = pair
            lower = name.lower()
            for idx, p in enumerate(priority_names):
                if p and p.lower() in lower:
                    return idx
            if "flash" in lower:
                return 50
            return 100

        discovered_pairs = sorted(discovered_pairs, key=sort_key)

        # Fallback list if discovery request was blocked or empty
        fallback_pairs = [
            ("v1", "gemini-3.8-flash"),
            ("v1", "gemini-3.5-flash"),
            ("v1", "gemini-3.1-flash-lite"),
            ("v1beta", "gemini-3.8-flash"),
            ("v1beta", "gemini-3.5-flash"),
            ("v1beta", "gemini-2.5-pro"),
            ("v1", "gemini-2.5-pro"),
        ]

        combined = list(dict.fromkeys(discovered_pairs + fallback_pairs))
        self._cached_models = combined
        print(f"[Gemini Agent] Discovered {len(discovered_pairs)} authorized models. Priority candidate: {combined[0] if combined else 'None'}", flush=True)
        return self._cached_models

    def _call_gemini_api(self, prompt: str) -> Optional[dict]:
        """Call Gemini API with dynamic model discovery and auto-recovery."""
        payload = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json"
            }
        }
        headers = {"Content-Type": "application/json"}

        # If we already found a verified working model in this run, use it first
        candidates_to_try = []
        if self._active_model:
            candidates_to_try.append((self._active_version, self._active_model))

        for pair in self._discover_available_models():
            if pair not in candidates_to_try:
                candidates_to_try.append(pair)

        for api_version, model_name in candidates_to_try:
            url = f"https://generativelanguage.googleapis.com/{api_version}/models/{model_name}:generateContent?key={self.api_key}"
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=25)
                if response.status_code == 200:
                    data = response.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        text_content = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                        clean_json = re.sub(r"^```json\s*", "", text_content.strip())
                        clean_json = re.sub(r"\s*```$", "", clean_json).strip()
                        # Cache the working model and version
                        self._active_model = model_name
                        self._active_version = api_version
                        return json.loads(clean_json)
                else:
                    # Print brief notice and continue to next candidate
                    print(f"[Gemini API] ({api_version}/{model_name}) -> status {response.status_code}")
            except Exception as ex:
                print(f"[Gemini API] Exception on ({api_version}/{model_name}): {ex}")

        return None

    def _heuristic_score(self, job: JobItem) -> int:
        """Fast keyword fallback if API is unavailable."""
        content = (job.title + " " + job.description).lower()
        score = 20
        cv_keywords = ["computer vision", "yolo", "annotation", "label studio", "cvat", "roboflow", "object detection", "instance segmentation", "dataset"]
        for kw in cv_keywords:
            if kw in content:
                score += 15
        return min(score, 90)
