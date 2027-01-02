"""SQLite setup: creates tables, repaires broken ones, imports old data."""
import sqlite3
import time

TABLES = {
    "messages": (["id", "role", "text"],
                 "CREATE TABLE messages(id INTEGER PRIMARY KEY, "
                 "role TEXT, text TEXT)"),
    "projects": (["id", "name", "note"],
                 "CREATE TABLE projects(id INTEGER PRIMARY KEY, "
                 "name TEXT, note TEXT)"),
    "usage": (["day", "tokens"],
              "CREATE TABLE usage(day TEXT, tokens INTEGER)"),
    "facts": (["id", "fact"],
              "CREATE TABLE facts(id INTEGER PRIMARY KEY, fact TEXT)"),
    "reminders": (["id", "due", "note"],
                  "CREATE TABLE reminders(id INTEGER PRIMARY KEY, "
                  "due REAL, note TEXT)"),
    "docs": (["path", "body"],
             "CREATE VIRTUAL TABLE docs USING fts5(path, body)"),
}


def connect(path, old_path=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    first_run = not path.exists()
    db = sqlite3.connect(path, check_same_thread=False)
    if first_run and old_path and old_path.exists():
        old = sqlite3.connect(old_path)
        old.backup(db)
        old.close()
    with db:
        for name, (columns, create) in TABLES.items():
            found = [r[1] for r in db.execute(f"PRAGMA  table_info({name})")]
            if found and found != columns:
                #Keep the broken table under a new name; nothing is deleted.
                db.execute(f"ALTER TABLE {name} RENAME TO "
                            f"{name}_old_{time.time_ns()}")
                found = []
            if not found:
                db.execute(create)
        return db