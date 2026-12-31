""" All setting are kept in one place. Use the .env file to overide any of them"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
env_file = ROOT / ".env"
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8-sig").splitlines():
        name, sep, value = line.partition("=")
        if sep and not name.strip().startswith("#"):
            os.environ.setdefault(name.strip(), value.strip().strip("\"'"))

API_KEY = os.getenv("GROQ_API_KEY")
BASE_URL = os.getenv("BASE_URL", "https://api.groq.com/openai/v1")
CHAT_MODEL = os.getenv("CHAT_MODEL", "openai/gpt-oss-120b")
VISION_MODEL = os.getenv("VISION_MODEL", "qwen/qwen3.8-27b")
STT_MODEL = os.getenv("STT_MODEL", "whisper-large-v3-turbo")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1500"))
MAX_STEPS = int(os.getenv("MAX_STEPS", "6"))
HISTORY_TURNS = int(os.getenv("HISTORY_TURNS", "3"))
RECORD_SECONDS = int(os.getenv("RECORD_SECONDS", "6"))
PORT = int(os.getenv("PORT", "8765"))

DATA = ROOT / "data"
TRASH = DATA / "trash"
DB_PATH = DATA / "assistant.db"
OLD_DB = Path.home() / ".hommie.ai" / "memory.db"
TEXT_TYPES = {".txt", ".md", ".py", ".js", ".ts", ".jsx", ".html", ".css", ".json", ".csv"}
TRASH.mkdir(parents=True, exist_ok=True)