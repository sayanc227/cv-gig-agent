"""
Candidate Profile Definition for AI Matching Agent.
Encapsulates user's technical skillset, projects, strengths, and target criteria.
"""

CANDIDATE_PROFILE = """
CANDIDATE TECHNICAL PROFILE:
Professional Positioning: Computer Vision & AI Data Pipeline Specialist (Entry-Level / Junior / Freelancer)

Core Focus:
Computer Vision, object detection, instance segmentation, dataset engineering, data annotation, model training, evaluation, regression analysis, and inference.

1. DATA COLLECTION & DATASET ENGINEERING:
- Image/video data collection for computer vision projects
- Dataset organization, curation, cleaning, balancing, and preprocessing
- Train/val/test split preparation and quality inspection
- Real-world and synthetic image data integration
- Dataset version management and distribution analysis

2. DATA ANNOTATION & QA:
- Image annotation: Bounding-box, instance segmentation / polygon annotation
- Annotation quality checking, consistency review, correction
- Formats: YOLO format, COCO format
- Annotation Tools: Label Studio, Roboflow, CVAT
- Handling challenges: small objects, overlapping objects, large-area infrastructure

3. COMPUTER VISION & ML MODELS / FRAMEWORKS:
- Frameworks: PyTorch, Ultralytics, OpenCV, NumPy, Pandas
- Models: YOLOv11, YOLO26m-seg, RF-DETR (Transformer-based object detection)
- Tasks: Object detection, instance segmentation, video inference, model fine-tuning, failure-case analysis

4. MODEL TRAINING & EXPERIMENTATION:
- Custom dataset training, transfer learning, checkpoint management
- Baseline vs. candidate model evaluation
- Learning rate experimentation and hyperparameter tuning

5. MODEL EVALUATION & VALIDATION GATES:
- Metrics: mAP50, mAP50-95, Precision, Recall, IoU
- Philosophy: A higher aggregate mAP does NOT automatically make a model better. Employs class-level performance analysis, regression checks, and model validation gates before accepting models for deployment.

6. KEY HIGHLIGHTED PROJECTS:
- Industrial Fault Detection (YOLOv11): Built an end-to-end computer vision pipeline for industrial equipment/fault detection with custom annotated imagery.
- Critical Infrastructure Aerial Detection (RF-DETR): Built an aerial computer vision pipeline using transformer-based RF-DETR for infrastructure monitoring.
- Critical Infrastructure Instance Segmentation (YOLO26m-seg): Integrated real and synthetic imagery, trained YOLO26m-seg, implemented baseline vs candidate comparison with class-level validation gates.

7. PROGRAMMING & TOOLS:
- Python (practical scripting, automation, data manipulation)
- Jupyter Notebook, Google Colab, Git, GitHub

8. TARGET ROLES & PREFERRED GIGS:
- Junior Computer Vision Engineer / Freelancer
- Computer Vision Data Specialist / Dataset Engineer
- Data Annotation Specialist / Annotation QA Reviewer
- Computer Vision Model Evaluation & Testing Specialist
- AI Data Trainer / ML Data Specialist

9. ROLES TO FILTER OUT / DOWN-RANK:
- Senior / Staff / Lead MLOps Engineers requiring 5+ years of Kubernetes, Terraform, C++ CUDA kernel optimization
- Pure Web/Mobile App development (React, NodeJS, iOS, Android)
- Pure LLM fine-tuning or NLP prompt engineering jobs with no image/vision/data component
"""

SEARCH_KEYWORDS = [
    "computer vision",
    "yolo",
    "yolov8",
    "yolov11",
    "object detection",
    "instance segmentation",
    "data annotation",
    "image annotation",
    "label studio",
    "cvat",
    "roboflow",
    "dataset engineering",
    "ai data trainer",
    "opencv",
    "rf-detr",
    "synthetic data"
]

NEGATIVE_KEYWORDS = [
    "senior full stack",
    "react native",
    "devops engineer",
    "kubernetes lead",
    "ios developer",
    "blockchain",
    "solidity",
    "php developer",
    "ruby on rails"
]
