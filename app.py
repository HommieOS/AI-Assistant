""" HOMMIE'S web window."""
import json, os, queue, secrets, subprocess, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import assistant as core
from config import HISTORY_TURNS, PORT
from memory import store
from tools import importer

WEB = Path(__file__).parent / "web"
TOKEN = secrets.token_urlsafe(24)
PORT = 8765
events, answers, busy = queue.Queue(), queue.Queue(), threading.Lock()

stop = threading.Event() # cancels the newest request
running = stop           # belongs to the request being worked on

def confirm(action):
    if running.is_set():
        return False
    while not answers.empty():
        answers.get()
    events.put({"type": "confirm", "text": action[:1500], "id": job_id})
    try:
        return answers.get(timeout=120) and not running.is_set()
    except queue.Empty:
        return False


bot = core.Assistant(confirm)
job_id = 0


def work(text, stop, job):
    global running, job_id

    def emit(kind, value):
        if not stop.is_set():
            events.put({"type": kind, "text": value, "id": job})

    with busy: # a cancelled request finishes before the next one starts
        running, job_id = stop, job
        try:
            if stop.is_set():
                return
            if text is None:
                emit("state", "listening")
                text = core.listen(stop=stop)
                if stop.is_set() or not text:
                    emit("state", "idle")
                    return
                emit("you", text)
            emit("state", "thinking")
            emit("ai", bot.ask(text, stop,
                               lambda part: emit("delta", part)))
        except Exception as e:
            emit("ai", f"Error: {e}")

def cancel():
    stop.set()
    answers.put(False) # releases a waiting approval prompt
    try:
        import sounddevice
        sounddevice.stop() # ends a recording early
    except Exception:
        pass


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
        if size > 2 * importer.LIMIT:
            return self.send(b"", code=413)
        data = json.loads(self.rfile.read(size) or "{}")
        out = []
        global stop
        if self.path in ("/ask", "listen"):
            stop = threading.Event()
            text = data.get("text") if self.path == "/ask" else None
            threading.Thread(target=work, args=(text, stop, data.get("id")),
                            daemon=True).start()
        elif self.path == "/cancel":
            cancel()
        elif self.path == "/confirm":
            answers.put(data.get("ok") is True)
        elif self.path == "/history":
            out = store.recent(10)
        elif self.path == "/memory":
            out = store.listening()
        elif self.path == "/forget":
            with busy: # wait for any running requests
                store.delete(data.get("kind"), data.get("id"))
                bot.history = []
        elif self.path == "/upload":
            out = importer.save(core.sql, data.get("name", ""),
                                data.get("data", ""))
        elif self.path == "/dashboard":
            out = importer.dashboard(core.sql, core.usage_today())
        elif self.path == "/usage":
            out = core.usage_today()
        elif self.path == "/poll":
            out = [{"type": "reminder", "text": n}
                   for n in core.due_reminders()]
            while not events.empty():
                out.append(events.get())
        self.send(json.dumps(out).encode())


def main():
    core.client = core.make_client()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/#{TOKEN}"
    print("HOMMIE AI is running. Ctrl+C to stop.\n" + url)
    if os.name == "nt":
        subprocess.Popen(f'start msedge --app="{url}"', shell=True)
    else:
        webbrowser.open(url)
    server.serve_forever()


if __name__ == "__main__":
    main()