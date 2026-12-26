"""AlbumHome: a small local window (served only to this computer) around core.py."""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import core
import gallery

VERSION = "0.1.0"
WEB = gallery.WEB
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".woff2": "font/woff2", ".svg": "image/svg+xml"}


class App:
    def __init__(self):
        self.token = secrets.token_urlsafe(24)
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.scan = None
        self.result = None
        self.job = dict(state="idle")
        self.allowed = set()  # only what this session made can be opened
        self.seen = time.time()

    def run(self, name, work):
        with self.lock:
            if self.job["state"] == "working":
                raise ValueError("busy")
            self.stop.clear()
            self.job = dict(state="working", job=name, step="", done=0, total=0, started=time.time())

        def go():
            try:
                out = dict(state="done", job=name, result=work())
            except core.Cancelled:
                out = dict(state="cancelled", job=name)
            except core.NotEnoughSpace as e:
                out = dict(state="error", job=name, error="space", need=e.need, free=e.free)
            except PermissionError as e:
                out = dict(state="error", job=name, error="permission", detail=str(e.filename or ""))
            except Exception as e:
                out = dict(state="error", job=name, error="other", detail=f"{type(e).__name__}: {e}")
            self.job = out

        threading.Thread(target=go, daemon=True).start()

    def progress(self, **k):
        self.job.update(k)

    # ---- actions called by the page ----

    def do_start(self, d):
        home = Path.home()
        return dict(version=VERSION, exports=core.find_exports([home / "Downloads", home / "Descargas", home / "Desktop", home / "Escritorio"]),
                    target=str(home / ("Mis fotos de Google" if d.get("lang") == "es" else "My Google photos")))

    def do_pick(self, d):
        me = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.abspath(__file__)]
        kind = d["kind"] if d["kind"] in ("zips", "folder") else "folder"
        with tempfile.TemporaryDirectory() as tmp:  # a windowed .exe has no stdout, so the answer comes in a file
            answer = Path(tmp, "answer.json")
            subprocess.run(me + ["--pick", kind, str(answer), str(d.get("title", ""))[:100]],
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            try:
                return dict(paths=json.loads(answer.read_text("utf-8")), failed=False)
            except (OSError, ValueError):
                return dict(paths=[], failed=True)

    def do_target(self, d):
        t = Path(d["path"])
        if not t.is_absolute():
            raise ValueError("path")
        old = core.load_manifest(t)
        p = t
        while not p.exists() and p != p.parent:
            p = p.parent
        return dict(path=str(t), link=core.can_link(t), free=shutil.disk_usage(p).free, copy=len(old["photos"]) if old else 0,
                    busy=not old and t.is_dir() and any(t.iterdir()))

    def do_scan(self, d):
        def work():
            if self.scan:
                self.scan.close()
            self.scan = None
            s = core.scan(d["paths"], self.progress, self.stop.is_set)
            self.scan = s
            return s.summary()
        self.run("scan", work)

    def do_build(self, d):
        if not self.scan:
            raise ValueError("scan first")
        lang = d["lang"] if d["lang"] in core.TEXT else "en"
        mode = d["mode"] if d["mode"] in ("link", "copy", "list") else "link"
        expected = int(d["expected"]) if d.get("expected") else None

        def work():
            r = core.build(self.scan, d["target"], lang, mode, self.progress, self.stop.is_set)
            files = self.finish(r, lang, expected)
            self.scan.close()
            self.scan = None
            r["missing_count"], r["missing"] = len(r["missing"]), r["missing"][:200]
            return dict(r, verdict=core.verdict(r, expected), expected=expected, files=files)
        self.run("build", work)

    def finish(self, r, lang, expected):
        page = gallery.write_gallery(r["target"], lang, self.progress, self.stop.is_set)
        report = gallery.write_report(r, expected)
        files = dict(gallery=str(page), report=str(report), folder=r["target"])
        self.allowed |= set(files.values())
        return files

    def do_verify(self, d):
        def work():
            v = core.verify(d["path"], self.progress, self.stop.is_set)
            if v is None:
                return dict(none=True)
            self.allowed.add(str(Path(d["path"])))
            return dict(v, path=str(Path(d["path"])), missing=v["missing"][:200], changed=v["changed"][:200], missing_count=len(v["missing"]), changed_count=len(v["changed"]))
        self.run("verify", work)

    def do_job(self, d):
        return self.job

    def do_cancel(self, d):
        self.stop.set()

    def do_open(self, d):
        if d["path"] not in self.allowed:
            raise ValueError("path")
        open_path(d["path"])

    def do_quit(self, d):
        self.stop.set()
        threading.Timer(0.4, lambda: os._exit(0)).start()


def open_path(p):
    if p.endswith(".html"):  # straight to a browser, so Windows doesn't ask which program to use
        for exe in browsers():
            try:
                subprocess.Popen([str(exe), "--new-window", Path(p).as_uri()])
                return
            except OSError:
                continue
    if sys.platform == "win32":
        os.startfile(p)
    elif p.endswith(".html"):
        webbrowser.open(Path(p).as_uri())
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", p])


def handler(app, port):
    hosts = {f"127.0.0.1:{port()}"} if callable(port) else {f"127.0.0.1:{port}"}

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def send(self, code, body, kind="application/json"):
            self.send_response(code)
            for k, v in {"Content-Type": kind, "Content-Length": str(len(body)), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                         "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'", "Referrer-Policy": "no-referrer"}.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def ok_host(self):
            return self.headers.get("Host") in hosts

        def do_GET(self):
            path = self.path.split("?")[0]
            name = "index.html" if path == "/" else path[1:]
            f = WEB / name
            if not self.ok_host() or "/" in name or "\\" in name or f.suffix not in TYPES or not f.is_file():
                return self.send(404, b"{}")
            self.send(200, f.read_bytes(), TYPES[f.suffix])

        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0)
            if not self.ok_host() or size > 2_000_000 or not secrets.compare_digest(self.headers.get("X-Token") or "", app.token):
                self.close_connection = True
                return self.send(403, b"{}")
            app.seen = time.time()
            fn = getattr(app, "do_" + self.path.rsplit("/", 1)[-1], None)
            if not fn:
                return self.send(404, b"{}")
            try:
                out = fn(json.loads(self.rfile.read(size) or b"{}"))
                self.send(200, json.dumps(out if out is not None else {}, ensure_ascii=False).encode())
            except (ValueError, KeyError, TypeError, OSError) as e:
                self.send(400, json.dumps(dict(error=str(e))).encode())
    return H


def serve(app, port=0):
    srv = ThreadingHTTPServer(("127.0.0.1", port), BaseHTTPRequestHandler)
    srv.RequestHandlerClass = handler(app, srv.server_address[1])
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/#{app.token}"


def browsers():
    """Edge and Chrome, where they are usually installed."""
    tries = []
    if sys.platform == "win32":
        for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
            if base:
                tries += [Path(base, "Microsoft/Edge/Application/msedge.exe"), Path(base, "Google/Chrome/Application/chrome.exe")]
    elif sys.platform == "darwin":
        tries = [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"), Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")]
    return [exe for exe in tries if exe.is_file()]


def show(url):
    """A window of its own when Edge or Chrome is there; a normal browser tab otherwise."""
    for exe in browsers():
        try:
            subprocess.Popen([str(exe), f"--app={url}", "--window-size=1120,780"])
            return
        except OSError:
            continue
    webbrowser.open(url)


def pick(kind, answer, title):
    import tkinter
    from tkinter import filedialog
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    if kind == "zips":
        got = filedialog.askopenfilenames(title=title, filetypes=[("Google Takeout", "*.zip")])
    else:
        got = [filedialog.askdirectory(title=title, mustexist=False)]
    Path(answer).write_text(json.dumps([str(Path(x)) for x in got if x]), "utf-8")


def main():
    if len(sys.argv) > 4 and sys.argv[1] == "--pick":
        return pick(*sys.argv[2:5])
    app = App()
    srv, url = serve(app)
    if len(sys.argv) > 2 and sys.argv[1] == "--url-file":  # used by tests/try_exe.py
        Path(sys.argv[2]).write_text(url, "utf-8")
    else:
        show(url)
    while True:  # leave once the window has been gone for a while and no work is running
        time.sleep(5)
        if app.job["state"] != "working" and time.time() - app.seen > 180:
            return


if __name__ == "__main__":
    main()
