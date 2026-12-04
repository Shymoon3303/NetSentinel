
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "incidents.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL UNIQUE,
                trigger_id TEXT NOT NULL,
                host TEXT NOT NULL,
                problem TEXT NOT NULL,
                severity TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'OPEN'
                    CHECK(status IN ('OPEN', 'RESOLVED')),
                created_at INTEGER NOT NULL,
                resolved_at INTEGER,
                duration_seconds INTEGER
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_incident_status
            ON incidents(status)
        """)

        connection.commit()

        print("[SUCCESS] Incident database initialized")
        print(f"[INFO] Database path: {DB_PATH}")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
