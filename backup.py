"""Zips the project and its database into ~/HommieBackups. Run it any time"""
import os
import zipfile
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent
target = Path.home() / "HommieBackups"
target.mkdir(exist_ok=True)
archive = target / f"Hommie-{datetime.now():%Y%m%d-%H%M%S}.zip"
skip = {"venv", ".venv", "__pycache__", ".git", "node_modules", "trash"}

with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in skip]
        for name in files:
            if name != ".env": # never copies the api key
                p = Path(folder) / name
                z.write(p, p.relative_to(root))
    old = Path.home() / ".hommie_ai" / "memory.db"
    if old.exists():
        z.write(old, "old_data/memory.db")
print("Backup Saved Succesfully:", archive)