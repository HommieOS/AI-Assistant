""" HOMMIE'S web window. Run: python app.py """
import json, os, queue, secrets, subprocess, sys, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from openai import OpenAI

import assistant as core

WEB = Path(__file__).parent / "web"
TOKEN = secrets.token_urlsafe(24)
PORT = 8765
events, answers, busy = queue.Queue(), queue.Queue(), threading.Lock()


def confirm(action):
    while not answers.empty():  # discard old answers
        answers.get_nowait()
    events.put({"type": "confirm", "text": action})
    try:
        return answers.get(timeout=120)
    except queue.Empty:
        return False


bot = core.Assistant(confirm)


def work(text):
    try:
        if text is None:
            events.put({"type": "state", "text": "listening"})
            text = core.listen()
            events.put({"type": "you", "text": text})
        events.put({"type": "state", "text": "thinking"})
        events.put({"type": "ai", "text": bot.ask(text)})
    except Exception as e:
        events.put({"type": "ai", "text": f"Error: {e}"})
    finally:
        busy.release()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, kind="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        return self.headers.get("Host") == f"127.0.0.1:{PORT}"

    def do_GET(self):
        files = {"/": ("index.html", "text/html; charset=utf-8"),
                 "/character.png": ("character.png", "image/png"),
                 "/style.css": ("style.css", "text/css"),
                 "/script.js": ("script.js", "text/javascript")}
        if self.local() and self.path in files:
            name, kind = files[self.path]
            return self.send((WEB / name).read_bytes(), kind)
        self.send(b"", code=404)

    def do_POST(self):
        if not (self.local() and self.headers.get("X-Token") == TOKEN):
            return self.send(b"", code=403)
        size = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(size) or "{}")
        out = []
        if self.path in ("/ask", "/listen"):
            text = None  # None means use the microphone
            if self.path == "/ask":
                text = str(data.get("text") or "").strip()
            if text != "":
                if busy.acquire(blocking=False):
                    threading.Thread(target=work, args=(text,), daemon=True).start()
                else:
                    events.put({"type": "ai", "text": "Still working on the last one."})
        elif self.path == "/confirm":
            answers.put(data.get("ok") is True)
        elif self.path == "/poll":
            out = [{"type": "reminder", "text": n}
                   for n in core.due_reminders()]
            while True:
                try:
                    out.append(events.get_nowait())
                except queue.Empty:
                    break
        self.send(json.dumps(out).encode())


def main():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        sys.exit("Set GROQ_API_KEY first. See README.md")
    core.client = OpenAI(api_key=key,
                         base_url="https://api.groq.com/openai/v1")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/#{TOKEN}"
    print("HOMMIE is running. Ctrl+C to stop.\n" + url)
    if os.name == "nt":
        subprocess.Popen(f'start msedge --app="{url}"', shell=True)
    else:
        webbrowser.open(url)
    server.serve_forever()


if __name__ == "__main__":
    main()
