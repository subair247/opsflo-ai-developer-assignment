from pathlib import Path
import sqlite3
from typing import Any

from models import MaintenanceComplaintRecord

DB_PATH = Path(__file__).resolve().parent / "database" / "maintenance.db"

def get_connection() -> sqlite3.Connection:
    """Create a connection to the SQLite database."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_database() -> None:
    """Create the maintenance_complaints table if it does not already exist."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS maintenance_complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()
    finally:
        connection.close()

def save_complaint(record: MaintenanceComplaintRecord) -> int:
    """Insert a validated complaint record and return its generated row ID."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO maintenance_complaints (complaint, category, priority)
            VALUES (?, ?, ?)
            """,
            (record.complaint, record.category, record.priority),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()

def get_all_complaints() -> list[dict[str, Any]]:
    """Retrieve all stored maintenance complaints to verify database storage."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT id, complaint, category, priority, created_at
            FROM maintenance_complaints
            ORDER BY id DESC
            """
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()