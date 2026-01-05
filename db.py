# db.py
import sqlite3
from typing import List, Dict, Optional
from datetime import datetime
import os

# Place DB file next to this script
DB_PATH = os.path.join(os.path.dirname(__file__), "smrititrack.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row  # return rows as dict-like objects
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS habits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        target INTEGER DEFAULT 1,
        streak INTEGER DEFAULT 0,
        last_miss_days INTEGER DEFAULT 0,
        completion_rate REAL DEFAULT 0.0,
        created_at TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()

def create_habit(name: str, target: int = 1) -> Dict:
    conn = get_conn()
    c = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    c.execute(
        "INSERT INTO habits (name, target, streak, last_miss_days, completion_rate, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (name, target, 0, 0, 0.0, created_at)
    )
    conn.commit()
    hid = c.lastrowid
    conn.close()
    return get_habit(hid)

def list_habits(order: str= "ASC") -> List[Dict]:
    """
    Return list of habits ordered by created_at.
    order should be 'ASC' or 'DESC' (case-insensitive).
    """

    order= "DESC" if str(order).upper()=="DESC" else "ASC"
    conn = get_conn()
    c= conn.cursor()

    # use created_at for robust chronological ordering
    c.execute(f"SELECT * FROM habits ORDER BY created_at {order}")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_habit(hid: int) -> Optional[Dict]:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM habits WHERE id = ?", (hid,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

# ensure DB/table exists when module is imported
init_db()
