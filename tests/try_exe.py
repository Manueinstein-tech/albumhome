"""Runs a built AlbumHome from start to finish: python tests/try_exe.py dist/AlbumHome.exe"""
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import fake_takeout as fake

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    d = Path(tmp)
    zips = [str(p) for p in fake.write(d / "in")]
    app = subprocess.Popen([sys.argv[1], "--url-file", str(d / "url")])
    try:
        for _ in range(240):
            if (d / "url").exists() and (d / "url").read_text():
                break
            time.sleep(.25)
        base, token = (d / "url").read_text().split("#")

        def call(name, **body):
            req = urllib.request.Request(base + "api/" + name, json.dumps(body).encode(), {"X-Token": token})
            return json.load(urllib.request.urlopen(req))

        def wait():
            while (j := call("job"))["state"] == "working":
                time.sleep(.2)
            assert j["state"] == "done", j
            return j["result"]

        call("scan", paths=zips)
        assert wait()["missing_count"] == 1
        call("build", target=str(d / "out"), lang="es", mode="link", expected=2)
        r = wait()
        assert (r["verdict"], r["total"], r["dates"], r["bad"]) == ("missing", 20, 18, []), r
        assert len(list((d / "out/_albumhome/thumbs").rglob("*.jpg"))) >= 19
        assert (d / "out/Ver mis fotos.html").is_file()
        print("The built app works")
        call("quit")
        app.wait(20)
    finally:
        app.kill()
