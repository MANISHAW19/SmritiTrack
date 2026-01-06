# db.py
import sqlite3
from typing import List, Dict, Optional
from datetime import datetime, date , timedelta
import os

# Place DB file next to this script
DB_PATH = os.path.join(os.path.dirname(__file__), "smrtitrack.db")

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

    c.execute(
        """
    CREATE TABLE IF NOT EXISTS habits_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        habit_id INTEGER NOT NULL,
        timestamp TEXT NOT NULL,
        status INTEGER NOT NULL,
        FOREIGN KEY (habit_id) REFERENCES habits(id)
    )
    """
    )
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


def log_completion(habit_id: int)-> Optional[Dict]:
    conn=get_conn()
    c=conn.cursor()

    today=date.today().isoformat()

    #prevent duplicate completion for same day 
    c.execute(
        """
        SELECT id FROM habits_history 
        WHERE habit_id = ? AND DATE(timestamp) = ?
        """,(habit_id, today)
    )

    existing = c.fetchone()
    if existing:
        conn.close()
        return get_habit(habit_id)
    
    now= datetime.utcnow().isoformat()

    c.execute( 
        """
        INSERT INTO habits_history (habit_id, timestamp, status)
        VALUES (?, ?, 1)""",(habit_id, now)
     )
    
    conn.commit()
    conn.close()

    recompute_streak(habit_id)

    return get_habit(habit_id)


def recompute_streak(habit_id: int):
    conn=get_conn()
    c=conn.cursor()

    c.execute(
        """
        SELECT DISTINCT DATE(timestamp) as d
        FROM habit_history
        WHERE habit_id = ?
        ORDER BY d DESC
         """, (habit_id,)
    )

    rows = [r["d"] for r in c.fetchall()]
    conn.close()

    if not rows:
        # no history -> ensure streak is zero
        conn2=get_conn()
        c2=conn2.cursor()
        c2.execute("UPDATE habits SET streak = 0 WHERE id = ?", (habit_id,))
        conn2.commit()
        conn2.close()
        return
    streak=0
    expected =  date.today()

    for d_str in rows:

        try:
            d= datetime.fromisoformat(d_str).date()
        except Exception:
            d = date.fromisoformat(d_str)

        if d == expected:
            streak+=1
            expected = expected - timedelta(days=1)
        else :
            break
    conn2=get_conn()
    c2=conn2.cursor()

    c2.execute(
        """
        UPDATE habits
        SET streak = ?
        WHERE id = ?
        """, (streak, habit_id)
    )

    conn2.commit()
    conn2.close()