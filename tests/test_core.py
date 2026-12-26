import hashlib
import io
import json
import os
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import core  # noqa: E402
import fake_takeout as fake  # noqa: E402
import piexif  # noqa: E402
from PIL import Image  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.old_tz = os.environ.get("TZ")
        if hasattr(time, "tzset"):
            os.environ["TZ"] = "America/Lima"
            time.tzset()
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()
        if hasattr(time, "tzset"):
            os.environ.pop("TZ") if self.old_tz is None else os.environ.update(TZ=self.old_tz)
            time.tzset()

    def run_all(self, paths=None, out="Mis fotos", **k):
        s = core.scan(paths or fake.write(self.dir / "in"))
        try:
            return s, core.build(s, self.dir / out, **k)
        finally:
            s.close()

    def files(self, folder):
        return sorted(p.relative_to(self.dir / "Mis fotos").as_posix() for p in (self.dir / "Mis fotos" / folder).rglob("*") if p.is_file())


class Copy(Base):
    def test_everything_lands_where_it_should(self):
        before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in fake.write(self.dir / "in")}
        s, r = self.run_all(list(before))
        self.assertEqual(before, {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in before}, "sources changed")
        dated = self.files("Por fecha")
        for want in ("Por fecha/2023/2023-07/IMG_0001.jpg", "Por fecha/2023/2023-09/IMG_0001.jpg", "Por fecha/1968/1968-05/escaneo.jpg",
                     "Por fecha/2023/2023-01/IMG-20230115-WA0007.jpg", "Por fecha/2024/2024-02/PXL_6-editado.jpg",
                     "Por fecha/2024/2024-03/IMG_7.JPG", "Por fecha/2024/2024-03/IMG_7.MP4",
                     "Por fecha/2023/2023-08/Screenshot_20230801-101112_una_app_con_nombre_larguisimo.jpg"):
            self.assertIn(want, dated)
        self.assertFalse(any("logo" in f for f in self.files(".")))
        self.assertEqual(self.files("Papelera"), ["Papelera/borrosa.jpg"])
        self.assertEqual(r["total"], len(dated))
        self.assertEqual(r["undated"], 0)
        self.assertEqual(r["bad"], [])

    def test_albums(self):
        _, r = self.run_all()
        rows = {a["title"]: a for a in r["albums"]}
        self.assertEqual(rows["Viaje a Cusco"], dict(title="Viaje a Cusco", count=10, missing=1))
        self.assertEqual(rows["Familia"]["count"], 1)
        self.assertEqual(len(self.files("Álbumes/Viaje a Cusco")), 10)
        # Title from metadata.json, with a character Windows forbids; one photo came only as a json.
        self.assertEqual(self.files("Álbumes/Cumpleaños de mamá_ 60 años"),
                         ["Álbumes/Cumpleaños de mamá_ 60 años/PXL_6.jpg", "Álbumes/Cumpleaños de mamá_ 60 años/torta.png"])
        self.assertEqual(self.files("Álbumes/Favoritas"), ["Álbumes/Favoritas/IMG_0001.jpg"])

    @unittest.skipUnless(core.can_link(tempfile.gettempdir()), "disk without links")
    def test_albums_take_no_extra_space(self):
        self.run_all()
        d = self.dir / "Mis fotos"
        self.assertTrue(os.path.samefile(d / "Por fecha/2023/2023-07/IMG_0001.jpg", d / "Álbumes/Familia/IMG_0001.jpg"))

    def test_album_modes_without_links(self):
        self.run_all(albums="copy")
        d = self.dir / "Mis fotos"
        self.assertFalse(os.path.samefile(d / "Por fecha/2023/2023-07/IMG_0001.jpg", d / "Álbumes/Familia/IMG_0001.jpg"))
        s, _ = self.run_all(out="lista", albums="list")
        self.assertEqual((self.dir / "lista/Álbumes/Familia/Fotos de este álbum.txt").read_text("utf-8"), "Por fecha/2023/2023-07/IMG_0001.jpg\n")

    def test_dates_and_places_go_inside_without_touching_pixels(self):
        self.run_all()
        f = self.dir / "Mis fotos/Por fecha/2023/2023-07/IMG_0001.jpg"
        ex = piexif.load(str(f))
        self.assertEqual(ex["Exif"][piexif.ExifIFD.DateTimeOriginal], b"2023:07:14 11:20:00")
        self.assertEqual(ex["Exif"][piexif.ExifIFD.OffsetTimeOriginal], b"-05:00")
        self.assertEqual(ex["GPS"][piexif.GPSIFD.GPSLatitudeRef], b"S")
        self.assertEqual(ex["GPS"][piexif.GPSIFD.GPSLatitude][:2], ((13, 1), (30, 1)))
        self.assertEqual(Image.open(f).tobytes(), Image.open(io.BytesIO(fake.jpeg(1))).tobytes())
        self.assertEqual(time.strftime("%Y-%m-%d %H:%M", time.localtime(f.stat().st_mtime)), "2023-07-14 11:20")

    def test_good_files_are_not_rewritten(self):
        from datetime import datetime
        self.run_all()
        self.assertEqual((self.dir / "Mis fotos/Por fecha/2024/2024-01/PXL_4.jpg").read_bytes(), fake.jpeg(4, datetime(2024, 1, 5, 9, 30)))

    def test_camera_maker_data_is_left_alone(self):
        ex = {"0th": {}, "Exif": {piexif.ExifIFD.MakerNote: b"secret"}, "GPS": {}, "1st": {}}
        b = io.BytesIO()
        fake.picture(9).save(b, "JPEG", exif=piexif.dump(ex))
        z = self.dir / "a.zip"
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("Takeout/Google Photos/Photos from 2020/a.jpg", b.getvalue())
            f.writestr("Takeout/Google Photos/Photos from 2020/a.jpg.json", fake.sidecar("a.jpg", __import__("datetime").datetime(2020, 5, 5, 12)))
        _, r = self.run_all([z])
        self.assertEqual(r["file_date_only"], 1)
        self.assertEqual((self.dir / "Mis fotos/Por fecha/2020/2020-05/a.jpg").read_bytes(), b.getvalue())


class Check(Base):
    def test_says_what_is_missing(self):
        _, r = self.run_all()
        self.assertEqual([m["name"] for m in r["missing"]], ["IMG_0099.jpg"])
        self.assertEqual(r["missing"][0]["albums"], ["Viaje a Cusco"])
        self.assertEqual(core.verdict(r, 2), "missing")

    def test_verdicts(self):
        r = dict(missing=[], missing_parts=[], damaged=[], bad=[], parts=2)
        self.assertEqual(core.verdict(r), "check")
        self.assertEqual(core.verdict(r, 2), "ok")
        self.assertEqual(core.verdict(r, 3), "missing")

    def test_missing_part_and_broken_zip(self):
        paths = fake.write(self.dir / "in", parts=(1, 2, 3), extra=[(3, "Takeout/x.html", b"x")])
        paths[1].unlink()
        s = core.scan([paths[0], paths[2]])
        self.assertEqual(s.missing_parts, [f"takeout-{fake.STAMP}-1-002.zip"])
        s.close()
        whole = paths[0].read_bytes()
        paths[0].write_bytes(whole[:len(whole) // 2])
        s = core.scan([paths[0]])
        self.assertEqual(s.damaged, [paths[0].name])
        s.close()

    def test_damaged_photo_inside_a_good_zip(self):
        p = fake.write(self.dir / "in")[0]
        raw = bytearray(p.read_bytes())
        at = raw.find(fake.jpeg(4, __import__("datetime").datetime(2024, 1, 5, 9, 30))[:-1])
        raw[at + 9000] ^= 255
        p.write_bytes(raw)
        _, r = self.run_all([p])
        self.assertIn(("PXL_4.jpg", "damaged"), [(m["name"], m.get("why")) for m in r["missing"]])
        self.assertNotIn("Por fecha/2024/2024-01/PXL_4.jpg", self.files("Por fecha"))

    def test_adding_the_part_that_was_missing(self):
        paths = fake.write(self.dir / "in")
        _, first = self.run_all(paths[:1])
        _, both = self.run_all(paths)
        self.assertEqual(both["old"], first["total"])
        _, again = self.run_all(paths)
        self.assertEqual((again["new"], again["total"]), (0, both["total"]))
        self.assertFalse([f for f in self.files(".") if "(2)" in f])
        _, clean = self.run_all(paths, out="otra")
        self.assertEqual(again["repeated"], clean["repeated"])

    def test_finding_rot_later(self):
        self.run_all()
        d = self.dir / "Mis fotos"
        self.assertEqual(core.verify(d)["changed"], [])
        f = d / "Por fecha/2023/2023-09/IMG_0001.jpg"
        raw = bytearray(f.read_bytes())
        raw[5000] ^= 1
        f.write_bytes(raw)
        (d / "Por fecha/2024/2024-01/PXL_4.jpg").unlink()
        v = core.verify(d)
        self.assertEqual(v["changed"], ["Por fecha/2023/2023-09/IMG_0001.jpg"])
        self.assertEqual(v["missing"], ["Por fecha/2024/2024-01/PXL_4.jpg"])

    def test_cancel_then_continue(self):
        s = core.scan(fake.write(self.dir / "in"))
        calls = []
        with self.assertRaises(core.Cancelled):
            core.build(s, self.dir / "Mis fotos", cancel=lambda: calls.append(1) or len(calls) > 30)
        r = core.build(s, self.dir / "Mis fotos")
        s.close()
        self.assertGreater(r["old"], 0)
        _, clean = self.run_all(out="otra")
        self.assertEqual(r["total"], clean["total"])

    def test_not_google_photos(self):
        z = self.dir / "x.zip"
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("Takeout/Drive/a.jpg", fake.jpeg(1))
        s = core.scan([z])
        self.assertFalse(s.is_photos)
        s.close()

    def test_unzipped_folder(self):
        for p in fake.write(self.dir / "in"):
            with zipfile.ZipFile(p) as z:
                z.extractall(self.dir / "abierto")
        _, r = self.run_all([self.dir / "abierto"])
        _, z = self.run_all(out="otra")
        self.assertEqual((r["total"], r["albums"]), (z["total"], z["albums"]))

    def test_finds_exports_and_ignores_second_downloads(self):
        d = self.dir / "in"
        p = fake.write(d)[0]
        (d / (p.stem + " (1).zip")).write_bytes(b"half")
        (d / "otra cosa.zip").write_bytes(b"x")
        found = core.find_exports([d, self.dir / "no existe"])
        self.assertEqual([len(x["files"]) for x in found], [2])
        self.assertIn(str(p), found[0]["files"])


class Names(unittest.TestCase):
    def test_names(self):
        self.assertEqual(core.safe_name('a:b?.jpg'), "a_b_.jpg")
        self.assertEqual(core.safe_name("CON.jpg"), "_CON.jpg")
        self.assertNotIn("/", core.safe_name("../../x"))
        self.assertEqual(core.safe_name("..."), "_")
        self.assertEqual(core.date_from_name("IMG_20230801_101112.jpg").isoformat(), "2023-08-01T10:11:12")
        self.assertIsNone(core.date_from_name("123456789012345.jpg"))

    def test_before_1970(self):
        self.assertEqual(core.local_time(-51000000)[0].year, 1968)


if __name__ == "__main__":
    unittest.main()
