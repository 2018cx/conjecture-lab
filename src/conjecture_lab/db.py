"""DuckDB-backed persistent state store for catalog, audits, and discovery leads."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb

from .models import AuditReport, ConjectureRecord, CriticVerdict, LeadRecord, LeadStatus, utc_now


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS conjectures (
    id VARCHAR PRIMARY KEY,
    title VARCHAR NOT NULL,
    section VARCHAR,
    collection VARCHAR,
    status VARCHAR,
    current_version INTEGER,
    first_released_at VARCHAR,
    topics_json VARCHAR,
    short_title VARCHAR,
    summary VARCHAR,
    url VARCHAR,
    raw_json VARCHAR,
    synced_at VARCHAR
);

CREATE TABLE IF NOT EXISTS audits (
    run_id VARCHAR PRIMARY KEY,
    target_id VARCHAR NOT NULL,
    title VARCHAR NOT NULL,
    verdict VARCHAR NOT NULL,
    overall_score DOUBLE NOT NULL,
    offline BOOLEAN NOT NULL,
    llm_mode VARCHAR NOT NULL,
    report_dir VARCHAR,
    report_json VARCHAR NOT NULL,
    created_at VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS leads (
    lead_id VARCHAR PRIMARY KEY,
    run_id VARCHAR NOT NULL,
    profile VARCHAR NOT NULL,
    candidate_id VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    title VARCHAR NOT NULL,
    hypothesis VARCHAR NOT NULL,
    anomaly_type VARCHAR,
    coords VARCHAR,
    initial_score DOUBLE,
    final_score DOUBLE,
    evidence_json VARCHAR,
    critic_json VARCHAR,
    created_at VARCHAR NOT NULL,
    updated_at VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS lead_events (
    event_id VARCHAR PRIMARY KEY,
    lead_id VARCHAR NOT NULL,
    from_status VARCHAR,
    to_status VARCHAR NOT NULL,
    note VARCHAR,
    created_at VARCHAR NOT NULL
);
"""


class LabDB:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = duckdb.connect(str(db_path))
        self.conn.execute(SCHEMA_SQL)

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> LabDB:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    # ---------- Catalog ----------
    def upsert_conjectures(self, items: list[ConjectureRecord]) -> int:
        now = utc_now()
        rows = [
            (
                c.id,
                c.title,
                c.section,
                c.collection,
                c.status,
                c.current_version,
                c.first_released_at,
                json.dumps(c.topics, ensure_ascii=False),
                c.short_title,
                c.summary,
                c.url,
                json.dumps(c.raw_json, ensure_ascii=False),
                now,
            )
            for c in items
        ]
        self.conn.executemany(
            """
            INSERT OR REPLACE INTO conjectures (
                id, title, section, collection, status, current_version,
                first_released_at, topics_json, short_title, summary, url, raw_json, synced_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        return len(rows)

    def count_conjectures(self) -> int:
        row = self.conn.execute("SELECT COUNT(*) FROM conjectures").fetchone()
        return int(row[0]) if row else 0

    def get_conjecture(self, cid: str) -> ConjectureRecord | None:
        row = self.conn.execute(
            """
            SELECT id, title, section, collection, status, current_version,
                   first_released_at, topics_json, short_title, summary, url, raw_json
            FROM conjectures WHERE id = ?
            """,
            [str(cid)],
        ).fetchone()
        if not row:
            return None
        return ConjectureRecord(
            id=row[0],
            title=row[1],
            section=row[2] or "",
            collection=row[3] or "1",
            status=row[4] or "conjecture",
            current_version=int(row[5] or 1),
            first_released_at=row[6],
            topics=json.loads(row[7] or "[]"),
            short_title=row[8] or "",
            summary=row[9] or "",
            url=row[10] or "",
            raw_json=json.loads(row[11] or "{}"),
        )

    def query_conjectures(
        self,
        section: str | None = None,
        keyword: str | None = None,
        limit: int = 30,
    ) -> list[ConjectureRecord]:
        clauses: list[str] = []
        params: list[Any] = []
        if section:
            clauses.append("LOWER(section) = LOWER(?)")
            params.append(section)
        if keyword:
            clauses.append(
                "(LOWER(title) LIKE ? OR LOWER(short_title) LIKE ? OR LOWER(summary) LIKE ? OR LOWER(topics_json) LIKE ?)"
            )
            pat = f"%{keyword.lower()}%"
            params.extend([pat, pat, pat, pat])
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT id, title, section, collection, status, current_version,
                   first_released_at, topics_json, short_title, summary, url, raw_json
            FROM conjectures {where}
            ORDER BY TRY_CAST(id AS INTEGER) ASC NULLS LAST, id ASC
            LIMIT ?
        """
        params.append(limit)
        out: list[ConjectureRecord] = []
        for row in self.conn.execute(sql, params).fetchall():
            out.append(
                ConjectureRecord(
                    id=row[0],
                    title=row[1],
                    section=row[2] or "",
                    collection=row[3] or "1",
                    status=row[4] or "conjecture",
                    current_version=int(row[5] or 1),
                    first_released_at=row[6],
                    topics=json.loads(row[7] or "[]"),
                    short_title=row[8] or "",
                    summary=row[9] or "",
                    url=row[10] or "",
                    raw_json=json.loads(row[11] or "{}"),
                )
            )
        return out

    # ---------- Audits ----------
    def save_audit(self, report: AuditReport) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO audits (
                run_id, target_id, title, verdict, overall_score,
                offline, llm_mode, report_dir, report_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                report.run_id,
                report.target_id,
                report.title,
                report.verdict.value,
                report.overall_score,
                report.offline,
                report.llm_mode,
                report.report_dir,
                report.model_dump_json(),
                report.created_at,
            ],
        )

    def list_audits(self, limit: int = 20) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """
            SELECT run_id, target_id, title, verdict, overall_score, offline, llm_mode, report_dir, created_at
            FROM audits ORDER BY created_at DESC LIMIT ?
            """,
            [limit],
        ).fetchall()
        cols = [
            "run_id",
            "target_id",
            "title",
            "verdict",
            "overall_score",
            "offline",
            "llm_mode",
            "report_dir",
            "created_at",
        ]
        return [dict(zip(cols, r)) for r in rows]

    def get_audit_report(self, run_id: str | None = None, target_id: str | None = None) -> AuditReport | None:
        if run_id:
            row = self.conn.execute("SELECT report_json FROM audits WHERE run_id = ?", [run_id]).fetchone()
        elif target_id:
            row = self.conn.execute(
                "SELECT report_json FROM audits WHERE target_id = ? ORDER BY created_at DESC LIMIT 1",
                [target_id],
            ).fetchone()
        else:
            row = self.conn.execute(
                "SELECT report_json FROM audits ORDER BY created_at DESC LIMIT 1"
            ).fetchone()
        return AuditReport.model_validate_json(row[0]) if row else None

    def load_recent_audit_reports(self, limit: int = 20) -> list[AuditReport]:
        rows = self.conn.execute(
            "SELECT report_json FROM audits ORDER BY created_at DESC LIMIT ?", [limit]
        ).fetchall()
        out: list[AuditReport] = []
        for (raw,) in rows:
            try:
                out.append(AuditReport.model_validate_json(raw))
            except Exception:
                continue
        return out

    # ---------- Discovery Leads ----------
    def upsert_lead(self, lead: LeadRecord, note: str = "") -> None:
        prev = self.conn.execute(
            "SELECT status FROM leads WHERE lead_id = ?", [lead.lead_id]
        ).fetchone()
        prev_status = prev[0] if prev else None
        now = utc_now()
        lead.updated_at = now
        self.conn.execute(
            """
            INSERT OR REPLACE INTO leads (
                lead_id, run_id, profile, candidate_id, status, title, hypothesis,
                anomaly_type, coords, initial_score, final_score,
                evidence_json, critic_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                lead.lead_id,
                lead.run_id,
                lead.profile,
                lead.candidate_id,
                lead.status.value,
                lead.title,
                lead.hypothesis,
                lead.anomaly_type,
                lead.coords,
                lead.initial_score,
                lead.final_score,
                json.dumps(lead.evidence_card, ensure_ascii=False),
                lead.critic.model_dump_json() if lead.critic else None,
                lead.created_at,
                lead.updated_at,
            ],
        )
        if prev_status != lead.status.value:
            import uuid

            self.conn.execute(
                """
                INSERT INTO lead_events (event_id, lead_id, from_status, to_status, note, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [str(uuid.uuid4())[:12], lead.lead_id, prev_status, lead.status.value, note, now],
            )

    def get_leads(
        self,
        run_id: str | None = None,
        status: LeadStatus | None = None,
        limit: int = 100,
    ) -> list[LeadRecord]:
        clauses: list[str] = []
        params: list[Any] = []
        if run_id:
            clauses.append("run_id = ?")
            params.append(run_id)
        if status:
            clauses.append("status = ?")
            params.append(status.value)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT lead_id, run_id, profile, candidate_id, status, title, hypothesis,
                   anomaly_type, coords, initial_score, final_score,
                   evidence_json, critic_json, created_at, updated_at
            FROM leads {where}
            ORDER BY final_score DESC, initial_score DESC
            LIMIT ?
        """
        params.append(limit)
        out: list[LeadRecord] = []
        for r in self.conn.execute(sql, params).fetchall():
            out.append(
                LeadRecord(
                    lead_id=r[0],
                    run_id=r[1],
                    profile=r[2],
                    candidate_id=r[3],
                    status=LeadStatus(r[4]),
                    title=r[5],
                    hypothesis=r[6],
                    anomaly_type=r[7] or "unknown",
                    coords=r[8] or "",
                    initial_score=float(r[9] or 0.0),
                    final_score=float(r[10] or 0.0),
                    evidence_card=json.loads(r[11] or "{}"),
                    critic=CriticVerdict.model_validate_json(r[12]) if r[12] else None,
                    created_at=r[13],
                    updated_at=r[14],
                )
            )
        return out

    def lead_summary_by_run(self) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """
            SELECT run_id, profile,
                   COUNT(*) AS total,
                   SUM(CASE WHEN status = 'RAW' THEN 1 ELSE 0 END) AS raw_cnt,
                   SUM(CASE WHEN status = 'ENRICHED' THEN 1 ELSE 0 END) AS enriched_cnt,
                   SUM(CASE WHEN status = 'CRITIC_PASSED' THEN 1 ELSE 0 END) AS passed_cnt,
                   SUM(CASE WHEN status = 'REJECTED' THEN 1 ELSE 0 END) AS rejected_cnt,
                   SUM(CASE WHEN status = 'VERIFIED' THEN 1 ELSE 0 END) AS verified_cnt,
                   MAX(updated_at) AS last_updated
            FROM leads
            GROUP BY run_id, profile
            ORDER BY last_updated DESC
            """
        ).fetchall()
        cols = [
            "run_id",
            "profile",
            "total",
            "raw",
            "enriched",
            "passed",
            "rejected",
            "verified",
            "last_updated",
        ]
        return [dict(zip(cols, r)) for r in rows]
