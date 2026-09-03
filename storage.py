import sqlite3
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Set
from fetchers.base import JobItem
from config import DB_PATH, REPORTS_DIR

class StorageManager:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        """Create tables if they don't exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS gigs (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    company TEXT,
                    source TEXT,
                    url TEXT UNIQUE,
                    description TEXT,
                    budget TEXT,
                    published_at TEXT,
                    location TEXT,
                    match_score INTEGER DEFAULT 0,
                    fit_verdict TEXT,
                    why_it_fits TEXT,
                    gaps_or_notes TEXT,
                    proposal_hook TEXT,
                    first_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'new'
                )
            """)
            conn.commit()

    def get_existing_ids(self) -> Set[str]:
        """Fetch all previously discovered job IDs."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM gigs")
            rows = cursor.fetchall()
            return {row[0] for row in rows}

    def filter_unseen(self, jobs: List[JobItem], force_rescan: bool = False) -> List[JobItem]:
        """Filter out already successfully evaluated jobs."""
        if force_rescan:
            return jobs
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Only skip if the job was previously analyzed with a real AI verdict/pitch
            cursor.execute("SELECT id FROM gigs WHERE proposal_hook != '' OR (fit_verdict != 'Fallback keyword evaluation' AND fit_verdict != 'Scored via Keyword Match (No Gemini Key set)')")
            rows = cursor.fetchall()
            evaluated_ids = {row[0] for row in rows}
            return [j for j in jobs if j.id not in evaluated_ids]

    def save_jobs(self, jobs: List[JobItem]):
        """Save evaluated jobs into SQLite."""
        if not jobs:
            return
        with self._get_connection() as conn:
            cursor = conn.cursor()
            for j in jobs:
                cursor.execute("""
                    INSERT OR REPLACE INTO gigs (
                        id, title, company, source, url, description, budget,
                        published_at, location, match_score, fit_verdict,
                        why_it_fits, gaps_or_notes, proposal_hook, first_seen_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    j.id, j.title, j.company, j.source, j.url, j.description,
                    j.budget_or_salary, j.published_at, j.location, j.match_score,
                    j.fit_verdict, j.why_it_fits, j.gaps_or_notes, j.proposal_hook,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
            conn.commit()

    def generate_daily_digest(self, evaluated_jobs: List[JobItem]) -> Path:
        """Create a Markdown digest file for the day's results."""
        today_str = datetime.now().strftime("%Y-%m-%d")
        digest_file = REPORTS_DIR / f"digest_{today_str}.md"

        # Sort jobs by match_score descending
        sorted_jobs = sorted(evaluated_jobs, key=lambda x: x.match_score, reverse=True)

        high_matches = [j for j in sorted_jobs if j.match_score >= 80]
        medium_matches = [j for j in sorted_jobs if 65 <= j.match_score < 80]
        potential_matches = [j for j in sorted_jobs if 40 <= j.match_score < 65]

        lines = []
        lines.append(f"# 🎯 Computer Vision & AI Data Gig Digest — {today_str}\n")
        lines.append(f"**Total Scanned New Postings**: {len(evaluated_jobs)}  ")
        lines.append(f"**High Matches (>=80%)**: {len(high_matches)} | **Good Matches (65-79%)**: {len(medium_matches)} | **Potential (40-64%)**: {len(potential_matches)}\n")
        lines.append("---\n")

        def write_section(title: str, jobs: List[JobItem]):
            if not jobs:
                return
            lines.append(f"## {title}\n")
            for j in jobs:
                lines.append(f"### [{j.title}]({j.url})")
                lines.append(f"- **Source**: {j.source} | **Company**: {j.company} | **Budget/Salary**: {j.budget_or_salary}")
                lines.append(f"- **Match Score**: `{j.match_score}%` — **Verdict**: {j.fit_verdict}")
                if j.why_it_fits:
                    lines.append(f"- **Why It Fits You**: {j.why_it_fits}")
                if j.gaps_or_notes:
                    lines.append(f"- **Notes / Gaps**: {j.gaps_or_notes}")
                if j.proposal_hook:
                    lines.append("\n**Custom Proposal Pitch Hook:**")
                    lines.append("```text")
                    lines.append(j.proposal_hook.strip())
                    lines.append("```\n")
                lines.append("---\n")

        write_section("⭐ Top Fit Matches (Score >= 80%)", high_matches)
        write_section("🚀 Strong Opportunities (Score 65% - 79%)", medium_matches)
        write_section("📌 Potential / Stretch Gigs (Score 40% - 64%)", potential_matches)

        if not sorted_jobs or (not high_matches and not medium_matches and not potential_matches):
            lines.append("*No jobs meeting the threshold were found today. The agent will scan again on schedule.*\n")

        digest_file.write_text("\n".join(lines), encoding="utf-8")

        # Also update global CSV export
        self._export_csv()
        return digest_file

    def _export_csv(self):
        """Export all saved gigs from SQLite into reports/all_gigs.csv."""
        csv_file = REPORTS_DIR / "all_gigs.csv"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, title, source, company, budget, match_score, fit_verdict, url, first_seen_at
                FROM gigs
                ORDER BY match_score DESC, first_seen_at DESC
            """)
            rows = cursor.fetchall()

        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Title", "Source", "Company", "Budget", "Match Score", "Verdict", "URL", "First Seen"])
            writer.writerows(rows)
