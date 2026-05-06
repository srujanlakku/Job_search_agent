import sqlite3
import json
import os
from datetime import datetime

DB_PATH = "data/search_history.db"

def init_db():
    """Initialize lightweight SQLite database for history."""
    try:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                resume_summary TEXT,
                keywords TEXT,
                jobs_count INTEGER
            )
        ''')
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Storage DB Init Error: {e}")

def save_search_history(resume_summary: str, keywords: list, jobs: list):
    """Save a record of the search execution."""
    try:
        init_db()
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        c.execute('''
            INSERT INTO search_history (timestamp, resume_summary, keywords, jobs_count)
            VALUES (?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            str(resume_summary)[:500],
            json.dumps(keywords),
            len(jobs)
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Storage Save Error: {e}")

def get_recent_searches(limit=10):
    """Retrieve recent searches."""
    try:
        init_db()
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT timestamp, resume_summary, keywords, jobs_count FROM search_history ORDER BY id DESC LIMIT ?', (limit,))
        rows = c.fetchall()
        conn.close()
        
        results = []
        for r in rows:
            results.append({
                "timestamp": r[0],
                "resume_summary": r[1],
                "keywords": json.loads(r[2]) if r[2] else [],
                "jobs_count": r[3]
            })
        return results
    except Exception as e:
        print(f"Storage Read Error: {e}")
        return []
