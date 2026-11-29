"""
SQLite Database Layer for Community Hyperlocal Smog & Hotspot Reports
Stores user reports of localized pollution incidents (waste burning, construction dust, diesel idling)
with a 4-hour dynamic expiration window.
"""

import sqlite3
import contextlib
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional

import tempfile

DB_DIR = Path(__file__).parent / "data"
DB_PATH = DB_DIR / "reports.db"
FALLBACK_DB_PATH = Path(tempfile.gettempdir()) / "winter_smog_reports.db"


@contextlib.contextmanager
def get_connection():
    """Ensure database directory exists and manage SQLite connection lifecycle."""
    conn = None
    try:
        DB_DIR.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(DB_PATH))
        # Rigorously test write capability
        conn.execute("CREATE TABLE IF NOT EXISTS _test_write (id INT)")
        conn.execute("INSERT INTO _test_write VALUES (1)")
        conn.execute("DELETE FROM _test_write")
        conn.commit()
    except Exception:
        if conn:
            try:
                conn.close()
            except Exception:
                pass
        # Fallback to temp directory if workspace DB is readonly
        conn = sqlite3.connect(str(FALLBACK_DB_PATH))

    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Initialize database tables and indexes."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS hotspot_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                neighborhood TEXT NOT NULL,
                incident_type TEXT NOT NULL,
                description TEXT NOT NULL,
                severity TEXT NOT NULL DEFAULT 'High',
                latitude REAL,
                longitude REAL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_city_expires ON hotspot_reports (city, expires_at)")
        conn.commit()


def create_report(
    city: str,
    neighborhood: str,
    incident_type: str,
    description: str,
    severity: str = "High",
    latitude: Optional[float] = None,
    longitude: Optional[float] = None
) -> Dict[str, Any]:
    """Create a new community pollution report with a strict 4-hour expiry."""
    init_db()
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=4)

    created_iso = now.isoformat()
    expires_iso = expires.isoformat()

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO hotspot_reports 
            (city, neighborhood, incident_type, description, severity, latitude, longitude, created_at, expires_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            city.strip(),
            neighborhood.strip(),
            incident_type.strip(),
            description.strip(),
            severity.strip(),
            latitude,
            longitude,
            created_iso,
            expires_iso
        ))
        conn.commit()
        report_id = cursor.lastrowid

    return {
        "id": report_id,
        "city": city,
        "neighborhood": neighborhood,
        "incident_type": incident_type,
        "description": description,
        "severity": severity,
        "latitude": latitude,
        "longitude": longitude,
        "created_at": created_iso,
        "expires_at": expires_iso,
        "active": True
    }


def get_active_reports(city: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve all unexpired reports (optionally filtered by city), ordered by severity and recency."""
    init_db()
    now_iso = datetime.now(timezone.utc).isoformat()

    query = "SELECT * FROM hotspot_reports WHERE expires_at > ?"
    params = [now_iso]

    if city:
        query += " AND LOWER(city) = LOWER(?)"
        params.append(city.strip())

    query += " ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 ELSE 3 END, created_at DESC"

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()

    results = []
    now_dt = datetime.now(timezone.utc)
    for row in rows:
        exp_dt = datetime.fromisoformat(row["expires_at"])
        remaining_minutes = max(0, int((exp_dt - now_dt).total_seconds() / 60))
        results.append({
            "id": row["id"],
            "city": row["city"],
            "neighborhood": row["neighborhood"],
            "incident_type": row["incident_type"],
            "description": row["description"],
            "severity": row["severity"],
            "latitude": row["latitude"],
            "longitude": row["longitude"],
            "created_at": row["created_at"],
            "expires_at": row["expires_at"],
            "remaining_minutes": remaining_minutes,
            "remaining_hours": round(remaining_minutes / 60, 1)
        })

    return results


def cleanup_expired_reports():
    """Remove historical reports that have expired past 24 hours to keep database lean."""
    init_db()
    threshold = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
    with get_connection() as conn:
        conn.execute("DELETE FROM hotspot_reports WHERE expires_at < ?", (threshold,))
        conn.commit()
