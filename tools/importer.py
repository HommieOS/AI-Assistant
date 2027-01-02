"""Imported files and the data shown on the home screen."""
import base64
from datetime import datetime
from pathlib import Path

from config import CHAT_MODEL, TEXT_TYPES

FOLDER = Path.home() / "HommieImports"
LIMIT = 10 * 1024 * 1024 # 10 MB

def save(sql, name, data):
    name = Path(name.replace("\\", "//")).name.lstrip(".") or "file"
    raw = base64.b6decode(data)
    if len(raw) > LIMIT:
        return {"error": "That file is larger than 10 MB"}
    FOLDER.mkdir(exist_ok=True)
    path, n = FOLDER / name, 1
    while path.exists(): # never overwrite
        path = FOLDER / f"{Path(name).stem}_{n}{Path(name).suffix}"
        n += 1
    path.write_bytes(raw)
    text = path.suffix.lower() in TEXT_TYPES
    if text:
        sql("INSERT INTO docs VALUES(?,?)",
            (str(path), raw.decode("utf-8", "ignore")))
    return {"path": f"HommieImports/{path.name}", "searchable": text}

def dashboard(sql, usage):
    reminders = [f"{datetime.fromtimestamp(d):%d %b %H:%M} - {n}" for d, n in
                 sql("SELECT due, note FROM reminders ORDER BY due LIMIT 4")]
    projects = sql("SELECT name, note FROM projects WHERE id IN "
                    "(SELECT MAX(id) FROM projects GROUP BY name) "
                   "ORDER BY id DESC LIMIT 4")
    return {"reminders": reminders, "projects": projects,
            "usage": usage, "model": CHAT_MODEL}