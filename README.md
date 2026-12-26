# AlbumHome

**Bring your Google photos home, with their dates, places and albums. And know if any are missing.**

**[Download for Windows](https://github.com/Manueinstein-tech/albumhome/releases/latest/download/AlbumHome.exe)** · [Website and video](https://manueinstein-tech.github.io/albumhome/en/) · [Español](README.es.md)

[![Your albums in the offline gallery](docs/media/how-en.jpg)](https://manueinstein-tech.github.io/albumhome/en/#use)

AlbumHome reads the zip files from [Google Takeout](https://takeout.google.com) and builds a clean copy on your computer.

> **Early version (0.1).** Tested on Windows with a real export of 950 photos. Keep a second copy before you delete anything from Google.

## What you get

- Every photo once, by year and month, and also inside its albums. On NTFS, APFS and ext4 disks albums take no extra space.
- Dates and places written back into JPEG files, without touching the picture itself.
- A report: missing zip parts, damaged files, and photos Google lists but never sent, album by album.
- An offline gallery you open with a double click: timeline, albums, people, favorites, search.
- A check you can run years later to find photos that were damaged or lost.

Your photos never leave your computer, and Google's files are only read.

## Run it

Windows: open `AlbumHome.exe`. It isn't signed, so Windows may warn you: press **More info**, then **Run anyway**. Its SHA-256 is next to it in [Releases](https://github.com/Manueinstein-tech/albumhome/releases).

From source, on Windows, macOS or Linux: `pip install -r requirements.txt`, then `python app.py`. Needs Python 3.11 or later.

## What it can't do

- It can't see your Google account. It only knows about photos named in the download.
- PNG, HEIC and video files keep the data they already have and get the right file date, but nothing is written inside them. The same goes for JPEG files holding private camera data.
- Album order you arranged by hand, comments and likes are not kept.

## Tests

`python -m unittest discover -s tests`

MIT license. Not affiliated with Google.
