import sqlite3
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Set
from fetchers.base import JobItem, WorkType
from config import DB_PATH, REPORTS_DIR

class StorageManager:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        """Create tables if they don't exist and run non-destructive migrations."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS gigs (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    company TEXT,
                    source TEXT,
                    source_domain TEXT,
                    url TEXT,
                    canonical_url TEXT,
                    description TEXT,
                    budget TEXT,
                    salary TEXT,
                    work_type TEXT,
                    contract_type TEXT,
                    location TEXT,
                    published_at TEXT,
                    discovered_at TEXT,
                    discovery_method TEXT,
                    match_score INTEGER DEFAULT 0,
                    should_apply TEXT DEFAULT 'MAYBE',
                    fit_verdict TEXT,
                    why_it_fits TEXT,
                    biggest_skill_gap TEXT,
                    relevant_portfolio_project TEXT,
                    skills_to_emphasize TEXT,
                    suggested_proposal_angle TEXT,
                    suggested_opening_message TEXT,
                    suggested_deliverable TEXT,
                    delivery_confidence TEXT,
                    estimated_difficulty TEXT,
                    budget_assessment TEXT,
                    proposal_hook TEXT,
                    gaps_or_notes TEXT,
                    first_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'new'
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS source_metrics (
                    source TEXT PRIMARY KEY,
                    found_count INTEGER DEFAULT 0,
                    relevant_count INTEGER DEFAULT 0,
                    strong_count INTEGER DEFAULT 0,
                    applied_count INTEGER DEFAULT 0,
                    reply_count INTEGER DEFAULT 0,
                    won_count INTEGER DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

            # Non-destructive column additions for existing databases
            existing_cols = {col[1] for col in cursor.execute("PRAGMA table_info(gigs)").fetchall()}
            desired_cols = {
                "source_domain": "TEXT",
                "canonical_url": "TEXT",
                "salary": "TEXT",
                "work_type": "TEXT",
                "contract_type": "TEXT",
                "discovered_at": "TEXT",
                "discovery_method": "TEXT",
                "should_apply": "TEXT DEFAULT 'MAYBE'",
                "biggest_skill_gap": "TEXT",
                "relevant_portfolio_project": "TEXT",
                "skills_to_emphasize": "TEXT",
                "suggested_proposal_angle": "TEXT",
                "suggested_opening_message": "TEXT",
                "suggested_deliverable": "TEXT",
                "delivery_confidence": "TEXT",
                "estimated_difficulty": "TEXT",
                "budget_assessment": "TEXT"
            }
            for col_name, col_type in desired_cols.items():
                if col_name not in existing_cols:
                    try:
                        cursor.execute(f"ALTER TABLE gigs ADD COLUMN {col_name} {col_type}")
                    except Exception:
                        pass
            conn.commit()

    def get_existing_ids(self) -> Set[str]:
        """Fetch all previously discovered job IDs and canonical URLs."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, canonical_url, url FROM gigs")
            rows = cursor.fetchall()
            ids = set()
            for r in rows:
                if r[0]: ids.add(r[0])
                if r[1]: ids.add(r[1])
                if r[2]: ids.add(r[2])
            return ids

    def filter_unseen(self, jobs: List[JobItem], force_rescan: bool = False) -> List[JobItem]:
        """Filter out already analyzed jobs using canonical URLs and IDs."""
        if force_rescan:
            return jobs
        existing_identifiers = self.get_existing_ids()
        unseen = []
        for j in jobs:
            if j.id not in existing_identifiers and j.canonical_url not in existing_identifiers and j.url not in existing_identifiers:
                unseen.append(j)
        return unseen

    def save_jobs(self, jobs: List[JobItem]):
        """Save or update evaluated jobs in SQLite."""
        if not jobs:
            return
        with self._get_connection() as conn:
            cursor = conn.cursor()
            for j in jobs:
                cursor.execute("""
                    INSERT OR REPLACE INTO gigs (
                        id, title, company, source, source_domain, url, canonical_url,
                        description, budget, salary, work_type, contract_type, location,
                        published_at, discovered_at, discovery_method, match_score,
                        should_apply, fit_verdict, why_it_fits, biggest_skill_gap,
                        relevant_portfolio_project, skills_to_emphasize, suggested_proposal_angle,
                        suggested_opening_message, suggested_deliverable, delivery_confidence,
                        estimated_difficulty, budget_assessment, proposal_hook, gaps_or_notes,
                        first_seen_at
                    ) VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                    )
                """, (
                    j.id, j.title, j.company, j.source, j.source_domain, j.url, j.canonical_url,
                    j.description, j.budget, j.salary, j.work_type, j.contract_type, j.location,
                    j.published_at, j.discovered_at, j.discovery_method, j.match_score,
                    j.should_apply, j.fit_verdict, j.why_it_fits, j.biggest_skill_gap,
                    j.relevant_portfolio_project, j.skills_to_emphasize, j.suggested_proposal_angle,
                    j.suggested_opening_message, j.suggested_deliverable, j.delivery_confidence,
                    j.estimated_difficulty, j.budget_assessment, j.proposal_hook, j.gaps_or_notes,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
            conn.commit()
            self.record_source_metrics(jobs)

    def record_source_metrics(self, jobs: List[JobItem]):
        """Update aggregate performance stats per source."""
        if not jobs:
            return
        with self._get_connection() as conn:
            cursor = conn.cursor()
            for j in jobs:
                is_rel = 1 if j.match_score >= 40 else 0
                is_strong = 1 if j.match_score >= 65 else 0
                cursor.execute("""
                    INSERT INTO source_metrics (source, found_count, relevant_count, strong_count, updated_at)
                    VALUES (?, 1, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(source) DO UPDATE SET
                        found_count = found_count + 1,
                        relevant_count = relevant_count + excluded.relevant_count,
                        strong_count = strong_count + excluded.strong_count,
                        updated_at = CURRENT_TIMESTAMP
                """, (j.source, is_rel, is_strong))
            conn.commit()

    def get_source_performance_table(self) -> str:
        """Return formatted Markdown table of source performance metrics."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT source, found_count, relevant_count, strong_count, applied_count, reply_count, won_count
                FROM source_metrics
                ORDER BY strong_count DESC, found_count DESC
            """)
            rows = cursor.fetchall()

        if not rows:
            return "*No source history recorded yet.*"

        lines = [
            "| Source | Found | Relevant (>=40%) | Strong (>=65%) | Applied | Replies | Won |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |"
        ]
        for r in rows:
            lines.append(f"| **{r[0]}** | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |")
        return "\n".join(lines)

    def generate_daily_digest(self, evaluated_jobs: List[JobItem]) -> Path:
        """Create a prioritized Markdown daily digest grouped by Work Type and Win Probability."""
        today_str = datetime.now().strftime("%Y-%m-%d")
        digest_file = REPORTS_DIR / f"digest_{today_str}.md"

        sorted_jobs = sorted(evaluated_jobs, key=lambda x: (x.match_score, 1 if x.should_apply == "YES" else 0), reverse=True)

        # Categorize by Work-Type priority
        freelance_gigs = [j for j in sorted_jobs if j.work_type in (WorkType.FREELANCE_GIG, WorkType.FIXED_PRICE_PROJECT)]
        hourly_contracts = [j for j in sorted_jobs if j.work_type in (WorkType.HOURLY_FREELANCE, WorkType.SHORT_TERM_CONTRACT, WorkType.PART_TIME_REMOTE)]
        ai_data_gigs = [j for j in sorted_jobs if j.work_type == WorkType.AI_DATA_CONTRACT]
        remote_jobs = [j for j in sorted_jobs if j.work_type in (WorkType.FULL_TIME_REMOTE, WorkType.INTERNSHIP, WorkType.OTHER)]

        strong_count = len([j for j in sorted_jobs if j.match_score >= 65])

        lines = [
            f"# 🎯 Remote Work & Freelance Opportunity Digest — {today_str}\n",
            f"**Total Scanned New Postings**: {len(evaluated_jobs)} | **Strong Opportunities (>=65%)**: {strong_count}\n",
            "> **Focus**: Prioritizing realistic paid remote work (freelance gigs, fixed-price projects, annotation contracts) that you can realistically win and deliver.\n",
            "---\n"
        ]

        def write_group(section_title: str, badge: str, job_list: List[JobItem]):
            if not job_list:
                return
            lines.append(f"## {badge} {section_title} ({len(job_list)})\n")
            for j in job_list:
                apply_badge = "✅ **APPLY: YES**" if j.should_apply == "YES" else (f"⚠️ **APPLY: {j.should_apply}**")
                lines.append(f"### [{j.title}]({j.canonical_url or j.url})")
                lines.append(f"- **Source**: `{j.source}` ({j.source_domain}) | **Client/Company**: {j.company}")
                lines.append(f"- **Work Type**: `{j.work_type}` | **Compensation**: `{j.budget_or_salary}` ({j.budget_assessment})")
                lines.append(f"- **Match Score**: `{j.match_score}%` | {apply_badge} | **Confidence**: `{j.delivery_confidence}`")

                if j.why_it_fits:
                    lines.append(f"- **Why You Can Win & Deliver This**: {j.why_it_fits}")
                if j.relevant_portfolio_project:
                    lines.append(f"- **Reference Portfolio Project**: `{j.relevant_portfolio_project}`")
                if j.skills_to_emphasize:
                    lines.append(f"- **Key Skills to Emphasize**: {j.skills_to_emphasize}")
                if j.biggest_skill_gap and j.biggest_skill_gap.lower() != "none":
                    lines.append(f"- **Skill Gap to Note**: {j.biggest_skill_gap}")
                if j.suggested_deliverable:
                    lines.append(f"- **Tangible Deliverable to Promise**: *\"{j.suggested_deliverable}\"*")

                pitch = j.suggested_opening_message or j.proposal_hook
                if pitch:
                    lines.append("\n**Suggested Application / Proposal Hook:**")
                    lines.append("```text")
                    lines.append(pitch.strip())
                    lines.append("```\n")
                lines.append("---\n")

        write_group("Freelance Gigs & Fixed-Price Projects (Highest Conversion)", "🥇", freelance_gigs)
        write_group("Hourly Freelance & Short-Term Contracts", "🥈", hourly_contracts)
        write_group("AI Training Data, Annotation & QA Contracts", "🥉", ai_data_gigs)
        write_group("Remote Junior CV / ML Roles", "💼", remote_jobs)

        if not sorted_jobs:
            lines.append("*No new opportunities met the inclusion criteria in this scan.*\n")

        # Source Performance History Section
        lines.append("## 📊 Source Performance Tracking (V2)\n")
        lines.append(self.get_source_performance_table())
        lines.append("\n")

        digest_file.write_text("\n".join(lines), encoding="utf-8")
        self._export_csv()
        return digest_file

    def _export_csv(self):
        """Export all saved opportunities into reports/all_gigs.csv with V2 columns."""
        csv_file = REPORTS_DIR / "all_gigs.csv"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, title, source, company, work_type, budget, match_score, should_apply,
                       delivery_confidence, relevant_portfolio_project, url, first_seen_at
                FROM gigs
                ORDER BY match_score DESC, first_seen_at DESC
            """)
            rows = cursor.fetchall()

        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "ID", "Title", "Source", "Company", "Work Type", "Budget/Salary",
                "Match Score", "Should Apply", "Confidence", "Portfolio Project",
                "URL", "First Seen"
            ])
            writer.writerows(rows)
