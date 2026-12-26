"""Writes the offline gallery and the report that travel with the copy."""
from __future__ import annotations

import csv
import html
import json
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import core

WEB = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "web"
FILES = {"es": dict(gallery="Ver mis fotos.html", report="Informe.html", missing="Fotos que faltan.csv"),
         "en": dict(gallery="View my photos.html", report="Report.html", missing="Missing photos.csv")}
SHOWN_BY_BROWSERS = {".jpg", ".jpeg", ".jfif", ".png", ".gif", ".webp", ".bmp", ".avif"}

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass


def _picture(src, thumb, preview):
    from PIL import Image, ImageOps
    with Image.open(src) as im:
        big = preview is not None
        if im.format == "JPEG" and not big:
            im.draft("RGB", (640, 640))
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGBA")
            back = Image.new("RGB", im.size, "white")
            back.paste(im, mask=im.getchannel("A"))
            im = back
        thumb.parent.mkdir(parents=True, exist_ok=True)
        if big:
            p = im.copy()
            p.thumbnail((1800, 1800))
            p.save(preview, "JPEG", quality=85)
        im.thumbnail((640, 420))
        im.save(thumb, "JPEG", quality=80)
        return im.width, im.height


def write_gallery(target, lang, progress=None, cancel=None):
    target = Path(target)
    data = core.load_manifest(target)
    lang = data.get("lang", lang)
    home = target / core.DATA
    progress = progress or (lambda **k: None)
    photos = sorted((p for p in data["photos"] if not p["trash"]), key=lambda p: (p["taken"] or "", p["path"]), reverse=True)
    stills = {os.path.splitext(p["path"])[0]: p for p in photos if not p["video"]}

    def work(p):
        if cancel and cancel():
            return
        thumb = home / "thumbs" / p["sha"][:2] / (p["sha"][:20] + ".jpg")
        ext = core.ext_of(p["path"])
        preview = thumb.with_name(p["sha"][:20] + "-l.jpg") if ext not in SHOWN_BY_BROWSERS else None
        if p.get("thumb") and thumb.is_file():
            return
        p["thumb"] = None
        try:
            w, h = _picture(target / p["path"], thumb, preview)
            p["thumb"], p["ratio"] = thumb.relative_to(target).as_posix(), round(w / h, 3)
            p["preview"] = preview.relative_to(target).as_posix() if preview else None
        except Exception:  # a picture nobody can draw still belongs in the gallery
            pass

    todo = [p for p in photos if not p["video"]]
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 2))) as pool:
        for n, _ in enumerate(pool.map(work, todo), 1):
            if n % 10 == 0 or n == len(todo):
                progress(step="gallery", done=n, total=len(todo))
    core._tick(cancel)
    core.save_manifest(target, data)

    albums, people, rows = {}, {}, []
    clips = {}
    for p in photos:
        if p["clip"]:
            still = stills.get(os.path.splitext(p["path"])[0])
            if still:
                clips[still["sha"]] = p["path"]
    for p in photos:
        if p["clip"] and p["path"] in clips.values():
            continue
        rows.append([p["path"], p.get("thumb") or 0, p.get("ratio") or 1.4, p["taken"] or "", int(p["video"]) | p["favorite"] << 1,
                     [albums.setdefault(a, len(albums)) for a in p["albums"]], [people.setdefault(a, len(people)) for a in p["people"]],
                     p["text"], p.get("preview") or 0, clips.get(p["sha"], 0), [p["lat"], p["lon"]] if p["lat"] is not None else 0])
    for f in ("gallery.css", "gallery.js", "inter-regular.woff2", "inter-semibold.woff2"):
        shutil.copyfile(WEB / f, home / f)
    (home / "data.js").write_text("window.PHOTOS=" + json.dumps(dict(lang=lang, albums=list(albums), people=list(people), rows=rows),
                                                             ensure_ascii=False, separators=(",", ":")) + ";", "utf-8")
    page = (WEB / "gallery.html").read_text("utf-8").replace("{lang}", lang).replace("{title}", FILES[lang]["gallery"][:-5])
    out = target / FILES[lang]["gallery"]
    out.write_text(page, "utf-8")
    return out


R = {
    "es": dict(title="Informe de tu copia", ok="No encontré nada que falte", check="No encontré nada que falte, pero falta un dato",
               missing="Todavía no borres tus fotos de Google", ok_p="Encontré todos los archivos que Google dijo que te daría, y volví a leer cada foto copiada desde el disco. Antes de borrar algo en Google, abre unas cuantas fotos y guarda los ZIP o una segunda copia.",
               check_p="No sé cuántos archivos ZIP te dio Google, así que no puedo saber si olvidaste alguno. Compáralo en la página de tu descarga.",
               missing_p="Hay fotos o archivos que no llegaron. Abajo está la lista.", limit="Este informe compara tu copia con lo que Google puso en la descarga. No puede ver tu cuenta, así que no sabría de una foto que Google no mencionó.",
               photos="fotos y videos", dates="fechas recuperadas", places="lugares recuperados", repeated="repetidas que no ocupan doble", year="Año", ph="Fotos", vi="Videos", lost="Faltan", album="Álbum", have="Están",
               albums="Álbumes", years="Por año", list="Lo que falta", parts="Archivos ZIP que faltan", bad="Fotos con error al revisar la copia", undated="Sin fecha", damaged="dañada en el ZIP", listed="Google la nombra, pero no vino", more="La lista completa está en"),
    "en": dict(title="Report on your copy", ok="I found nothing missing", check="I found nothing missing, but one detail is unknown",
               missing="Don’t delete your Google photos yet", ok_p="I found every file Google said it would give you, and read every copied photo back from the disk. Before you delete anything from Google, open a few photos and keep the zips or a second copy.",
               check_p="I don’t know how many zip files Google gave you, so I can’t tell if you forgot one. Compare it with your download page.",
               missing_p="Some photos or files didn’t arrive. The list is below.", limit="This report compares your copy with what Google put in the download. It can’t see your account, so it wouldn’t know about a photo Google never mentioned.",
               photos="photos and videos", dates="dates recovered", places="places recovered", repeated="repeats that take no extra space", year="Year", ph="Photos", vi="Videos", lost="Missing", album="Album", have="Here",
               albums="Albums", years="By year", list="What is missing", parts="Missing zip files", bad="Photos that failed the check", undated="No date", damaged="damaged inside the zip", listed="Google lists it, but it didn’t come", more="The full list is in"),
}


def write_report(r, expected=None):
    lang, t, target = r["lang"], R[r["lang"]], Path(r["target"])
    v = core.verdict(r, expected)
    e = lambda x: html.escape(str(x))
    day = lambda ts: core.local_time(ts)[0].strftime("%Y-%m-%d") if ts is not None else ""
    csv_path = target / FILES[lang]["missing"]
    if r["missing"]:
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow([t["ph"], t["year"], t["albums"]])
            cell = lambda x: "'" + x if x[:1] in "=+-@\t" and x else x  # never a formula
            w.writerows([cell(m["name"]), day(m["taken"]), cell("; ".join(m["albums"]))] for m in r["missing"])
    else:
        csv_path.unlink(missing_ok=True)
    num = lambda n: f"{n:,}".replace(",", " ")
    table = lambda head, rows: "<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td{' class=bad' if i and i == len(row) - 1 and c else ''}>{e(num(c) if isinstance(c, int) else c)}</td>" for i, c in enumerate(row)) + "</tr>" for row in rows) + "</table>"
    parts = list(r["missing_parts"]) + [f"{d} ({t['damaged']})" for d in r["damaged"]]
    if expected and expected > r["parts"] and not parts:
        parts = [f"{r['parts']} / {expected}"]
    body = [f'<header class="{v}"><h1>{e(t[v])}</h1><p>{e(t[v + "_p"])}</p></header><main><ul class="sum">']
    body += [f"<li><b>{num(r[k])}</b> {e(t[x])}</li>" for k, x in (("total", "photos"), ("dates", "dates"), ("places", "places"), ("repeated", "repeated"))] + ["</ul>"]
    if parts:
        body.append(f"<h2>{e(t['parts'])}</h2><ul>" + "".join(f"<li>{e(p)}</li>" for p in parts) + "</ul>")
    if r["missing"]:
        body.append(f"<h2>{e(t['list'])}</h2><ul>" + "".join(
            f"<li><strong>{e(m['name'])}</strong> {e(day(m['taken']))} · {e(t['damaged'] if m.get('why') else t['listed'])}{e(' · ' + ', '.join(m['albums'])) if m['albums'] else ''}</li>" for m in r["missing"][:200]) + "</ul>")
        if len(r["missing"]) > 200:
            body.append(f"<p>{e(t['more'])} “{e(csv_path.name)}”.</p>")
    if r["bad"]:
        body.append(f"<h2>{e(t['bad'])}</h2><ul>" + "".join(f"<li>{e(p)}</li>" for p in r["bad"][:200]) + "</ul>")
    if r["albums"]:
        body.append(f"<h2>{e(t['albums'])}</h2>" + table([t["album"], t["have"], t["lost"]], [[a["title"], a["count"], a["missing"]] for a in r["albums"]]))
    body.append(f"<h2>{e(t['years'])}</h2>" + table([t["year"], t["ph"], t["vi"], t["lost"]], [[y["year"] or t["undated"], y["photos"], y["videos"], y["missing"]] for y in r["years"]]))
    body.append(f'<p class="limit">{e(t["limit"])}</p></main>')
    css = """body{margin:0;font:17px/1.55 system-ui,sans-serif;color:#0f172a}header{padding:48px max(20px,calc(50vw - 440px));background:#0f172a;color:#fff}header.ok{background:#047857}h1{font-size:34px;line-height:1.1;margin:0 0 12px}header p{margin:0;max-width:62ch}main{max-width:880px;margin:auto;padding:28px 20px 60px}h2{font-size:21px;margin:36px 0 10px}.sum{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:12px 36px}.sum b{display:block;font-size:28px}table{border-collapse:collapse;width:100%}td,th{text-align:right;padding:8px 6px;border-bottom:1px solid #e2e8f0;font-variant-numeric:tabular-nums}td:first-child,th:first-child{text-align:left}.bad{color:#b42318;font-weight:600}li{overflow-wrap:anywhere}.limit{margin-top:36px;color:#475569}"""
    out = target / FILES[lang]["report"]
    out.write_text(f'<!DOCTYPE html><html lang="{lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{e(t["title"])}</title><style>{css}</style>' + "".join(body) + "</html>", "utf-8")
    return out
