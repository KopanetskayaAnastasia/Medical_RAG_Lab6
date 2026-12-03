import sqlite3
from config import DB_PATH
from models import Article

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            abstract TEXT,
            full_text TEXT,
            url TEXT NOT NULL UNIQUE,
            source TEXT NOT NULL,
            doi TEXT,
            publication_year INTEGER,
            text_length INTEGER,
            full_text_available INTEGER DEFAULT 0
        )""")

def replace_all(articles):
    init_db()
    with connect() as conn:
        conn.execute("DELETE FROM articles")
        conn.executemany("""
        INSERT OR IGNORE INTO articles
        (title, author, abstract, full_text, url, source, doi,
         publication_year, text_length, full_text_available)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (a.title, a.author, a.abstract, a.full_text, a.url, a.source,
             a.doi, a.publication_year, a.text_length, int(a.full_text_available))
            for a in articles
        ])

def fetch_all():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM articles ORDER BY source, title").fetchall()
    return [dict(row) for row in rows]

def count():
    with connect() as conn:
        return conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
