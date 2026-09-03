import sys
import argparse
from datetime import datetime
from typing import List

from fetchers import ALL_FETCHERS, JobItem
from storage import StorageManager
from agent import GigAnalysisAgent
from notifier import TelegramNotifier
from config import MIN_MATCH_SCORE_SAVE

def run_pipeline(demo: bool = False):
    print("=" * 65)
    print(f"🚀 [CV GIG SCOUT AGENT] Starting scan at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 65)

    storage = StorageManager()
    agent = GigAnalysisAgent()
    notifier = TelegramNotifier()

    all_raw_jobs: List[JobItem] = []

    if demo:
        print("[Demo Mode] Generating realistic test Computer Vision gigs...")
        sample_jobs = [
            JobItem(
                id="demo_yolo_1",
                title="YOLOv11 Object Detection & Dataset Preparation for Solar Panels",
                source="Upwork",
                url="https://www.upwork.com/freelance-jobs/apply/sample-cv-gig-1",
                description="Looking for a junior computer vision engineer to assist with aerial drone footage of solar panels. Tasks include image annotation in CVAT/Roboflow, fine-tuning YOLOv11 for defect detection, and evaluating mAP metrics across different defect classes.",
                published_at=datetime.now().strftime("%Y-%m-%d"),
                company="GreenEnergy Labs",
                budget_or_salary="$600 fixed-price",
                location="Remote"
            ),
            JobItem(
                id="demo_annotation_2",
                title="Data Annotation Specialist (Label Studio / Polygon Segmentation)",
                source="Reddit",
                url="https://www.reddit.com/r/forhire/sample-annotation-gig",
                description="We need an AI data specialist to review and correct instance segmentation polygon masks in Label Studio for our infrastructure dataset. Must understand COCO/YOLO formats and maintain high annotation consistency.",
                published_at=datetime.now().strftime("%Y-%m-%d"),
                company="InfraVision AI",
                budget_or_salary="$25/hr",
                location="Remote"
            ),
            JobItem(
                id="demo_web_3",
                title="Full Stack React & Ruby on Rails Developer",
                source="RemoteOK",
                url="https://remoteok.com/sample-web-dev",
                description="Build a responsive e-commerce web application using React, TypeScript, and Ruby on Rails. 5+ years experience required with PostgreSQL.",
                published_at=datetime.now().strftime("%Y-%m-%d"),
                company="Shopify Merchant",
                budget_or_salary="$90,000/year",
                location="Remote"
            )
        ]
        all_raw_jobs.extend(sample_jobs)
    else:
        # Step 1: Run all fetchers
        for FetcherClass in ALL_FETCHERS:
            try:
                fetcher = FetcherClass()
                print(f"[Fetcher] Querying {fetcher.name}...")
                fetched = fetcher.fetch()
                print(f"  -> Found {len(fetched)} postings from {fetcher.name}")
                all_raw_jobs.extend(fetched)
            except Exception as e:
                print(f"  -> Error running fetcher {FetcherClass}: {e}")

    print(f"\n[Total Collected] {len(all_raw_jobs)} listings from all sources.")

    # Step 2: Deduplication against database
    unseen_jobs = storage.filter_unseen(all_raw_jobs)
    print(f"[Deduplication] {len(unseen_jobs)} new / unseen postings to evaluate.")

    if not unseen_jobs:
        print("[Scan Complete] No new unseen postings found. Database is up to date.")
        return

    # Step 3: Agentic Evaluation with Gemini Flash
    print(f"\n[Agent Brain] Evaluating {len(unseen_jobs)} jobs against your CV/Data profile...")
    evaluated_jobs: List[JobItem] = []
    for idx, job in enumerate(unseen_jobs, 1):
        print(f"  [{idx}/{len(unseen_jobs)}] Scoring: {job.title[:50]}... ({job.source})", flush=True)
        evaluated_job = agent.analyze_job(job)
        print(f"     => Match: {evaluated_job.match_score}% | {evaluated_job.fit_verdict}", flush=True)
        evaluated_jobs.append(evaluated_job)

    # Step 4: Storage & Digest Generation
    # Filter to save only relevant ones
    jobs_to_save = [j for j in evaluated_jobs if j.match_score >= MIN_MATCH_SCORE_SAVE]
    storage.save_jobs(jobs_to_save)
    digest_path = storage.generate_daily_digest(evaluated_jobs)
    print(f"\n[Storage] Successfully updated database and saved daily report to:")
    print(f"  📄 {digest_path}")

    # Step 5: Telegram Notifications
    if notifier.is_configured():
        print(f"\n[Telegram] Sending notifications for high matches...")
        sent = notifier.notify_batch(evaluated_jobs)
        print(f"[Telegram] Delivered {sent} alerts to your chat.")
    else:
        print("\n[Telegram] Not configured yet. (Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env or GitHub Secrets)")

    print("\n" + "=" * 65)
    print("✅ Pipeline run completed successfully!")
    print("=" * 65)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Autonomous CV & AI Data Freelance Gig Scout")
    parser.add_argument("--demo", action="store_true", help="Run with realistic demo jobs to test scoring & notifications")
    args = parser.parse_args()

    run_pipeline(demo=args.demo)
