"""
Candidate Profile Definition for AI Matching Engine (V2).
Encapsulates candidate positioning, strict delivery boundaries, the 4 real portfolio projects,
and work-type prioritization for realistic paid remote work.
"""

CANDIDATE_PROFILE = """
CANDIDATE TECHNICAL PROFILE & POSITIONING (V2):

PRIMARY POSITIONING:
1. Junior Computer Vision / ML Engineer
2. Computer Vision Data / Dataset Specialist
3. AI Training Data Specialist
4. Computer Vision Annotation / QA Specialist

PRIMARY GOAL:
Paid remote work that I can realistically win and deliver right now.
Priority Order:
1. Freelance gigs (e.g. Upwork, direct clients, Reddit)
2. Fixed-price computer vision & dataset projects (e.g. $200-$1,000 YOLO/annotation tasks)
3. Hourly freelance CV / ML / data work
4. Short-term remote contracts
5. Part-time remote technical work
6. AI training-data / annotation / evaluation contracts
7. Remote junior Computer Vision / ML jobs
8. Full-time remote junior jobs
9. Internships / apprenticeships
10. Stretch opportunities

CORE TECHNICAL SKILLS:
- Languages & Frameworks: Python, PyTorch, Ultralytics, OpenCV, NumPy, Pandas
- Models & Architectures: YOLOv11, YOLO26m-seg, RF-DETR (Transformer-based Object Detection)
- Tasks: Object Detection, Instance Segmentation, Image Processing, Video Processing, Inference Pipelines, Failure-case analysis

DATA & ANNOTATION SPECIALIZATION:
- Tools: CVAT, Label Studio, Roboflow
- Workflows: Image labeling, Bounding-box, Polygon annotation, Instance segmentation
- Formats: YOLO dataset format, COCO dataset format
- Engineering: Dataset curation, cleaning, balancing, train/val/test splits, annotation quality control & QA, class taxonomy design
- Real + Synthetic: Integrating real and synthetic imagery, handling class imbalances, small and overlapping object challenges

ML VALIDATION & REGRESSION ANALYSIS:
- Metrics: mAP50, mAP50-95, Precision, Recall, IoU, per-class performance breakdowns
- Philosophy: Understands that higher aggregate mAP does NOT automatically mean a model is deployment-ready. Enforces class-level validation gates, regression detection, and baseline vs candidate comparison.

REAL PORTFOLIO PROJECTS (EXACT EVIDENCE TO REFERENCE):
1. Industrial Tool Fault Detection — YOLOv11:
   End-to-end computer vision pipeline for industrial equipment inspection and fault detection with custom annotated imagery.
2. Critical Infrastructure Instance Segmentation — YOLO26m-seg:
   Aerial critical-infrastructure segmentation pipeline integrating real and synthetic imagery, trained with baseline vs candidate comparison and class-level validation gates.
3. Drone/Aerial Computer Vision — RF-DETR:
   Aerial computer vision pipeline utilizing modern transformer-based RF-DETR for infrastructure monitoring, detection, and inference visualization.
4. Synthetic + Real-World Training Data Workflows:
   Dataset distribution balancing, annotation consistency review, resolving class taxonomy ambiguity, and synthetic data integration for model robustness.

STRICT CANDIDATE RULES:
- NEVER claim senior-level professional experience (e.g. 5+ years, Lead, Staff, Principal).
- NEVER invent client experience or fake company tenures.
- ALWAYS highlight practical project evidence, verifiable metrics, and realistic delivery capability.

OPPORTUNITY CATEGORIES TO WIN:
A. COMPUTER VISION GIGS: YOLO fine-tuning, object detection, instance segmentation, OpenCV scripting, visual inspection, defect detection, video frame processing.
B. DATA / ANNOTATION GIGS: Bounding-box/polygon labeling, Label Studio/CVAT/Roboflow project setup, dataset cleaning, COCO/YOLO conversions, training data QA.
C. AI DATA & MODEL EVALUATION: AI data trainer, AI/ML data specialist, model evaluator, RLHF human feedback for vision/multimodal data.
D. AERIAL / DRONE: UAV, drone, satellite imagery, geospatial AI, aerial object detection and segmentation.
E. INDUSTRIAL COMPUTER VISION: Manufacturing visual inspection, machine vision, fault detection pipelines.
F. GENERAL REMOTE TECHNICAL WORK: Python automation for image/video assets, ML data processing scripts.

DOWN-RANK / REJECT (LOW FIT):
- Senior / Staff / Principal MLOps roles requiring 5+ years of Kubernetes, Terraform, C++ CUDA kernel optimization
- Pure Web/Mobile App development (React, Node, iOS, Android, PHP)
- Pure text-only LLM prompt engineering with no vision, image, or dataset component
- Enterprise positions demanding on-site presence or 7+ years corporate track record
"""

# Search Queries (Used across RSS, APIs, and Google Meta-Discovery)
SEARCH_QUERIES = [
    # Gigs & Fixed Price Projects
    'yolo freelance',
    'yolo remote',
    'computer vision freelance',
    'computer vision contract',
    'image annotation freelance',
    'image annotation remote',
    'data annotation freelance',
    'label studio remote',
    'cvat remote',
    'roboflow remote',
    'dataset cleaning remote',
    'object detection freelance',
    'instance segmentation project',
    'ai data trainer remote',
    'ai data specialist remote',
    'opencv freelance',
    'industrial inspection computer vision',
    'drone imagery machine learning',
    'aerial computer vision',
    'synthetic data computer vision'
]

# Targeted Google / Search Engine Dorks for Meta-Discovery
META_DISCOVERY_DORKS = [
    'site:boards.greenhouse.io "computer vision" (remote OR freelance OR contract)',
    'site:boards.greenhouse.io "data annotation" remote',
    'site:jobs.lever.co "computer vision" (remote OR contract)',
    'site:jobs.lever.co "image annotation" remote',
    'site:wellfound.com/jobs "computer vision"',
    'site:wellfound.com/jobs "machine learning" remote',
    'site:linkedin.com/jobs "computer vision" remote contract',
    'site:linkedin.com/jobs "image annotation" remote',
    'site:indeed.com "computer vision" remote contract'
]
