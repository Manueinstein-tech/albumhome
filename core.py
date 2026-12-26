"""Reads Google Photos exports (Takeout) and builds a checked copy on disk.

Sources are only ever read. Nothing here deletes, moves or changes them.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import time
import unicodedata
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

IMAGES = {".jpg", ".jpeg", ".jfif", ".png", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".heic", ".heif", ".avif",
          ".dng", ".cr2", ".cr3", ".nef", ".arw", ".orf", ".rw2", ".raf"}
VIDEOS = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".3gp", ".3g2", ".mpg", ".mpeg", ".wmv", ".webm", ".mts", ".m2ts", ".mp", ".mv"}
MEDIA = IMAGES | VIDEOS
SUPPLEMENTAL = ".supplemental-metadata"
EDITED = ("-edited", "-editado", "-editada", "-ha editado", "-modifié", "-bearbeitet", "-modificato", "-bewerkt", "-edytowane")
YEAR_FOLDER = re.compile(r"^(?:photos from|fotos de|fotos del|fotos von|fotos aus|photos de|photos de l'année|foto dal|foto del|foto's uit|zdjęcia z)\s+(\d{4})$", re.I)
TRASH = {"trash", "bin", "papelera", "lixeira", "lixo", "papierkorb", "corbeille", "cestino"}
ARCHIVE = {"archive", "archivo", "arquivo", "archiv", "archivio"}
PHOTO_ROOTS = {"google photos", "google fotos", "google foto", "google фото"}
PART = re.compile(r"^takeout-(\d{8}T\d{6}Z)-(?:(\d+)-)?(\d{3,})(?:\s?\(\d+\))?\.zip$", re.I)
DATA = "_albumhome"
MANIFEST = "copy.json"
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class Cancelled(Exception):
    pass


class NotEnoughSpace(Exception):
    def __init__(self, need, free):
        super().__init__(f"need {need}, free {free}")
        self.need, self.free = need, free


# ---------- sources ----------

@dataclass(eq=False)
class Entry:
    source: "ZipSource | FolderSource"
    path: str
    size: int
    order: int = 0
    ref: object = None

    @property
    def name(self):
        return self.path.rsplit("/", 1)[-1]

    def open(self):
        return self.source.open(self)


class ZipSource:
    def __init__(self, path):
        self.path = Path(path)
        m = PART.match(self.path.name)
        self.export = m[1] if m else self.path.stem
        self.series = (m[1], m[2] or "") if m else None
        self.part = int(m[3]) if m else None
        self.zip = zipfile.ZipFile(self.path)

    def entries(self):
        for i in self.zip.infolist():
            if not i.is_dir():
                yield Entry(self, i.filename.replace("\\", "/"), i.file_size, i.header_offset, i)

    def open(self, entry):
        return self.zip.open(entry.ref)

    def close(self):
        self.zip.close()


class FolderSource:
    series = part = None

    def __init__(self, path):
        self.path = Path(path)
        self.export = str(self.path)

    def entries(self):
        base = self.path.parent if self.path.name else self.path
        for root, dirs, files in os.walk(self.path):
            dirs[:] = sorted(d for d in dirs if d != DATA)
            for f in sorted(files):
                p = Path(root, f)
                try:
                    yield Entry(self, p.relative_to(base).as_posix(), p.stat().st_size, 0, p)
                except OSError:
                    continue

    def open(self, entry):
        return open(entry.ref, "rb")

    def close(self):
        pass


def find_exports(folders):
    """Takeout zips lying around, newest export first."""
    found = {}
    for folder in folders:
        try:
            names = list(Path(folder).iterdir())
        except OSError:
            continue
        for p in names:
            m = PART.match(p.name)
            if m and p.is_file():
                key = (m[1], m[2] or "", int(m[3]))
                # "file (1).zip" is a second download of the same part: keep the bigger one.
                if key not in found or p.stat().st_size > found[key].stat().st_size:
                    found[key] = p
    groups = defaultdict(list)
    for key in sorted(found):
        groups[key[0]].append(found[key])
    return [dict(export=k, files=[str(p) for p in v], size=sum(p.stat().st_size for p in v))
            for k, v in sorted(groups.items(), reverse=True)]


# ---------- names ----------

def split_counter(stem):
    m = re.match(r"^(.*)\((\d+)\)$", stem)
    return (m[1], int(m[2])) if m else (stem, 0)


def json_target(name):
    """'IMG_1.jpg.supplemental-meta(2).json' -> ('IMG_1.jpg', 2). Google cuts these names short."""
    base, n = split_counter(name[:-5])
    options = [base]
    for k in range(len(SUPPLEMENTAL), 0, -1):
        if base.endswith(SUPPLEMENTAL[:k]):
            options.append(base[:-k])
            break
    return options, n


def media_key(name):
    stem, ext = os.path.splitext(name)
    stem, n = split_counter(stem)
    return stem, ext, n


def safe_name(name, limit=120):
    name = unicodedata.normalize("NFC", name)
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip().rstrip(". ")
    stem, ext = os.path.splitext(name)
    if len(ext) > 10:
        stem, ext = name, ""
    if re.match(r"^(con|prn|aux|nul|com\d|lpt\d)$", stem, re.I):
        stem = "_" + stem
    return (stem[:limit].rstrip(". ") or "_") + ext


# ---------- metadata ----------

@dataclass
class Meta:
    title: str = ""
    taken: float | None = None
    lat: float | None = None
    lon: float | None = None
    text: str = ""
    people: list = field(default_factory=list)
    favorite: bool = False
    trashed: bool = False


def parse_meta(d):
    try:
        taken = float(d["photoTakenTime"]["timestamp"])
    except (KeyError, TypeError, ValueError):
        taken = None
    lat = lon = None
    for k in ("geoData", "geoDataExif"):
        g = d.get(k) or {}
        try:
            a, b = float(g.get("latitude") or 0), float(g.get("longitude") or 0)
        except (TypeError, ValueError):
            continue
        if (a or b) and abs(a) <= 90 and abs(b) <= 180:
            lat, lon = a, b
            break
    people = [p["name"] for p in d.get("people") or [] if isinstance(p, dict) and p.get("name")]
    return Meta(str(d.get("title") or ""), taken, lat, lon, str(d.get("description") or ""), people,
                bool(d.get("favorited")), bool(d.get("trashed")))


def date_from_name(name):
    m = re.search(r"(?<!\d)((?:19|20)\d\d)[-_]?(0[1-9]|1[0-2])[-_]?([0-2]\d|3[01])(?:[-_ T.]*([01]\d|2[0-3])[-_.]?([0-5]\d)[-_.]?([0-5]\d))?(?!\d{5})", name)
    if not m:
        return None
    y, mo, d, h, mi, s = (int(x) if x else 0 for x in m.groups())
    try:
        return datetime(y, mo, d, h or (0 if m[4] else 12), mi, s)
    except ValueError:
        return None


def local_time(ts):
    """Naive local time plus UTC offset. Works before 1970, where Windows' own calls fail."""
    utc = EPOCH + timedelta(seconds=ts)
    try:
        loc = utc.astimezone()
    except (OSError, OverflowError, ValueError):
        loc = utc.astimezone(datetime.now().astimezone().tzinfo)
    return loc.replace(tzinfo=None), loc.utcoffset()


# ---------- scan ----------

@dataclass(eq=False)
class Folder:
    key: tuple
    name: str
    title: str = ""
    kind: str = "album"  # album, year, archive, trash
    media: dict = field(default_factory=dict)
    jsons: list = field(default_factory=list)


@dataclass(eq=False)
class Item:
    entry: Entry
    folder: Folder
    meta: Meta | None = None
    main: "Item | None" = None  # the still photo this clip belongs to
    photo: dict | None = None
    edited: bool = False


@dataclass
class Scan:
    sources: list = field(default_factory=list)
    damaged: list = field(default_factory=list)
    parts: list = field(default_factory=list)
    missing_parts: list = field(default_factory=list)
    folders: list = field(default_factory=list)
    items: list = field(default_factory=list)
    missing: list = field(default_factory=list)      # Google listed it, no file came
    by_json: list = field(default_factory=list)      # (folder, Item): in the album only as a .json
    no_meta: int = 0
    size: int = 0
    unique: int = 0  # bytes once repeats are left out
    is_photos: bool = True

    def close(self):
        for s in self.sources:
            s.close()

    def summary(self):
        kinds = Counter("video" if ext_of(i.entry.name) in VIDEOS else "photo" for i in self.items)
        return dict(photos=kinds["photo"], videos=kinds["video"], files=len(self.items), size=self.size,
                    parts=[dict(name=s.path.name, ok=True) for s in self.sources] + [dict(name=n, ok=False) for n in self.damaged],
                    missing_parts=self.missing_parts, missing=self.missing[:500], missing_count=len(self.missing),
                    no_meta=self.no_meta, is_photos=self.is_photos,
                    albums=[dict(title=f.title, count=len(f.media) + sum(1 for g, _ in self.by_json if g is f))
                            for f in self.folders if f.kind == "album" and (f.media or any(g is f for g, _ in self.by_json))])


def ext_of(name):
    return os.path.splitext(name)[1].lower()


def _tick(cancel):
    if cancel and cancel():
        raise Cancelled


def scan(paths, progress=None, cancel=None):
    """Look inside the zips without unpacking them. Pairs every photo with its data."""
    s = Scan()
    progress = progress or (lambda **k: None)
    seen_parts = {}
    for p in paths:
        _tick(cancel)
        p = Path(p)
        if p.is_dir():
            s.sources.append(FolderSource(p))
            continue
        try:
            z = ZipSource(p)
        except (zipfile.BadZipFile, OSError):
            s.damaged.append(p.name)
            continue
        if z.series and (z.series, z.part) in seen_parts:
            z.close()
            continue
        seen_parts[z.series, z.part] = True
        s.sources.append(z)
    series = defaultdict(set)
    for (key, n) in seen_parts:
        if key:
            series[key].add(n)
    for name in s.damaged:
        m = PART.match(name)
        if m:
            series[m[1], m[2] or ""].add(int(m[3]))
    for (stamp, mid), nums in sorted(series.items()):
        for n in range(1, max(nums)):
            if n not in nums:
                s.missing_parts.append(f"takeout-{stamp}-{mid + '-' if mid else ''}{n:03d}.zip")

    folders, roots = {}, set()
    jsons = []
    for src in s.sources:
        for e in src.entries():
            parts = e.path.split("/")
            low = [x.lower() for x in parts]
            if "takeout" in low[:-1]:
                parts = parts[low.index("takeout") + 1:]
            if len(parts) < 2:
                continue
            root = parts[-3] if len(parts) >= 3 else ""
            key = (src.export, root, parts[-2])
            is_json = e.name.lower().endswith(".json")
            if not is_json and ext_of(e.name) not in MEDIA:
                continue
            f = folders.setdefault(key, Folder(key, parts[-2]))
            if is_json:
                jsons.append((e, f))
            else:
                f.media.setdefault(e.name, Item(e, f))
    total = len(jsons)
    for n, (e, f) in enumerate(jsons):
        if n % 200 == 0:
            _tick(cancel)
            progress(step="scan", done=n, total=total)
        if e.size > 5_000_000:
            continue
        try:
            with e.open() as fh:
                d = json.loads(fh.read().decode("utf-8-sig"))
        except (ValueError, OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError):
            continue
        if not isinstance(d, dict):
            continue
        if "photoTakenTime" in d:
            f.jsons.append((e.name, parse_meta(d)))
            roots.add(f.key[:2])
        elif "title" in d and re.match(r"^(metadata|metadatos|metadaten|métadonnées|metadati|metadados)(\(\d+\))?\.json$", e.name, re.I):
            f.title = str(d["title"]).strip()

    keep = [f for f in folders.values() if f.key[:2] in roots or f.key[1].lower() in PHOTO_ROOTS]
    s.is_photos = bool(keep)
    titles = Counter()
    for f in sorted(keep, key=lambda f: f.key):
        low = f.name.lower()
        if YEAR_FOLDER.match(f.name):
            f.kind = "year"
        elif low in TRASH:
            f.kind = "trash"
        elif low in ARCHIVE and not f.title:
            f.kind = "archive"
        else:
            f.title = f.title or f.name
            titles[f.key[0], f.title] += 1  # two albums may share a title inside one export
            n = titles[f.key[0], f.title]
            if n > 1:
                f.title += f" ({n})"
        _match(f, s)
        s.folders.append(f)

    index = defaultdict(list)
    for f in s.folders:
        for i in f.media.values():
            s.items.append(i)
            s.size += i.entry.size
            if i.meta:
                index[i.meta.title.lower(), i.meta.taken].append(i)
            elif f.kind != "trash":
                s.no_meta += 1
    once = {}
    for i in s.items:
        e = i.entry
        once[(e.size, e.ref.CRC) if isinstance(e.source, ZipSource) else id(e)] = e.size
    s.unique = sum(once.values())
    lost = {}
    for f in s.folders:
        for name, m in f.jsons:
            twin = index.get((m.title.lower(), m.taken))
            if twin:
                if f.kind == "album":
                    s.by_json.append((f, twin[0]))
            elif f.kind != "trash":
                k = (m.title.lower(), m.taken)
                row = lost.setdefault(k, dict(name=m.title or name[:-5], taken=m.taken, albums=[]))
                if f.kind == "album" and f.title not in row["albums"]:
                    row["albums"].append(f.title)
    s.missing = sorted(lost.values(), key=lambda r: (r["taken"] or 0, r["name"]))
    return s


def _match(folder, s):
    """Pair files with their .json. What is left in folder.jsons has no file here."""
    media = folder.media
    exact, cut, used = {}, [], set()
    for idx, (name, m) in enumerate(folder.jsons):
        options, n = json_target(name)
        for base in options:
            exact.setdefault((base, n), idx)
        cut.append((options[-1], n, idx))

    def claim(item, idx):
        item.meta = folder.jsons[idx][1]
        used.add(idx)

    later = []
    for name, item in media.items():
        stem, ext, n = media_key(name)
        idx = exact.get((stem + ext, n))
        if idx is None:
            idx = exact.get((name, 0))
        if idx is None and len(stem + ext) > 40:
            hits = [(b, i) for b, k, i in cut if k == n and len(b) >= 40 and (stem + ext).startswith(b)]
            by_title = [h for h in hits if folder.jsons[h[1]][1].title == stem + ext]
            hits = by_title or hits
            idx = max(hits)[1] if hits else None
        if idx is None:
            later.append((name, item))
        else:
            claim(item, idx)
    stems = {}
    for name, item in media.items():
        if ext_of(name) in IMAGES and item.meta:
            stem, _, n = media_key(name)
            stems.setdefault((stem, n), item)
    for name, item in later:
        stem, ext, n = media_key(name)
        low = stem.lower()
        for suffix in EDITED:
            # The edited copy uses the data of the original.
            hit = re.search(re.escape(suffix) + r"(?:\((\d+)\))?$", low)
            if hit:
                base = stem[:hit.start()]
                k = int(hit[1]) if hit[1] else n
                other = exact.get((base + ext, k), exact.get((base + ext, 0)))
                item.edited = True
                if other is None:
                    pair = stems.get((base, k))
                    item.meta = pair.meta if pair else None
                else:
                    claim(item, other)
                break
        if item.meta is None and ext.lower() in VIDEOS:
            pair = stems.get((stem, n))
            if pair is None and os.path.splitext(stem)[1].lower() in IMAGES:
                pair = media.get(stem)
            if pair and pair.meta:
                item.meta, item.main = pair.meta, pair
    folder.jsons = [j for i, j in enumerate(folder.jsons) if i not in used]


# ---------- dates and EXIF ----------

def read_exif(path):
    """(naive datetime or None, has GPS, piexif dict or None)"""
    import piexif
    try:
        ex = piexif.load(str(path))
    except Exception:
        return None, False, None
    when = None
    for ifd, tag in (("Exif", piexif.ExifIFD.DateTimeOriginal), ("Exif", piexif.ExifIFD.DateTimeDigitized)):
        raw = ex.get(ifd, {}).get(tag)
        try:
            when = datetime.strptime(raw.decode("ascii")[:19], "%Y:%m:%d %H:%M:%S")
            break
        except (AttributeError, ValueError, UnicodeDecodeError):
            continue
    return when, bool(ex.get("GPS", {}).get(piexif.GPSIFD.GPSLatitude)), ex


def _dms(v):
    v = abs(v)
    d = int(v)
    m = int((v - d) * 60)
    return ((d, 1), (m, 1), (round(((v - d) * 60 - m) * 60 * 10000), 10000))


def write_exif(path, when, offset, meta, exif, set_date, set_gps):
    """Adds what is missing to a JPEG without touching its pixels. True if written."""
    import piexif
    ex = exif or {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}}
    if ex.get("Exif", {}).get(piexif.ExifIFD.MakerNote):
        return False  # rewriting would break the camera maker's private data
    if set_date:
        text = when.strftime("%Y:%m:%d %H:%M:%S").encode()
        ex["Exif"][piexif.ExifIFD.DateTimeOriginal] = text
        ex["Exif"][piexif.ExifIFD.DateTimeDigitized] = text
        if offset is not None:
            mins = int(offset.total_seconds() // 60)
            ex["Exif"][piexif.ExifIFD.OffsetTimeOriginal] = f"{'-' if mins < 0 else '+'}{abs(mins) // 60:02d}:{abs(mins) % 60:02d}".encode()
    if set_gps:
        ex["GPS"].update({piexif.GPSIFD.GPSLatitudeRef: b"S" if meta.lat < 0 else b"N", piexif.GPSIFD.GPSLatitude: _dms(meta.lat),
                          piexif.GPSIFD.GPSLongitudeRef: b"W" if meta.lon < 0 else b"E", piexif.GPSIFD.GPSLongitude: _dms(meta.lon)})
    if meta and meta.text and not ex["0th"].get(piexif.ImageIFD.ImageDescription):
        ex["0th"][piexif.ImageIFD.ImageDescription] = meta.text.encode("utf-8")
    tmp = path.with_name(path.name + ".exif")
    try:
        piexif.insert(piexif.dump(ex), str(path), str(tmp))
        if tmp.stat().st_size < path.stat().st_size * 0.9:
            raise ValueError("file shrank")
        os.replace(tmp, path)
        return True
    except Exception:
        tmp.unlink(missing_ok=True)
        return False


def set_file_date(path, when):
    try:
        ts = when.timestamp()
    except (OSError, OverflowError, ValueError):
        ts = (when - datetime(1970, 1, 1)).total_seconds()
    try:
        os.utime(path, (ts, ts))
    except (OSError, OverflowError, ValueError):
        return
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            k = ctypes.WinDLL("kernel32", use_last_error=True)
            k.CreateFileW.restype = wintypes.HANDLE
            k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
            k.SetFileTime.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.FILETIME), wintypes.LPVOID, wintypes.LPVOID]
            k.CloseHandle.argtypes = [wintypes.HANDLE]
            h = k.CreateFileW(str(path), 0x100, 7, None, 3, 0x02000000, None)
            if h and h != wintypes.HANDLE(-1).value:
                v = int(ts * 10_000_000) + 116444736000000000
                k.SetFileTime(h, ctypes.byref(wintypes.FILETIME(v & 0xFFFFFFFF, v >> 32)), None, None)
                k.CloseHandle(h)
        except Exception:
            pass


# ---------- copy ----------

TEXT = {
    "es": dict(by_date="Por fecha", albums="Álbumes", favorites="Favoritas", undated="Sin fecha", trash="Papelera", list="Fotos de este álbum.txt"),
    "en": dict(by_date="By date", albums="Albums", favorites="Favorites", undated="No date", trash="Trash", list="Photos in this album.txt"),
}


def can_link(folder):
    """Can this disk show one file in two folders? NTFS yes, most USB sticks no."""
    folder = Path(folder)
    while not folder.exists():
        folder = folder.parent
    a, b = folder / f".ah{os.getpid()}a", folder / f".ah{os.getpid()}b"
    try:
        a.write_bytes(b"x")
        os.link(a, b)
        return True
    except (OSError, NotImplementedError, AttributeError):
        return False
    finally:
        for p in (a, b):
            try:
                p.unlink()
            except OSError:
                pass


def sha_of(fh, cancel=None, out=None, moved=None):
    h = hashlib.sha256()
    while chunk := fh.read(1 << 20):
        _tick(cancel)
        h.update(chunk)
        if out:
            out.write(chunk)
        if moved:
            moved(len(chunk))
    return h.hexdigest()


def load_manifest(target):
    try:
        d = json.loads((Path(target) / DATA / MANIFEST).read_text("utf-8"))
        return d if isinstance(d.get("photos"), list) else None
    except (OSError, ValueError, AttributeError):
        return None


def save_manifest(target, data):
    p = Path(target) / DATA / MANIFEST
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
    os.replace(tmp, p)


class Namer:
    """Free file names, ignoring case as Windows does."""

    def __init__(self):
        self.used = defaultdict(set)

    def add(self, folder, name):
        self.used[str(folder).lower()].add(name.lower())

    def free(self, folder, name):
        taken = self.used[str(folder).lower()]
        stem, ext = os.path.splitext(name)
        n, out = 1, name
        while out.lower() in taken or os.path.lexists(os.path.join(folder, out)):
            n += 1
            out = f"{stem} ({n}){ext}"
        taken.add(out.lower())
        return out


def build(s, target, lang="es", albums="link", progress=None, cancel=None):
    """Copy every photo once, put it in its albums, then read everything back from disk."""
    t = TEXT[lang]
    target = Path(target)
    progress = progress or (lambda **k: None)
    old = load_manifest(target) or {}
    if old.get("lang") in TEXT:
        t = TEXT[lang := old["lang"]]  # keep one set of folder names per copy
    photos = {p["sha"]: p for p in old.get("photos", []) if (target / p["path"]).is_file()}
    need = max(0, s.unique - sum(p["src_size"] for p in photos.values()))
    if albums == "copy":
        need += sum(i.entry.size for i in s.items if i.folder.kind == "album")
    probe = target
    while not probe.exists():
        probe = probe.parent
    free = shutil.disk_usage(probe).free
    if need and need * 1.05 + 50_000_000 > free:
        raise NotEnoughSpace(int(need * 1.05 + 50_000_000), free)
    target.mkdir(parents=True, exist_ok=True)
    names = Namer()
    for p in photos.values():
        d, n = os.path.split(p["path"])
        names.add(target / d, n)
    stats = Counter(old=len(photos))
    errors, sizes = [], {p["src_size"] for p in photos.values()}
    seen = set()
    done = 0
    total = s.size
    manifest = dict(version=1, lang=lang, created=old.get("created") or time.time(), photos=[])

    def moved(n):
        nonlocal done
        done += n
        progress(step="copy", done=done, total=total, files=stats["files"], count=len(s.items))

    def checkpoint():
        manifest["photos"] = list(photos.values())
        save_manifest(target, manifest)

    queue = sorted(s.items, key=lambda i: (i.main is not None, str(i.entry.source.path), i.entry.order))
    try:
        for i in queue:
            _tick(cancel)
            stats["files"] += 1
            e = i.entry
            tmp = target / DATA / "copying.tmp"
            tmp.parent.mkdir(exist_ok=True)
            try:
                known = e.size in sizes
                if known:  # maybe a repeat: read it first, write only if new
                    with e.open() as fh:
                        sha = sha_of(fh, cancel, moved=moved)
                if not known or sha not in photos:
                    with e.open() as fh, open(tmp, "wb") as out:
                        sha = sha_of(fh, cancel, out, None if known else moved)
            except (zipfile.BadZipFile, OSError, EOFError, RuntimeError, NotImplementedError, zipfile.zlib.error) as err:
                if isinstance(err, OSError) and getattr(err, "errno", None) == 28:
                    raise NotEnoughSpace(need, shutil.disk_usage(target).free)
                errors.append(dict(name=e.name, taken=i.meta.taken if i.meta else None, why="damaged",
                                   albums=[i.folder.title] if i.folder.kind == "album" else []))
                continue
            sizes.add(e.size)
            p = photos.get(sha)
            if p is None:
                p = _place(i, sha, tmp, target, t, names, stats)
                photos[sha] = p
                if stats["new"] % 200 == 0:
                    checkpoint()
            else:
                stats["repeated"] += sha in seen
                tmp.unlink(missing_ok=True)
                if i.meta:
                    p["favorite"] = p["favorite"] or i.meta.favorite
                    p["people"] = p["people"] or i.meta.people
            i.photo = p
            seen.add(sha)
            if i.folder.kind == "album" and i.folder.title not in p["albums"]:
                p["albums"].append(i.folder.title)
        for f, i in s.by_json:
            if i.photo and f.title not in i.photo["albums"]:
                i.photo["albums"].append(f.title)
        checkpoint()
        _albums(photos, target, t, albums, stats, progress, cancel)
        checkpoint()
        bad = verify(target, progress, cancel, manifest)
    except Cancelled:
        checkpoint()
        raise
    finally:
        (target / DATA / "copying.tmp").unlink(missing_ok=True)

    missing = [m for m in s.missing] + errors
    # An album knows how many it should have: the ones that came plus the ones Google only listed.
    rows = Counter(a for p in photos.values() for a in p["albums"])
    lost = Counter(a for m in missing for a in m["albums"])
    album_rows = [dict(title=a, count=rows[a], missing=lost[a]) for a in sorted(set(rows) | set(lost), key=str.lower)]
    years = defaultdict(lambda: dict(photos=0, videos=0, missing=0))
    for p in photos.values():
        if not p["trash"]:
            years[(p["taken"] or "")[:4]]["videos" if p["video"] else "photos"] += 1
    for m in missing:
        years[str(local_time(m["taken"])[0].year) if m["taken"] is not None else ""]["missing"] += 1
    return dict(target=str(target), lang=lang, new=stats["new"], old=stats["old"], repeated=stats["repeated"],
                total=sum(1 for p in photos.values() if not p["trash"]), trash=sum(1 for p in photos.values() if p["trash"]),
                videos=sum(1 for p in photos.values() if p["video"] and not p["trash"]),
                dates=stats["dates"], places=stats["places"], undated=stats["undated"], corrected=stats["corrected"],
                file_date_only=stats["file_date_only"], links=stats["links"], copies=stats["copies"],
                missing=missing, missing_parts=s.missing_parts, damaged=s.damaged, parts=len([x for x in s.sources if x.part]) ,
                bad=bad["missing"] + bad["changed"], albums=album_rows, album_mode=albums,
                years=[dict(year=y, **years[y]) for y in sorted(years, reverse=True)], when=time.time())


def _place(i, sha, tmp, target, t, names, stats):
    m, e = i.meta, i.entry
    ext = ext_of(e.name)
    jpeg = ext in (".jpg", ".jpeg", ".jfif")
    taken, gps, exif = read_exif(tmp) if jpeg else (None, False, None)
    google, offset = local_time(m.taken) if m and m.taken is not None else (None, None)
    corrected = bool(taken and google and abs(taken - google) > timedelta(hours=26))
    when = google if corrected or not taken else taken
    guessed = None
    if when is None:
        when = guessed = date_from_name(e.name)
    if when is None:
        stats["undated"] += 1
    trash = i.folder.kind == "trash" or bool(m and m.trashed)
    if trash:
        folder = Path(t["trash"])
    elif when:
        folder = Path(t["by_date"], f"{when.year:04d}", f"{when.year:04d}-{when.month:02d}")
    else:
        folder = Path(t["by_date"], t["undated"])
    name = safe_name(m.title if m and i.main is None and not i.edited and ext_of(m.title) == ext else e.name)
    if i.main and i.main.photo:  # keep a live photo and its clip side by side with one name
        folder = Path(i.main.photo["path"]).parent
        name = Path(i.main.photo["path"]).stem + os.path.splitext(e.name)[1]
    (target / folder).mkdir(parents=True, exist_ok=True)
    name = names.free(target / folder, name)
    size = tmp.stat().st_size
    set_date = jpeg and when is not None and (taken is None or corrected)
    set_gps = jpeg and not gps and bool(m and m.lat is not None)
    if set_date or set_gps:
        if write_exif(tmp, when, offset if when is google else None, m, exif, set_date, set_gps):
            stats["dates"] += set_date
            stats["places"] += set_gps
            stats["corrected"] += corrected
        else:
            stats["file_date_only"] += 1
    elif not jpeg and when:
        stats["file_date_only"] += 1
    if when:
        set_file_date(tmp, when)
    with open(tmp, "rb") as fh:
        final = sha_of(fh)
    out = target / folder / name
    os.replace(tmp, out)
    stats["new"] += 1
    return dict(sha=sha, src_size=size, path=(folder / name).as_posix(), out_sha=final, size=out.stat().st_size,
                taken=when.isoformat(timespec="seconds") if when else None, guessed=bool(guessed),
                lat=m.lat if m else None, lon=m.lon if m else None, text=m.text if m else "", people=m.people if m else [],
                favorite=bool(m and m.favorite), video=ext in VIDEOS, clip=i.main is not None, trash=trash,
                albums=[], shown={})


def _albums(photos, target, t, mode, stats, progress, cancel):
    groups = defaultdict(list)
    for p in photos.values():
        if p["trash"]:
            continue
        for a in p["albums"]:
            groups[a].append(p)
        if p["favorite"]:
            groups[None].append(p)
    folders, used = {}, set()
    for a in sorted(groups, key=lambda a: (a is not None, a or "")):
        n, base = 1, safe_name(a if a is not None else t["favorites"], 80)
        name = base
        while name.lower() in used:
            n += 1
            name = f"{base} ({n})"
        used.add(name.lower())
        folders[a] = name
    total = sum(map(len, groups.values()))
    done = 0
    for a, rows in groups.items():
        folder = target / t["albums"] / folders[a]
        folder.mkdir(parents=True, exist_ok=True)
        rows.sort(key=lambda p: (p["taken"] or "9999", p["path"]))
        if mode == "list":
            (folder / t["list"]).write_text("\n".join(p["path"] for p in rows) + "\n", "utf-8")
            continue
        names = Namer()
        for p in rows:
            _tick(cancel)
            done += 1
            progress(step="albums", done=done, total=total)
            key = a if a is not None else ""
            before = p["shown"].get(key)
            if before and (target / before).is_file():
                names.add(folder, os.path.basename(before))
                continue
            src = target / p["path"]
            name = names.free(folder, os.path.basename(p["path"]))
            dst = folder / name
            try:
                if mode != "link":
                    raise OSError
                os.link(src, dst)
                stats["links"] += 1
            except OSError:
                shutil.copy2(src, dst)
                stats["copies"] += 1
            p["shown"][key] = dst.relative_to(target).as_posix()


def verify(target, progress=None, cancel=None, manifest=None):
    """Read every photo of a copy from disk and compare it with its fingerprint."""
    target = Path(target)
    progress = progress or (lambda **k: None)
    data = manifest or load_manifest(target)
    if data is None:
        return None
    out = dict(total=len(data["photos"]), ok=0, missing=[], changed=[], created=data.get("created"))
    size = sum(p["size"] for p in data["photos"])
    done = 0
    for p in data["photos"]:
        _tick(cancel)
        f = target / p["path"]
        try:
            with open(f, "rb") as fh:
                same = sha_of(fh, cancel) == p["out_sha"]
        except OSError:
            out["missing"].append(p["path"])
        else:
            if same:
                out["ok"] += 1
            else:
                out["changed"].append(p["path"])
        done += p["size"]
        progress(step="verify", done=done, total=size)
    return out


def verdict(r, expected=None):
    """What we can honestly say. 'ok' never means more than 'nothing missing in what Google gave you'."""
    short = expected is not None and expected > r["parts"]
    if r["missing"] or r["missing_parts"] or r["damaged"] or r["bad"] or short:
        return "missing"
    return "ok" if expected is not None else "check"
