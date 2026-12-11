# language: Python, file: data/db.py
import sqlite3, time, os

DB = os.path.join(os.path.dirname(__file__), "study.db")


def init():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session INTEGER, role TEXT, text TEXT, ts REAL)""")
    con.commit()
    con.close()


def save(session: int, role: str, text: str):
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO messages(session,role,text,ts) VALUES(?,?,?,?)",
                (session, role, text, time.time()))
    con.commit()
    con.close()


def load(session: int):
    con = sqlite3.connect(DB)
    rows = con.execute("SELECT role,text FROM messages WHERE session=? ORDER BY id",
                       (session,)).fetchall()
    con.close()
    return rows
