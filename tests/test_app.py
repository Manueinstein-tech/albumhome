import json
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import app as A  # noqa: E402
import fake_takeout as fake  # noqa: E402


class Window(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = A.App()
        self.srv, url = A.serve(self.app)
        self.base = url.split("#")[0]

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def call(self, name, body=None, **head):
        req = urllib.request.Request(self.base + "api/" + name, json.dumps(body or {}).encode(), {"X-Token": self.app.token, **head})
        with urllib.request.urlopen(req) as r:
            return json.load(r)

    def wait(self):
        while (j := self.call("job"))["state"] == "working":
            time.sleep(.05)
        return j

    def test_whole_trip(self):
        d = Path(self.tmp.name)
        self.call("scan", dict(paths=[str(p) for p in fake.write(d / "in")]))
        self.assertEqual(self.wait()["result"]["missing_count"], 1)
        self.call("build", dict(target=str(d / "out"), lang="en", mode="link", expected="2"))
        r = self.wait()["result"]
        self.assertEqual(r["verdict"], "missing")
        self.assertTrue((d / "out/View my photos.html").is_file())
        self.call("verify", dict(path=str(d / "out")))
        v = self.wait()["result"]
        self.assertEqual(v["ok"], v["total"])

    def test_gallery_goes_straight_to_a_browser(self):
        calls = []
        old = A.browsers, A.subprocess.Popen
        A.browsers, A.subprocess.Popen = lambda: [Path("edge.exe")], lambda c, **k: calls.append(c)
        try:
            A.open_path(str(Path(self.tmp.name) / "Ver mis fotos.html"))
        finally:
            A.browsers, A.subprocess.Popen = old
        self.assertEqual(calls[0][:2], ["edge.exe", "--new-window"])
        self.assertTrue(calls[0][2].startswith("file:///") and calls[0][2].endswith("Ver%20mis%20fotos.html"))

    def test_picker_answers_without_a_console(self):
        def fake_run(cmd, **k):
            Path(cmd[-2]).write_text(json.dumps(["C:\\Año nuevo\\a.zip"]), "utf-8")
        old, A.subprocess.run = A.subprocess.run, fake_run
        try:
            self.assertEqual(self.app.do_pick(dict(kind="zips", title="x")), dict(paths=["C:\\Año nuevo\\a.zip"], failed=False))
        finally:
            A.subprocess.run = old

    def test_strangers_stay_out(self):
        for head in ({"X-Token": "no"}, {"Host": "evil.example"}):
            with self.assertRaises(urllib.error.HTTPError) as e:
                self.call("job", **head)
            self.assertEqual(e.exception.code, 403)
            e.exception.close()
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.call("open", dict(path="/etc/passwd"))
        self.assertEqual(e.exception.code, 400)
        e.exception.close()


if __name__ == "__main__":
    unittest.main()
