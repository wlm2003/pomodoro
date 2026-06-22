"""Statistics persistence via SQLite."""

import sqlite3
import os
from datetime import date, datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pomodoro.db")


def _connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = _connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            date      TEXT NOT NULL,
            type      TEXT NOT NULL,       -- 'work', 'short_break', 'long_break'
            duration  INTEGER NOT NULL,    -- seconds
            completed INTEGER NOT NULL DEFAULT 0  -- 0 = abandoned, 1 = completed
        )
    """)
    conn.commit()
    conn.close()


def record_session(session_type: str, duration_seconds: int, completed: bool = True):
    """Insert a completed (or abandoned) session row."""
    init_db()
    conn = _connect()
    conn.execute(
        "INSERT INTO sessions (date, type, duration, completed) VALUES (?, ?, ?, ?)",
        (date.today().isoformat(), session_type, duration_seconds, int(completed)),
    )
    conn.commit()
    conn.close()


def today_completed() -> int:
    """Return count of completed *work* sessions today."""
    init_db()
    conn = _connect()
    row = conn.execute(
        "SELECT COUNT(*) FROM sessions WHERE date=? AND type='work' AND completed=1",
        (date.today().isoformat(),),
    ).fetchone()
    conn.close()
    return row[0] if row else 0


def week_daily_counts() -> list[tuple[str, int]]:
    """Return [(iso_date, count), ...] for the past 7 days including today."""
    init_db()
    conn = _connect()
    start = date.today() - timedelta(days=6)
    rows = conn.execute(
        "SELECT date, COUNT(*) FROM sessions "
        "WHERE date >= ? AND type='work' AND completed=1 "
        "GROUP BY date ORDER BY date",
        (start.isoformat(),),
    ).fetchall()
    conn.close()

    # fill gaps
    counts = {rows[i][0]: rows[i][1] for i in range(len(rows))} if rows else {}
    result = []
    for i in range(7):
        d = start + timedelta(days=i)
        iso = d.isoformat()
        result.append((iso, counts.get(iso, 0)))
    return result


def total_completed() -> int:
    """All-time completed work sessions."""
    init_db()
    conn = _connect()
    row = conn.execute(
        "SELECT COUNT(*) FROM sessions WHERE type='work' AND completed=1"
    ).fetchone()
    conn.close()
    return row[0] if row else 0
