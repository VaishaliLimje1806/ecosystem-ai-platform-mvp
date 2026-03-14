"""SQLite database schema and helpers for Ecosystem Platform MVP."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "ecosystem.db"


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS startups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            stage TEXT,
            sector TEXT,
            website TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS investors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            focus_sectors TEXT,
            check_size TEXT,
            stage_preference TEXT,
            contact TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            event_date TEXT,
            event_type TEXT,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS pitch_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            startup_id INTEGER,
            overall_score REAL,
            section_scores TEXT,
            suggestions TEXT,
            pitch_text_preview TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (startup_id) REFERENCES startups(id)
        );
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            startup_id INTEGER,
            score REAL,
            feedback TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (startup_id) REFERENCES startups(id)
        );
        CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT,
            entity_type TEXT,
            entity_name TEXT,
            details TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE INDEX IF NOT EXISTS idx_pitch_startup ON pitch_analyses(startup_id);
        CREATE INDEX IF NOT EXISTS idx_eval_startup ON evaluations(startup_id);
        CREATE INDEX IF NOT EXISTS idx_activity_time ON activity_log(created_at);
    """)
    conn.commit()
    conn.close()


def list_startups():
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, name, description, stage, sector, website, created_at FROM startups ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "description": r[2], "stage": r[3], "sector": r[4], "website": r[5], "created_at": r[6]} for r in rows]


def add_startup(name, description="", stage="", sector="", website=""):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO startups (name, description, stage, sector, website) VALUES (?,?,?,?,?)",
        (name, description, stage, sector, website),
    )
    conn.commit()
    pk = cur.lastrowid
    conn.close()
    return pk


def update_startup(pk, name, description, stage, sector, website):
    conn = get_conn()
    conn.execute(
        "UPDATE startups SET name=?, description=?, stage=?, sector=?, website=? WHERE id=?",
        (name, description, stage, sector, website, pk),
    )
    conn.commit()
    conn.close()


def delete_startup(pk):
    conn = get_conn()
    conn.execute("DELETE FROM startups WHERE id=?", (pk,))
    conn.commit()
    conn.close()


def get_startup(pk):
    conn = get_conn()
    row = conn.execute("SELECT id, name, description, stage, sector, website FROM startups WHERE id=?", (pk,)).fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "name": row[1], "description": row[2], "stage": row[3], "sector": row[4], "website": row[5]}


def list_investors():
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, name, focus_sectors, check_size, stage_preference, contact, created_at FROM investors ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "focus_sectors": r[2], "check_size": r[3], "stage_preference": r[4], "contact": r[5], "created_at": r[6]} for r in rows]


def add_investor(name, focus_sectors="", check_size="", stage_preference="", contact=""):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO investors (name, focus_sectors, check_size, stage_preference, contact) VALUES (?,?,?,?,?)",
        (name, focus_sectors, check_size, stage_preference, contact),
    )
    conn.commit()
    pk = cur.lastrowid
    conn.close()
    return pk


def update_investor(pk, name, focus_sectors, check_size, stage_preference, contact):
    conn = get_conn()
    conn.execute(
        "UPDATE investors SET name=?, focus_sectors=?, check_size=?, stage_preference=?, contact=? WHERE id=?",
        (name, focus_sectors, check_size, stage_preference, contact, pk),
    )
    conn.commit()
    conn.close()


def delete_investor(pk):
    conn = get_conn()
    conn.execute("DELETE FROM investors WHERE id=?", (pk,))
    conn.commit()
    conn.close()


def get_investor(pk):
    conn = get_conn()
    row = conn.execute(
        "SELECT id, name, focus_sectors, check_size, stage_preference, contact FROM investors WHERE id=?", (pk,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "name": row[1], "focus_sectors": row[2], "check_size": row[3], "stage_preference": row[4], "contact": row[5]}


def list_events():
    conn = get_conn()
    rows = conn.execute("SELECT id, title, event_date, event_type, description, created_at FROM events ORDER BY event_date DESC, created_at DESC").fetchall()
    conn.close()
    return [{"id": r[0], "title": r[1], "event_date": r[2], "event_type": r[3], "description": r[4], "created_at": r[5]} for r in rows]


def add_event(title, event_date="", event_type="", description=""):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO events (title, event_date, event_type, description) VALUES (?,?,?,?)",
        (title, event_date, event_type, description),
    )
    conn.commit()
    pk = cur.lastrowid
    conn.close()
    return pk


def update_event(pk, title, event_date="", event_type="", description=""):
    conn = get_conn()
    conn.execute(
        "UPDATE events SET title=?, event_date=?, event_type=?, description=? WHERE id=?",
        (title, event_date, event_type, description, pk),
    )
    conn.commit()
    conn.close()


def delete_event(pk):
    conn = get_conn()
    conn.execute("DELETE FROM events WHERE id=?", (pk,))
    conn.commit()
    conn.close()


def save_pitch_analysis(startup_id, overall_score, section_scores_json, suggestions_text, pitch_preview=""):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO pitch_analyses (startup_id, overall_score, section_scores, suggestions, pitch_text_preview) VALUES (?,?,?,?,?)",
        (startup_id or None, overall_score, section_scores_json, suggestions_text, pitch_preview[:500] if pitch_preview else ""),
    )
    conn.commit()
    pk = cur.lastrowid
    conn.close()
    return pk


def save_evaluation(startup_id, score, feedback):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO evaluations (startup_id, score, feedback) VALUES (?,?,?)",
        (startup_id or None, score, feedback),
    )
    conn.commit()
    pk = cur.lastrowid
    conn.close()
    return pk


def list_pitch_analyses(limit=20):
    conn = get_conn()
    rows = conn.execute(
        "SELECT pa.id, pa.startup_id, s.name, pa.overall_score, pa.section_scores, pa.suggestions, pa.created_at "
        "FROM pitch_analyses pa LEFT JOIN startups s ON pa.startup_id = s.id ORDER BY pa.created_at DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [{"id": r[0], "startup_id": r[1], "startup_name": r[2], "overall_score": r[3], "section_scores": r[4], "suggestions": r[5], "created_at": r[6]} for r in rows]


def log_activity(event_type: str, entity_type: str, entity_name: str, details: str = ""):
    conn = get_conn()
    conn.execute(
        "INSERT INTO activity_log (event_type, entity_type, entity_name, details) VALUES (?,?,?,?)",
        (event_type, entity_type, entity_name, details),
    )
    conn.commit()
    conn.close()


def list_activity(limit: int = 30):
    conn = get_conn()
    rows = conn.execute(
        "SELECT event_type, entity_type, entity_name, details, created_at "
        "FROM activity_log ORDER BY created_at DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [
        {
            "event_type": r[0],
            "entity_type": r[1],
            "entity_name": r[2],
            "details": r[3],
            "created_at": r[4],
        }
        for r in rows
    ]
