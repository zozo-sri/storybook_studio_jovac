"""SQLite persistence with images stored as BLOBs (local, single-user app)."""
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB=Path(os.environ.get('STORYBOOK_DB', Path(__file__).resolve().parent.parent/'data'/'books.sqlite3'))

@contextmanager
def connection():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=30); c.row_factory=sqlite3.Row
    try:
        c.execute('PRAGMA foreign_keys=ON')
        c.execute('CREATE TABLE IF NOT EXISTS books(id TEXT PRIMARY KEY, payload TEXT NOT NULL, created TEXT NOT NULL)')
        c.execute('CREATE TABLE IF NOT EXISTS images(book_id TEXT REFERENCES books(id) ON DELETE CASCADE, page INTEGER, content BLOB NOT NULL, PRIMARY KEY(book_id,page))')
        yield c
        c.commit()
    except Exception:
        c.rollback(); raise
    finally: c.close()

def save(book,images):
    with connection() as c:
        c.execute('INSERT INTO books VALUES(?,?,?)',(book['id'],json.dumps(book,ensure_ascii=False),book['created']))
        c.executemany('INSERT INTO images VALUES(?,?,?)',[(book['id'],i,im) for i,im in enumerate(images)])

def list_books():
    with connection() as c:
        return [json.loads(row['payload']) for row in c.execute('SELECT payload FROM books ORDER BY created DESC')]

def get(book_id):
    with connection() as c:
        row=c.execute('SELECT payload FROM books WHERE id=?',(book_id,)).fetchone()
        return json.loads(row['payload']) if row else None

def get_image(book_id,page):
    with connection() as c:
        row=c.execute('SELECT content FROM images WHERE book_id=? AND page=?',(book_id,page)).fetchone()
        return row['content'] if row else None

def delete(book_id):
    with connection() as c:
        return c.execute('DELETE FROM books WHERE id=?',(book_id,)).rowcount>0
