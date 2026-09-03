import json
import re
import requests
from typing import Optional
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

    def _call_gemini_api(self, prompt: str) -> Optional[dict]:
        """Call Gemini REST API with automatic model fallback."""
        candidate_models = [self.model, "gemini-1.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"]
        # Remove duplicates preserving order
        unique_models = list(dict.fromkeys(m for m in candidate_models if m))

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

        for model_name in unique_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.api_key}"
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=25)
                if response.status_code == 200:
                    data = response.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        text_content = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                        clean_json = re.sub(r"^```json\s*", "", text_content.strip())
                        clean_json = re.sub(r"\s*```$", "", clean_json).strip()
                        return json.loads(clean_json)
                else:
                    print(f"[Gemini API] Model '{model_name}' returned status {response.status_code}: {response.text[:120]}")
            except Exception as ex:
                print(f"[Gemini API] Exception querying '{model_name}': {ex}")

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
