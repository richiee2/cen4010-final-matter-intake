import sqlite3
import json
from pathlib import Path
from contextlib import closing

DB_PATH = Path("data/matter_intake.db")


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with closing(connect()) as conn, conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                matter_id TEXT NOT NULL,
                payload TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS facts (
                fact_id TEXT PRIMARY KEY,
                matter_id TEXT NOT NULL,
                payload TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS audit_events (
                event_id TEXT PRIMARY KEY,
                matter_id TEXT NOT NULL,
                payload TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS reports (
                report_id TEXT PRIMARY KEY,
                matter_id TEXT NOT NULL,
                payload TEXT NOT NULL
            );
        """)


def save_record(table, record_id, record):
    keys = {
        "documents": "document_id",
        "facts": "fact_id",
        "audit_events": "event_id",
        "reports": "report_id",
    }

    if table not in keys:
        raise ValueError("Invalid storage table.")

    key = keys[table]

    if record.get(key) != record_id:
        raise ValueError("Record identifier mismatch.")

    command = (
        "INSERT" if table in {"audit_events", "reports"}
        else "INSERT OR REPLACE"
    )

    with closing(connect()) as conn, conn:
        conn.execute(
            f"{command} INTO {table} "
            f"({key}, matter_id, payload) VALUES (?, ?, ?)",
            (
                record_id,
                record["matter_id"],
                json.dumps(record),
            ),
        )


def load_records(table, matter_id):
    allowed = {
        "documents", "facts",
        "audit_events", "reports"
    }

    if table not in allowed:
        raise ValueError("Invalid storage table.")

    with closing(connect()) as conn:
        rows = conn.execute(
            f"SELECT payload FROM {table} "
            "WHERE matter_id = ? ORDER BY rowid",
            (matter_id,),
        ).fetchall()

    return [json.loads(row[0]) for row in rows]
