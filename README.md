# tidydesk 1.0.1

**tidydesk** cleans up your Desktop (or any folder) in seconds. It scans, shows you exactly what will move and where, and only acts after you confirm. One click to undo if you change your mind.

![Python](https://img.shields.io/badge/python-3.8+-blue?style=flat-square) ![Platform](https://img.shields.io/badge/platform-Windows-0078d4?style=flat-square&logo=windows) ![License](https://img.shields.io/badge/license-MIT-green?style=flat-square) ![Language](https://img.shields.io/badge/language-EN%20%2F%20TR-orange?style=flat-square)

---

## How it works

1. Pick a folder (defaults to your Desktop)
2. Click **Scan** — tidydesk shows a full preview of every file and where it's going
3. Right-click any row and skip files you want to leave alone
4. Click **Start Organizing**
5. Changed your mind? Hit **Undo**

Nothing moves until you say so.

---

## Features

- **Preview before action** — see the full plan before a single file moves
- **Skip individual files** — right-click any row to remove it from the plan
- **Undo** — one button restores everything to its original location
- **172 supported extensions** — images, video, audio, documents, code, CAD/engineering files, design files, archives, fonts, email, shortcuts, and more
- **Unknown extensions** — files with unrecognized extensions get their own folder (`XYZ Files`) so nothing is left behind
- **EN / TR** — switch language from the dropdown at any time; preference is saved
- **No third-party dependencies** — standard library only

---

## Supported file types

| Category | Extensions |
|---|---|
| Images | jpg, png, gif, webp, heic, raw, cr2, nef, svg, ai, eps |
| Video | mp4, mov, mkv, avi, wmv, flv, webm |
| Audio | mp3, flac, wav, aac, ogg, m4a, opus |
| Documents | pdf, docx, txt, md, rtf, tex |
| Spreadsheets | xlsx, csv, ods |
| Presentations | pptx, key, odp |
| Archives | zip, rar, 7z, tar, gz, iso |
| Code | py, js, ts, cpp, c, cs, go, rs, java, php, rb, swift, kt, lua |
| Data / Config | json, yaml, xml, toml, ini, log, env |
| Engineering / CAD | dwg, dxf, ifc, rvt, step, stl, obj, blend, skp, f3d |
| Design | psd, xcf, fig, sketch, indd, afdesign, afphoto |
| Databases | db, sqlite, mdb, accdb |
| Fonts | ttf, otf, woff, woff2 |
| Email | eml, msg, pst |
| Shortcuts | lnk, url |
| And more | torrent, ics, vcf, gpx, apk, bat, ps1 … |

---

## Installation

**Requirements:** Windows 10/11 · Python 3.8+ ([python.org](https://python.org/downloads) — check "Add Python to PATH" during install)

```
1. Download this repo  (Code → Download ZIP)
2. Extract the ZIP
3. Double-click setup.bat
4. Choose your language when prompted
5. Open "tidydesk" from your Desktop shortcut
```

No pip installs, no admin rights needed.

---

## Safety

Files are moved with Python's `shutil.move()` — only the location changes. File contents are never opened, read, or modified. Windows shortcuts (`.lnk`) keep their original target paths after being moved.

---

## License

MIT
