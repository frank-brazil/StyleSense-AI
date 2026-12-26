import sqlite3
import json
from contextlib import contextmanager
from .config import ROOT

DB = ROOT / "data" / "conversations.sqlite3"

@contextmanager
def connection():
    conn = sqlite3.connect(DB)
    try:
        with conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY, session TEXT NOT NULL, question TEXT NOT NULL,
                answer TEXT NOT NULL, context TEXT NOT NULL, timestamp TEXT DEFAULT CURRENT_TIMESTAMP)""")
            conn.execute("CREATE INDEX IF NOT EXISTS session_turns ON turns(session, id)")
            yield conn
    finally:
        conn.close()

def history(session):
    with connection() as conn:
        rows = conn.execute("SELECT question, answer, context, timestamp FROM turns WHERE session=? ORDER BY id DESC LIMIT 20", (session,)).fetchall()
    return [{"question": q, "response": json.loads(a), "context": json.loads(c), "at": t.replace(" ", "T")+"Z"} for q,a,c,t in reversed(rows)]

def save(session, question, answer, context):
    with connection() as conn:
        conn.execute("INSERT INTO turns(session,question,answer,context) VALUES(?,?,?,?)",
                     (session, question, json.dumps(answer), json.dumps(context)))
        conn.execute("DELETE FROM turns WHERE session=? AND id NOT IN (SELECT id FROM turns WHERE session=? ORDER BY id DESC LIMIT 20)", (session,session))

def clear(session):
    with connection() as conn:
        conn.execute("DELETE FROM turns WHERE session=?", (session,))
