from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


@dataclass(frozen=True)
class FailureMemoryEntry:
    signature: str
    failure_type: str
    occurrences: int
    last_seen_iso: str
    most_successful_fix: Optional[str]
    success_rate: Optional[float]
    metadata: dict[str, Any]


def _default_db_path() -> Path:
    home = Path.home()
    return home / ".verimind_ai" / "memory.sqlite"


class SQLiteFailureMemoryStore:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or _default_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self._conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS failure_memory (
              signature TEXT PRIMARY KEY,
              failure_type TEXT,
              occurrences INTEGER NOT NULL DEFAULT 0,
              success_count INTEGER NOT NULL DEFAULT 0,
              failure_count INTEGER NOT NULL DEFAULT 0,
              most_successful_fix TEXT,
              last_seen_iso TEXT,
              metadata_json TEXT
            )
            """
        )
        self._conn.commit()

    def close(self) -> None:
        try:
            self._conn.close()
        except Exception:
            pass

    def get(self, signature: str) -> Optional[FailureMemoryEntry]:
        cur = self._conn.cursor()
        row = cur.execute(
            "SELECT * FROM failure_memory WHERE signature = ?",
            (signature,),
        ).fetchone()
        if row is None:
            return None

        meta = {}
        if row["metadata_json"]:
            try:
                meta = json.loads(row["metadata_json"])
            except Exception:
                meta = {}

        occurrences = int(row["occurrences"])
        success_rate = None
        total = int(row["failure_count"]) + int(row["success_count"])
        if total > 0:
            success_rate = (int(row["success_count"]) / total) * 100.0

        return FailureMemoryEntry(
            signature=row["signature"],
            failure_type=row["failure_type"],
            occurrences=occurrences,
            last_seen_iso=row["last_seen_iso"],
            most_successful_fix=row["most_successful_fix"],
            success_rate=success_rate,
            metadata=meta,
        )

    def record(
        self,
        signature: str,
        failure_type: str,
        suggested_fix: Optional[str],
        succeeded: bool,
        metadata: Optional[dict[str, Any]] = None,
        last_seen_iso: str = "",
    ) -> FailureMemoryEntry:
        metadata = metadata or {}

        cur = self._conn.cursor()
        row = cur.execute("SELECT * FROM failure_memory WHERE signature = ?", (signature,)).fetchone()

        if row is None:
            cur.execute(
                """
                INSERT INTO failure_memory (
                  signature, failure_type, occurrences,
                  success_count, failure_count,
                  most_successful_fix, last_seen_iso,
                  metadata_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    signature,
                    failure_type,
                    1,
                    1 if succeeded else 0,
                    0 if succeeded else 1,
                    suggested_fix if succeeded else None,
                    last_seen_iso,
                    json.dumps(metadata),
                ),
            )
            self._conn.commit()
            return self.get(signature)  # type: ignore[return-value]

        occurrences = int(row["occurrences"]) + 1
        success_count = int(row["success_count"]) + (1 if succeeded else 0)
        failure_count = int(row["failure_count"]) + (0 if succeeded else 1)

        most_successful_fix = row["most_successful_fix"]
        # Simple policy: if this time succeeded, update fix
        if succeeded and suggested_fix:
            most_successful_fix = suggested_fix

        cur.execute(
            """
            UPDATE failure_memory
            SET failure_type = ?,
                occurrences = ?,
                success_count = ?,
                failure_count = ?,
                most_successful_fix = ?,
                last_seen_iso = ?,
                metadata_json = ?
            WHERE signature = ?
            """,
            (
                failure_type,
                occurrences,
                success_count,
                failure_count,
                most_successful_fix,
                last_seen_iso or row["last_seen_iso"],
                json.dumps(metadata),
                signature,
            ),
        )
        self._conn.commit()
        return self.get(signature)  # type: ignore[return-value]
