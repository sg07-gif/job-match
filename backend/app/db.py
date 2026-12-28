"""Small SQLite repository. One table, JSON column for the AI result."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from .models import Job, JobCreate, JobScore

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT NOT NULL DEFAULT '',
    url TEXT,
    description TEXT NOT NULL,
    created_at TEXT NOT NULL,
    score_json TEXT,
    scored_at TEXT
)
"""


class JobRepository:
    def __init__(self, path: str):
        self.path = path
        with self._conn() as c:
            c.execute(SCHEMA)

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def _to_job(row: sqlite3.Row) -> Job:
        return Job(
            id=row["id"], title=row["title"], company=row["company"], location=row["location"],
            url=row["url"], description=row["description"],
            created_at=datetime.fromisoformat(row["created_at"]),
            score=JobScore(**json.loads(row["score_json"])) if row["score_json"] else None,
            scored_at=datetime.fromisoformat(row["scored_at"]) if row["scored_at"] else None,
        )

    def add(self, data: JobCreate) -> Job:
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as c:
            cur = c.execute(
                "INSERT INTO jobs (title, company, location, url, description, created_at) VALUES (?,?,?,?,?,?)",
                (data.title, data.company, data.location, str(data.url) if data.url else None, data.description, now),
            )
            job_id = cur.lastrowid
        return self.get(job_id)

    def get(self, job_id: int) -> Job | None:
        with self._conn() as c:
            row = c.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return self._to_job(row) if row else None

    def list(self, min_score: int | None = None) -> list[Job]:
        with self._conn() as c:
            rows = c.execute("SELECT * FROM jobs ORDER BY created_at DESC").fetchall()
        jobs = [self._to_job(r) for r in rows]
        if min_score is not None:
            jobs = [j for j in jobs if j.score and j.score.score >= min_score]
        return jobs

    def save_score(self, job_id: int, score: JobScore) -> Job:
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as c:
            c.execute("UPDATE jobs SET score_json = ?, scored_at = ? WHERE id = ?",
                      (score.model_dump_json(), now, job_id))
        return self.get(job_id)

    def delete(self, job_id: int) -> bool:
        with self._conn() as c:
            cur = c.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        return cur.rowcount > 0
