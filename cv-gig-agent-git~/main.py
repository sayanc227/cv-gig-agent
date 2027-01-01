import sys
import argparse
from datetime import datetime
from typing import List

from fetchers import ALL_FETCHERS, JobItem, WorkType
from storage import StorageManager
from agent import GigAnalysisAgent
from notifier import TelegramNotifier
from config import MIN_MATCH_SCORE_SAVE

def run_pipeline(demo: bool = False, force_rescan: bool = False):
    print("=" * 70, flush=True)
    print(f"🚀 [CV REMOTE & GIG SCOUT V2] Starting run at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
    print("=" * 70, flush=True)

    storage = StorageManager()
    agent = GigAnalysisAgent()
    notifier = TelegramNotifier()

    all_raw_jobs: List[JobItem] = []

    if demo:
        print("[Demo Mode] Generating realistic V2 test opportunities...", flush=True)
        sample_jobs = [
            JobItem(
                id="demo_yolo_fixed_1",
                title="YOLOv11 Defect Detection on Industrial Solar Equipment",
                source="Upwork",
                source_domain="upwork.com",
                url="https://www.upwork.com/freelance-jobs/apply/sample-cv-gig-1?utm_source=feed",
                description="We need a freelance Computer Vision engineer to train a YOLOv11 model on custom factory imagery. You will annotate missing defect classes in CVAT/Label Studio, balance class distribution, fine-tune the model, and deliver benchmarked mAP50-95 metrics.",
                published_at=datetime.now().strftime("%Y-%m-%d"),
                company="GreenEnergy Industrial",
                budget_or_salary="$450 fixed-price",
                budget="$450",
                salary="$450",
                location="Remote",
                work_type=WorkType.FIXED_PRICE_PROJECT,
                discovery_method="demo"
            ),
            JobItem(
                id="demo_annotation_contract_2",
                title="AI Training Data Specialist (Label Studio / Instance Segmentation QA)",
                source="Reddit",
                source_domain="reddit.com",
                url="https://www.reddit.com/r/forhire/sample-annotation-contract?ref=share",
                description="Seeking a remote AI Data Specialist to perform polygon segmentation and label QA in Label Studio. Must handle COCO format conversions, review annotation quality on small and overlapping objects, and ensure high label consistency for our aerial dataset.",
                published_at=datetime.now().strftime("%Y-%m-%d"),
                company="AerialVision AI",
                budget_or_salary="$28/hr",
                budget="$28/hr",
                salary="$28/hr",
                location="Remote",
                work_type=WorkType.AI_DATA_CONTRACT,
                discovery_method="demo"
            ),
            JobItem(
                id="demo_drone_contract_3",
                title="Computer Vision Contractor - Aerial Infrastructure Monitoring",
                source="Greenhouse",
                source_domain="boards.greenhouse.io",
                url="https://boards.greenhouse.io/sample-infra/jobs/12345?gh_src=custom",
                description="Short-term remote contract for a computer vision developer to evaluate detection pipelines on drone and aerial imagery. Experience with transformer detectors (RF-DETR / DETR) or modern YOLO models is required.",
                published_at=datetime.now().strftime("%Y-%m-%d"),
                company="InfraGrid Systems",
                budget_or_salary="$40-$50/hr",
                budget="$45/hr",
                salary="$45/hr",
                location="Remote",
                work_type=WorkType.SHORT_TERM_CONTRACT,
                discovery_method="demo"
            ),
            JobItem(
                id="demo_senior_mlops_4",
                title="Staff MLOps Architect (Kubernetes & C++ CUDA)",
                source="RemoteOK",
                source_domain="remoteok.com",
                url="https://remoteok.com/sample-staff-mlops?ref=remoteok",
                description="Looking for a Staff MLOps Engineer with 8+ years of production experience managing multi-cluster Kubernetes, Terraform, Triton Inference Server, and custom CUDA C++ kernels.",
                published_at=datetime.now().strftime("%Y-%m-%d"),
                company="Enterprise AI Corp",
                budget_or_salary="$180,000/year",
                budget="$180,000",
                salary="$180,000",
                location="Remote",
                work_type=WorkType.FULL_TIME_REMOTE,
                discovery_method="demo"
            )
        ]
        all_raw_jobs.extend(sample_jobs)
    else:
        # Step 1: Run all registered fetchers with STRICT FAILURE ISOLATION
        for FetcherClass in ALL_FETCHERS:
            try:
                fetcher = FetcherClass()
                print(f"[Fetcher] Starting {fetcher.name}...", flush=True)
                fetched = fetcher.fetch()
                print(f"  -> Successfully collected {len(fetched)} postings from {fetcher.name}", flush=True)
                all_raw_jobs.extend(fetched)
            except Exception as e:
                # Failure isolation: one failing source never halts the rest
                print(f"  ⚠️ [Fetcher Error] {FetcherClass.__name__} failed: {e}. Continuing remaining sources...", flush=True)

    print(f"\n[Total Collected] {len(all_raw_jobs)} raw postings across all platforms.", flush=True)

    # Step 2: Canonical Deduplication against SQLite
    unseen_jobs = storage.filter_unseen(all_raw_jobs, force_rescan=force_rescan)
    print(f"[Deduplication] {len(unseen_jobs)} new / unseen postings to evaluate.", flush=True)

    if not unseen_jobs:
        print("[Scan Complete] All discovered postings have already been analyzed. Database is current.", flush=True)
        return

    # Step 3: AI Matching Engine & Application Intelligence
    print(f"\n[Agent Brain] Analyzing {len(unseen_jobs)} opportunities with Gemini Flash...", flush=True)
    evaluated_jobs: List[JobItem] = []
    for idx, job in enumerate(unseen_jobs, 1):
        print(f"  [{idx}/{len(unseen_jobs)}] Evaluating: {job.title[:45]}... ({job.source} | {job.work_type})", flush=True)
        evaluated_job = agent.analyze_job(job)
        apply_flag = f"Apply: {evaluated_job.should_apply}"
        print(f"     => Score: {evaluated_job.match_score}% | {apply_flag} | Confidence: {evaluated_job.delivery_confidence}", flush=True)
        evaluated_jobs.append(evaluated_job)

    # Step 4: Storage, Prioritized Digest & Metrics
    jobs_to_save = [j for j in evaluated_jobs if j.match_score >= MIN_MATCH_SCORE_SAVE]
    storage.save_jobs(jobs_to_save)
    digest_path = storage.generate_daily_digest(evaluated_jobs)
    print(f"\n[Storage] Updated SQLite database and compiled prioritized digest to:", flush=True)
    print(f"  📄 {digest_path}", flush=True)

    # Step 5: Telegram Notifications (Prioritizing High-Win Freelance Gigs)
    if notifier.is_configured():
        print(f"\n[Telegram] Dispatching prioritized alerts to your phone...", flush=True)
        sent = notifier.notify_batch(evaluated_jobs)
        print(f"[Telegram] Successfully delivered {sent} alerts.", flush=True)
    else:
        print("\n[Telegram] Not configured yet. (Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env or GitHub Secrets)", flush=True)

    # Step 6: Print Source Performance Summary
    print("\n" + "=" * 70, flush=True)
    print("📊 SOURCE PERFORMANCE SUMMARY (V2):", flush=True)
    print(storage.get_source_performance_table(), flush=True)
    print("=" * 70, flush=True)
    print("✅ V2 Pipeline run finished successfully!", flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Autonomous CV & AI Data Freelance Opportunity Scout (V2)")
    parser.add_argument("--demo", action="store_true", help="Run with realistic test opportunities")
    parser.add_argument("--force-rescan", action="store_true", help="Force re-evaluation of seen opportunities")
    args = parser.parse_args()

    run_pipeline(demo=args.demo, force_rescan=args.force_rescan)
