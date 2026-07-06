import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import structlog

logger = structlog.get_logger()


class MetadataDB:
    """Manages SQLite-based metadata storage for event partition tracking."""

    def __init__(self, db_path: str, schema_version: int = 1) -> None:
        self.db_path = db_path
        self.schema_version = schema_version

    def initialize(self) -> None:
        """Create tables if they do not exist and verify/initialize schema version."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Create schema info table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS schema_info (
                    version INTEGER PRIMARY KEY
                )
            """)

            # Check existing version
            cursor.execute("SELECT version FROM schema_info LIMIT 1")
            row = cursor.fetchone()
            if row is None:
                cursor.execute("INSERT INTO schema_info (version) VALUES (?)", (self.schema_version,))
            else:
                existing_version = row[0]
                if existing_version != self.schema_version:
                    raise ValueError(
                        f"Database schema version mismatch: expected {self.schema_version}, got {existing_version}",
                    )

            # Create partitions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS partitions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT UNIQUE,
                    exchange TEXT,
                    symbol TEXT,
                    date TEXT,
                    event_count INTEGER,
                    min_ts TEXT,
                    max_ts TEXT,
                    created_at TEXT
                )
            """)
            conn.commit()

    def upsert_partition(
        self,
        file_path: str,
        exchange: str | None,
        symbol: str | None,
        date_str: str,
        add_event_count: int,
        batch_min_ts: datetime,
        batch_max_ts: datetime,
    ) -> None:
        """Upsert a partition record with count and timestamp bounds."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Query existing
            cursor.execute(
                "SELECT event_count, min_ts, max_ts FROM partitions WHERE file_path = ?",
                (file_path,),
            )
            row = cursor.fetchone()

            now_iso = datetime.now(UTC).isoformat()

            if row is None:
                # Insert new
                cursor.execute(
                    """
                    INSERT INTO partitions (
                        file_path, exchange, symbol, date, event_count, min_ts, max_ts, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        file_path,
                        exchange,
                        symbol,
                        date_str,
                        add_event_count,
                        batch_min_ts.isoformat(),
                        batch_max_ts.isoformat(),
                        now_iso,
                    ),
                )
            else:
                curr_count, curr_min_str, curr_max_str = row

                # Parse existing min/max
                curr_min = datetime.fromisoformat(curr_min_str)
                curr_max = datetime.fromisoformat(curr_max_str)

                new_count = curr_count + add_event_count
                new_min = min(curr_min, batch_min_ts)
                new_max = max(curr_max, batch_max_ts)

                cursor.execute(
                    """
                    UPDATE partitions
                    SET event_count = ?, min_ts = ?, max_ts = ?
                    WHERE file_path = ?
                    """,
                    (
                        new_count,
                        new_min.isoformat(),
                        new_max.isoformat(),
                        file_path,
                    ),
                )
            conn.commit()

    def get_partitions(
        self,
        exchange: str | None = None,
        symbol: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> list[dict[str, Any]]:
        """Retrieve partition records matching filters."""
        query = "SELECT file_path, exchange, symbol, date, event_count, min_ts, max_ts FROM partitions WHERE 1=1"
        params: list[Any] = []

        if exchange is not None:
            query += " AND exchange = ?"
            params.append(exchange)
        if symbol is not None:
            query += " AND symbol = ?"
            params.append(symbol)
        if start_date is not None:
            query += " AND date >= ?"
            params.append(start_date)
        if end_date is not None:
            query += " AND date <= ?"
            params.append(end_date)

        query += " ORDER BY date ASC, file_path ASC"

        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
