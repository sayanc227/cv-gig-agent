import json
import re
import requests
from typing import Optional, List, Tuple
from fetchers.base import JobItem, WorkType
from candidate_profile import CANDIDATE_PROFILE
from config import GEMINI_API_KEY, GEMINI_MODEL

class GigAnalysisAgent:
    """
    AI Agent that evaluates job and gig postings against the candidate's Computer Vision
    and AI Data profile using the free Google Gemini API.
    V2: Evaluates Work-Type Fit, Win Probability, Delivery Confidence, and Application Intelligence.
    """

    def __init__(self, api_key: str = GEMINI_API_KEY, model: str = GEMINI_MODEL):
        self.api_key = api_key
        self.model = model
        self._active_model = None
        self._active_version = "v1"
        self._cached_models = None

    def analyze_job(self, job: JobItem) -> JobItem:
        """Evaluate a single job posting and populate V2 analysis fields."""
        if not self.api_key:
            # Fallback heuristic if no API key is provided
            return self._heuristic_analysis(job)

        prompt = f"""
You are an expert technical recruiter and freelance proposal coach for Computer Vision & AI Data Specialists.

PRIMARY OBJECTIVE:
Evaluate this opportunity based on whether the candidate can REALISTICALLY WIN AND DELIVER PAID REMOTE WORK.
Prioritize freelance gigs, fixed-price projects (e.g. $200-$1,000 YOLO/annotation tasks), hourly contracts, and junior remote roles over prestigious but unrealistic senior roles (e.g. 5+ years experience, staff MLOps, lead architects).

---
CANDIDATE PROFILE:
{CANDIDATE_PROFILE}
---

JOB TO EVALUATE:
Title: {job.title}
Source: {job.source} ({job.source_domain})
Initial Work Type: {job.work_type}
Budget / Salary: {job.budget_or_salary}
Location: {job.location}
Description:
{job.description[:2500]}

---
EVALUATION CRITERIA:
1. WORK-TYPE & WIN PROBABILITY:
   - High Priority: FREELANCE_GIG, FIXED_PRICE_PROJECT, HOURLY_FREELANCE, SHORT_TERM_CONTRACT, AI_DATA_CONTRACT.
   - Secondary: PART_TIME_REMOTE, FULL_TIME_REMOTE (Junior).
   - Penalize: 5+ years senior requirements, on-site only, full-stack web, or pure devops.
2. PORTFOLIO MATCHING:
   Connect opportunity ONLY to the matching real portfolio project:
   - Industrial CV / Defect Detection -> "Industrial Tool Fault Detection — YOLOv11"
   - Aerial / Drone / Satellite -> "Drone/Aerial Computer Vision — RF-DETR"
   - Instance Segmentation / Mask Annotation -> "Critical Infrastructure Instance Segmentation — YOLO26m-seg"
   - Dataset / Annotation QA / Formats -> "CVAT, Label Studio, Roboflow Annotation QA & Synthetic Workflows"
   (Do NOT mention irrelevant projects).
3. RULES:
   - NEVER claim senior-level experience or invent client history.
   - Highlight practical delivery, clean dataset formats, and rigorous validation (e.g. class regression checks).

RETURN STRICT VALID JSON ONLY (no markdown formatting, no backticks):
{{
  "match_score": 88,
  "should_apply": "YES",
  "work_type": "FREELANCE_GIG",
  "fit_verdict": "Direct Freelance Match",
  "why_it_fits": "Requires YOLO fine-tuning and dataset annotation in CVAT, directly matching your practical object detection and annotation QA workflow.",
  "biggest_skill_gap": "None significant / requires video frame extraction which is easy in OpenCV.",
  "relevant_portfolio_project": "Industrial Tool Fault Detection — YOLOv11",
  "skills_to_emphasize": "YOLOv11 custom training, CVAT polygon/bbox annotation, class-level mAP50-95 validation",
  "suggested_proposal_angle": "Focus on rapid dataset validation, clean YOLO label formatting, and preventing class regressions.",
  "suggested_opening_message": "Hi! I specialize in Computer Vision and dataset pipelines with hands-on experience training YOLOv11 models on custom annotated imagery...",
  "suggested_deliverable": "A cleaned, validated YOLO-format dataset, trained model weights, and a class-level mAP50-95 evaluation benchmark.",
  "delivery_confidence": "HIGH",
  "estimated_difficulty": "EASY",
  "budget_assessment": "Fair and realistic for project scope"
}}
"""
        try:
            result = self._call_gemini_api(prompt)
            if result:
                job.match_score = int(result.get("match_score", 0))
                job.should_apply = str(result.get("should_apply", "MAYBE")).upper()
                job.work_type = str(result.get("work_type", job.work_type))
                job.fit_verdict = str(result.get("fit_verdict", "Evaluated"))
                job.why_it_fits = str(result.get("why_it_fits", ""))
                job.biggest_skill_gap = str(result.get("biggest_skill_gap", ""))
                job.relevant_portfolio_project = str(result.get("relevant_portfolio_project", ""))
                job.skills_to_emphasize = str(result.get("skills_to_emphasize", ""))
                job.suggested_proposal_angle = str(result.get("suggested_proposal_angle", ""))
                job.suggested_opening_message = str(result.get("suggested_opening_message", ""))
                job.suggested_deliverable = str(result.get("suggested_deliverable", ""))
                job.delivery_confidence = str(result.get("delivery_confidence", "MEDIUM")).upper()
                job.estimated_difficulty = str(result.get("estimated_difficulty", "MODERATE")).upper()
                job.budget_assessment = str(result.get("budget_assessment", "Reasonable"))

                # Maintain legacy field mirrors
                job.proposal_hook = job.suggested_opening_message
                job.gaps_or_notes = job.biggest_skill_gap
                return job
        except Exception as e:
            print(f"[GigAnalysisAgent] Error analyzing '{job.title}': {e}", flush=True)

        return self._heuristic_analysis(job)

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
                response = requests.post(url, headers=headers, json=payload, timeout=20)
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
                    print(f"[Gemini API] ({api_version}/{model_name}) -> status {response.status_code}", flush=True)
            except Exception as ex:
                print(f"[Gemini API] Exception on ({api_version}/{model_name}): {ex}", flush=True)

        return None

    def _heuristic_analysis(self, job: JobItem) -> JobItem:
        """Fallback rule-based evaluation when Gemini API is unavailable or rate-limited."""
        content = (job.title + " " + job.description).lower()
        score = 25

        # CV / Annotation boosts
        if any(w in content for w in ["yolo", "yolov8", "yolov11"]):
            score += 35
            job.relevant_portfolio_project = "Industrial Tool Fault Detection — YOLOv11"
        elif any(w in content for w in ["rf-detr", "drone", "aerial", "satellite"]):
            score += 35
            job.relevant_portfolio_project = "Drone/Aerial Computer Vision — RF-DETR"
        elif any(w in content for w in ["segmentation", "polygon", "yolo26m"]):
            score += 30
            job.relevant_portfolio_project = "Critical Infrastructure Instance Segmentation — YOLO26m-seg"
        elif any(w in content for w in ["annotation", "label studio", "cvat", "roboflow", "dataset"]):
            score += 30
            job.relevant_portfolio_project = "CVAT & Label Studio Annotation QA Workflows"
        elif any(w in content for w in ["computer vision", "object detection", "opencv"]):
            score += 25

        # Work-type prioritization
        if job.work_type in (WorkType.FREELANCE_GIG, WorkType.FIXED_PRICE_PROJECT, WorkType.HOURLY_FREELANCE):
            score += 10
        elif job.work_type == WorkType.AI_DATA_CONTRACT:
            score += 8

        # Penalize senior roles
        if any(w in content for w in ["senior", "lead", "staff", "principal", "5+ years", "8+ years"]):
            score -= 30

        job.match_score = max(10, min(score, 95))
        job.should_apply = "YES" if job.match_score >= 65 else ("MAYBE" if job.match_score >= 45 else "NO")
        job.fit_verdict = f"Heuristic Match ({job.should_apply})"
        job.why_it_fits = "Matched target computer vision, YOLO, or dataset annotation criteria."
        job.skills_to_emphasize = "Python, OpenCV, YOLO, Annotation QA, Dataset Curation"
        job.delivery_confidence = "HIGH" if job.match_score >= 75 else "MEDIUM"
        job.estimated_difficulty = "MODERATE"
        job.proposal_hook = "Hi! I specialize in Computer Vision and dataset engineering with hands-on experience in custom YOLO models and annotation workflows."
        job.suggested_opening_message = job.proposal_hook
        job.suggested_deliverable = "Trained detection model / clean annotated dataset with verified mAP metrics."
        return job
