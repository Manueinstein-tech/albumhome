"""Draws a made-up Google Photos export with the awkward cases real ones have."""
import io
import json
import math
import random
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import piexif
from PIL import Image, ImageDraw, ImageFilter

STAMP = "20261220T150000Z"


def picture(seed, size=(900, 600)):
    """A little mountain landscape, different for every seed."""
    rnd = random.Random(seed)
    w, h = size
    sky = rnd.choice([((255, 176, 120), (120, 90, 160)), ((150, 205, 245), (235, 245, 250)), ((20, 30, 70), (90, 80, 140)), ((250, 215, 160), (240, 130, 110)), ((110, 180, 220), (250, 235, 200))])
    im = Image.new("RGB", (1, h))
    for y in range(h):
        k = y / h
        im.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(*sky)))
    im = im.resize(size)
    d = ImageDraw.Draw(im)
    x, y, r = rnd.randint(w // 6, w * 5 // 6), rnd.randint(h // 8, h // 3), h // 14
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 248, 220))
    base = rnd.choice([(60, 90, 110), (90, 70, 100), (50, 100, 80), (120, 80, 60)])
    for layer in range(4):
        k = 0.45 + layer * 0.14
        p1, p2, a = rnd.random() * 6, rnd.random() * 6, h * (0.16 - layer * 0.03)
        pts = [(x, h * k + a * math.sin(x / w * (3 + layer) + p1) + a * .5 * math.sin(x / w * 11 + p2)) for x in range(0, w + 8, 8)]
        d.polygon(pts + [(w, h), (0, h)], fill=tuple(int(c * (1.25 - layer * 0.25)) for c in base))
    return im.filter(ImageFilter.GaussianBlur(.6))


def jpeg(seed, exif=None, size=(900, 600)):
    b = io.BytesIO()
    ex = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}}
    if exif:
        ex["Exif"][piexif.ExifIFD.DateTimeOriginal] = exif.strftime("%Y:%m:%d %H:%M:%S").encode()
        picture(seed, size).save(b, "JPEG", quality=88, exif=piexif.dump(ex))
    else:
        picture(seed, size).save(b, "JPEG", quality=88)
    return b.getvalue()


def sidecar(title, when, lat=0.0, lon=0.0, **more):
    ts = int(when.replace(tzinfo=timezone.utc).timestamp())
    return json.dumps({"title": title, "description": more.pop("text", ""), "photoTakenTime": {"timestamp": str(ts)},
                       "geoData": {"latitude": lat, "longitude": lon, "altitude": 0.0}, **more}, ensure_ascii=False).encode()


def cases():
    """[(part, path, bytes)]"""
    R = "Takeout/Google Fotos/"
    y23, y24, y19 = R + "Fotos de 2023/", R + "Fotos de 2024/", R + "Fotos de 2019/"
    cusco, mama, fam = R + "Viaje a Cusco/", R + "Cumpleaños de mamá/", R + "Familia/"
    out = []
    add = lambda part, path, data: out.append((part, path, data))
    d = datetime(2023, 7, 14, 16, 20)
    # 1. No date inside the file, date and place in the json; also in two albums.
    a = jpeg(1)
    add(1, y23 + "IMG_0001.jpg", a)
    add(1, y23 + "IMG_0001.jpg.supplemental-metadata.json", sidecar("IMG_0001.jpg", d, -13.5163, -71.9785, favorited=True, people=[{"name": "Rosa"}], text="Plaza de Armas del Cusco"))
    for alb in (cusco, fam):
        add(1, alb + "IMG_0001.jpg", a)
        add(1, alb + "IMG_0001.jpg.supplemental-metadata.json", sidecar("IMG_0001.jpg", d, -13.5163, -71.9785, favorited=True))
    # 2. Two different pictures with the same name: Google moves the counter.
    add(1, y23 + "IMG_0001(1).jpg", jpeg(2))
    add(2, y23 + "IMG_0001.jpg.supplemental-metadata(1).json", sidecar("IMG_0001.jpg", datetime(2023, 9, 2, 12, 0)))
    # 3. Name cut short.
    long = "Screenshot_20230801-101112_una_app_con_nombre_larguisimo.jpg"
    cut = long[:47]
    add(1, y23 + cut + ".jpg", jpeg(3))
    add(1, y23 + cut[:46] + ".json", sidecar(long, datetime(2023, 8, 1, 15, 11, 12)))
    # 4. Date inside the file agrees: leave the file exactly as it is.
    e = datetime(2024, 1, 5, 9, 30)
    add(1, y24 + "PXL_4.jpg", jpeg(4, e))
    add(1, y24 + "PXL_4.jpg.json", sidecar("PXL_4.jpg", datetime(2024, 1, 5, 14, 30)))
    # 5. The person fixed the date in Google (scanned photo).
    add(1, y19 + "escaneo.jpg", jpeg(5, datetime(2019, 3, 3, 10, 0)))
    add(1, y19 + "escaneo.jpg.supplemental-meta.json", sidecar("escaneo.jpg", datetime(1968, 5, 10, 17, 0), people=[{"name": "Abuelo"}]))
    # 6. Edited copy without its own json.
    add(2, y24 + "PXL_6.jpg", jpeg(6))
    add(2, y24 + "PXL_6-editado.jpg", jpeg(66))
    add(2, y24 + "PXL_6.jpg.supplemental-metadata.json", sidecar("PXL_6.jpg", datetime(2024, 2, 10, 20, 0)))
    # 7. Live photo: the clip has no json.
    add(2, y24 + "IMG_7.JPG", jpeg(7))
    add(2, y24 + "IMG_7.MP4", b"\0\0\0\x18ftypmp42" + b"clip" * 500)
    add(2, y24 + "IMG_7.JPG.supplemental-metadata.json", sidecar("IMG_7.JPG", datetime(2024, 3, 1, 18, 0)))
    # 8. In the album only as a json; the file lives in the year folder.
    add(2, mama + "PXL_6.jpg.supplemental-metadata.json", sidecar("PXL_6.jpg", datetime(2024, 2, 10, 20, 0)))
    add(2, mama + "metadata.json", json.dumps({"title": "Cumpleaños de mamá: 60 años"}).encode())
    add(2, mama + "torta.png", png(8))
    add(2, mama + "torta.png.supplemental-metadata.json", sidecar("torta.png", datetime(2024, 2, 10, 21, 0)))
    # 9. Google lists it but never sent it.
    add(2, cusco + "IMG_0099.jpg.supplemental-metadata.json", sidecar("IMG_0099.jpg", datetime(2023, 7, 15, 12, 0)))
    add(2, y23 + "IMG_0099.jpg.supplemental-metadata.json", sidecar("IMG_0099.jpg", datetime(2023, 7, 15, 12, 0)))
    # 10. No json: date from the name.
    add(2, y23 + "IMG-20230115-WA0007.jpg", jpeg(10))
    # 11. In the bin, and a file that is not from Photos.
    add(2, R + "Papelera/borrosa.jpg", jpeg(11))
    add(2, R + "Papelera/borrosa.jpg.json", sidecar("borrosa.jpg", datetime(2023, 1, 1), trashed=True))
    add(2, "Takeout/Drive/logo.jpg", jpeg(12))
    for n in range(9):  # an ordinary trip
        when = datetime(2023, 7, 14 + n // 3, 10 + n, 5)
        b = jpeg(100 + n)
        for f in (y23, cusco):
            add(1, f"{f}DSC_{n:03d}.jpg", b)
            add(1, f"{f}DSC_{n:03d}.jpg.supplemental-metadata.json", sidecar(f"DSC_{n:03d}.jpg", when, -13.16, -72.54, people=[{"name": "Rosa"}] if n % 2 else []))
    return out


def png(seed):
    b = io.BytesIO()
    picture(seed, (500, 700)).save(b, "PNG")
    return b.getvalue()


def write(folder, parts=(1, 2), extra=()):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for part in parts:
        p = folder / f"takeout-{STAMP}-1-{part:03d}.zip"
        with zipfile.ZipFile(p, "w", zipfile.ZIP_STORED) as z:
            for n, path, data in list(cases()) + list(extra):
                if n == part:
                    z.writestr(path, data)
        paths.append(p)
    return paths


if __name__ == "__main__":
    import sys
    print(*write(sys.argv[1]), sep="\n")
