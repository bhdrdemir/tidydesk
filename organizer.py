import shutil
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from datetime import datetime
import threading
import sys
import os

# ─────────────────────────────────────────────────────────────────────────────
# CONFIG  (language persisted next to the script)
# ─────────────────────────────────────────────────────────────────────────────
CONFIG_PATH = Path(__file__).parent / "config.json"

def load_lang():
    try:
        return json.loads(CONFIG_PATH.read_text()).get("lang", "en")
    except Exception:
        return "en"

def save_lang(lang):
    CONFIG_PATH.write_text(json.dumps({"lang": lang}))

# ─────────────────────────────────────────────────────────────────────────────
# STRINGS
# ─────────────────────────────────────────────────────────────────────────────
STRINGS = {
    "en": {
        "app_title":        "tidydesk",
        "folder_label":     "Folder:",
        "btn_browse":       "Browse",
        "btn_desktop":      "Desktop",
        "btn_scan":         "Scan  —  Preview Plan",
        "btn_organize":     "Start Organizing",
        "btn_organized":    "Done",
        "btn_undo":         "Undo",
        "col_file":         "File Name",
        "col_dest":         "Destination Folder",
        "col_rule":         "Rule",
        "footer_ready":     "Ready  —  select a folder and click Scan.",
        "footer_found":     "{n} files will be moved",
        "footer_skipped":   "  |  {n} skipped (no extension)",
        "footer_updated":   "{n} files will be moved  (updated)",
        "footer_done":      "{n} files moved  —  click Undo to revert",
        "hdr_found":        "{n} files found",
        "ctx_skip":         "Skip selected",
        "confirm_title":    "Confirm",
        "confirm_msg":      "{n} files will be moved.\nProceed?",
        "done_title":       "Done",
        "done_msg":         "{n} files organized successfully.",
        "done_warn":        "{n} files moved.\n\nErrors:\n{e}",
        "undo_title":       "Undo",
        "undo_msg":         "{n} files will be moved back to their original location. Are you sure?",
        "undo_done":        "All files restored.",
        "undo_err":         "Some errors occurred:\n{e}",
        "err_title":        "Error",
        "err_folder":       "Folder not found:\n{p}",
        "rule_name":        "Name: '{k}'",
        "rule_ext":         "Extension: {e}",
        "rule_unknown":     "Unknown extension",
        "lang_label":       "Language:",
    },
    "tr": {
        "app_title":        "tidydesk",
        "folder_label":     "Klasor:",
        "btn_browse":       "Gozat",
        "btn_desktop":      "Masaustu",
        "btn_scan":         "Tara  —  Plani Goster",
        "btn_organize":     "Duzenleyi Baslat",
        "btn_organized":    "Tamamlandi",
        "btn_undo":         "Geri Al",
        "col_file":         "Dosya Adi",
        "col_dest":         "Hedef Klasor",
        "col_rule":         "Kural",
        "footer_ready":     "Hazir  —  klasor secin, Tara butonuna basin.",
        "footer_found":     "{n} dosya tasinacak",
        "footer_skipped":   "  |  {n} uzantisiz dosya atlandi",
        "footer_updated":   "{n} dosya tasinacak  (guncellendi)",
        "footer_done":      "{n} dosya tasindi  —  geri almak icin 'Geri Al'",
        "hdr_found":        "{n} dosya bulundu",
        "ctx_skip":         "Secilileri Atla",
        "confirm_title":    "Onay",
        "confirm_msg":      "{n} dosya tasinacak.\nDevam?",
        "done_title":       "Tamamlandi",
        "done_msg":         "{n} dosya basariyla duzenlendi.",
        "done_warn":        "{n} dosya tasindi.\n\nHatalar:\n{e}",
        "undo_title":       "Geri Al",
        "undo_msg":         "{n} dosya eski konumuna geri tasinacak. Emin misin?",
        "undo_done":        "Tum dosyalar eski konumlarina tasinди.",
        "undo_err":         "Bazi hatalar olustu:\n{e}",
        "err_title":        "Hata",
        "err_folder":       "Klasor bulunamadi:\n{p}",
        "rule_name":        "Isim: '{k}'",
        "rule_ext":         "Uzanti: {e}",
        "rule_unknown":     "Bilinmeyen uzanti",
        "lang_label":       "Dil:",
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# EXTENSION MAP  (extension -> EN folder name)
# Turkish equivalents are defined separately below
# ─────────────────────────────────────────────────────────────────────────────
EXTENSION_MAP_EN = {
    # Images
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images", ".gif": "Images",
    ".bmp": "Images", ".webp": "Images", ".tiff": "Images", ".tif": "Images",
    ".heic": "Images", ".heif": "Images",
    ".raw": "Raw Photos", ".cr2": "Raw Photos", ".cr3": "Raw Photos",
    ".nef": "Raw Photos", ".arw": "Raw Photos", ".dng": "Raw Photos",
    ".svg": "Vector Graphics", ".ai": "Vector Graphics", ".eps": "Vector Graphics",
    ".ico": "Icons", ".icns": "Icons",
    # Video
    ".mp4": "Videos", ".mov": "Videos", ".avi": "Videos", ".mkv": "Videos",
    ".wmv": "Videos", ".flv": "Videos", ".webm": "Videos", ".m4v": "Videos",
    ".3gp": "Videos", ".mpeg": "Videos", ".mpg": "Videos", ".mts": "Videos",
    # Audio
    ".mp3": "Music", ".wav": "Music", ".flac": "Music", ".aac": "Music",
    ".ogg": "Music", ".m4a": "Music", ".wma": "Music", ".aiff": "Music",
    ".opus": "Music",
    ".mid": "MIDI Files", ".midi": "MIDI Files",
    # Documents
    ".pdf": "PDF Documents", ".doc": "Word Documents", ".docx": "Word Documents",
    ".odt": "Word Documents", ".rtf": "Word Documents",
    ".txt": "Text Files", ".md": "Markdown Files", ".tex": "LaTeX Documents",
    # Spreadsheets
    ".xls": "Excel Spreadsheets", ".xlsx": "Excel Spreadsheets",
    ".xlsm": "Excel Spreadsheets", ".ods": "Excel Spreadsheets",
    ".csv": "CSV Data Files", ".tsv": "CSV Data Files",
    # Presentations
    ".ppt": "Presentations", ".pptx": "Presentations",
    ".odp": "Presentations", ".key": "Presentations",
    # Archives
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives",
    ".tar": "Archives", ".gz": "Archives", ".bz2": "Archives", ".xz": "Archives",
    ".iso": "Disk Images", ".img": "Disk Images", ".dmg": "Disk Images",
    # Executables & Installers
    ".exe": "Programs", ".msi": "Installers",
    ".apk": "Android Apps", ".ipa": "iOS Apps",
    ".deb": "Linux Packages", ".rpm": "Linux Packages",
    ".appimage": "Linux Apps",
    # Scripts
    ".bat": "Scripts", ".cmd": "Scripts",
    ".ps1": "PowerShell Scripts", ".sh": "Shell Scripts",
    ".vbs": "VBScript Files", ".ahk": "AutoHotkey Scripts",
    # Code
    ".py": "Python Code", ".js": "JavaScript Code",
    ".jsx": "React Code", ".tsx": "React Code",
    ".ts": "TypeScript Code",
    ".html": "Web Pages", ".htm": "Web Pages",
    ".css": "CSS Files", ".scss": "CSS Files", ".sass": "CSS Files",
    ".php": "PHP Code", ".java": "Java Code",
    ".class": "Java Compiled", ".jar": "Java Archives",
    ".cpp": "C++ Code", ".cc": "C++ Code", ".cxx": "C++ Code",
    ".c": "C Code", ".h": "C Headers", ".hpp": "C++ Headers",
    ".cs": "CSharp Code", ".go": "Go Code", ".rs": "Rust Code",
    ".rb": "Ruby Code", ".swift": "Swift Code", ".kt": "Kotlin Code",
    ".r": "R Statistics Code", ".m": "MATLAB Code",
    ".ipynb": "Jupyter Notebooks", ".lua": "Lua Code", ".pl": "Perl Code",
    ".sql": "SQL Queries",
    # Data & Config
    ".json": "JSON Data", ".xml": "XML Data",
    ".yaml": "YAML Config", ".yml": "YAML Config",
    ".toml": "TOML Config", ".ini": "Config Files", ".cfg": "Config Files",
    ".env": "Environment Files", ".log": "Log Files",
    # Databases
    ".db": "Databases", ".sqlite": "Databases", ".sqlite3": "Databases",
    ".mdb": "Access Databases", ".accdb": "Access Databases",
    # Design
    ".psd": "Photoshop Files", ".psb": "Photoshop Files",
    ".xcf": "GIMP Files", ".fig": "Figma Files",
    ".sketch": "Sketch Files", ".indd": "InDesign Files",
    ".afdesign": "Affinity Designer", ".afphoto": "Affinity Photo",
    # Engineering & CAD
    ".dwg": "AutoCAD Drawings", ".dxf": "CAD Exchange Files",
    ".dws": "AutoCAD Standards", ".dwt": "AutoCAD Templates",
    ".ifc": "BIM Models", ".rvt": "Revit Projects", ".rfa": "Revit Families",
    ".step": "3D CAD Models", ".stp": "3D CAD Models",
    ".iges": "3D CAD Models", ".igs": "3D CAD Models",
    ".stl": "3D Print Files", ".obj": "3D Models",
    ".fbx": "3D Animation Models", ".3ds": "3D Studio Models",
    ".blend": "Blender Files", ".max": "3ds Max Files",
    ".skp": "SketchUp Models", ".f3d": "Fusion 360 Files",
    ".bak": "Backup Files",
    # Fonts
    ".ttf": "Fonts", ".otf": "Fonts",
    ".woff": "Web Fonts", ".woff2": "Web Fonts",
    # Email
    ".eml": "Email Files", ".msg": "Outlook Messages", ".pst": "Outlook Archives",
    # Shortcuts
    ".lnk": "Shortcuts", ".url": "Shortcuts",
    # Misc
    ".torrent": "Torrent Files", ".ics": "Calendar Files",
    ".vcf": "Contact Files", ".gpx": "GPS Track Files",
}

EXTENSION_MAP_TR = {
    ".jpg": "Gorseller", ".jpeg": "Gorseller", ".png": "Gorseller",
    ".gif": "Gorseller", ".bmp": "Gorseller", ".webp": "Gorseller",
    ".tiff": "Gorseller", ".tif": "Gorseller", ".heic": "Gorseller",
    ".heif": "Gorseller",
    ".raw": "Ham Fotograflar", ".cr2": "Ham Fotograflar", ".cr3": "Ham Fotograflar",
    ".nef": "Ham Fotograflar", ".arw": "Ham Fotograflar", ".dng": "Ham Fotograflar",
    ".svg": "Vektorel Gorseller", ".ai": "Vektorel Gorseller",
    ".eps": "Vektorel Gorseller",
    ".ico": "Ikonlar", ".icns": "Ikonlar",
    ".mp4": "Videolar", ".mov": "Videolar", ".avi": "Videolar",
    ".mkv": "Videolar", ".wmv": "Videolar", ".flv": "Videolar",
    ".webm": "Videolar", ".m4v": "Videolar", ".3gp": "Videolar",
    ".mpeg": "Videolar", ".mpg": "Videolar", ".mts": "Videolar",
    ".mp3": "Muzik", ".wav": "Muzik", ".flac": "Muzik", ".aac": "Muzik",
    ".ogg": "Muzik", ".m4a": "Muzik", ".wma": "Muzik", ".aiff": "Muzik",
    ".opus": "Muzik",
    ".mid": "MIDI Dosyalari", ".midi": "MIDI Dosyalari",
    ".pdf": "PDF Belgeler", ".doc": "Word Belgeler", ".docx": "Word Belgeler",
    ".odt": "Word Belgeler", ".rtf": "Word Belgeler",
    ".txt": "Metin Dosyalari", ".md": "Markdown Dosyalari",
    ".tex": "LaTeX Belgeler",
    ".xls": "Excel Tablolar", ".xlsx": "Excel Tablolar",
    ".xlsm": "Excel Tablolar", ".ods": "Excel Tablolar",
    ".csv": "CSV Veri Dosyalari", ".tsv": "CSV Veri Dosyalari",
    ".ppt": "Sunumlar", ".pptx": "Sunumlar", ".odp": "Sunumlar",
    ".key": "Sunumlar",
    ".zip": "Arsivler", ".rar": "Arsivler", ".7z": "Arsivler",
    ".tar": "Arsivler", ".gz": "Arsivler", ".bz2": "Arsivler",
    ".xz": "Arsivler",
    ".iso": "Disk Imajlari", ".img": "Disk Imajlari", ".dmg": "Disk Imajlari",
    ".exe": "Programlar", ".msi": "Kurulum Dosyalari",
    ".apk": "Android Uygulamalar", ".ipa": "iOS Uygulamalar",
    ".deb": "Linux Paketler", ".rpm": "Linux Paketler",
    ".appimage": "Linux Uygulamalar",
    ".bat": "Betikler", ".cmd": "Betikler",
    ".ps1": "PowerShell Betikleri", ".sh": "Kabuk Betikleri",
    ".vbs": "VBScript Dosyalari", ".ahk": "AutoHotkey Betikleri",
    ".py": "Python Kodlari", ".js": "JavaScript Kodlari",
    ".jsx": "React Kodlari", ".tsx": "React Kodlari",
    ".ts": "TypeScript Kodlari",
    ".html": "Web Sayfalari", ".htm": "Web Sayfalari",
    ".css": "CSS Dosyalari", ".scss": "CSS Dosyalari", ".sass": "CSS Dosyalari",
    ".php": "PHP Kodlari", ".java": "Java Kodlari",
    ".class": "Java Derlenmis", ".jar": "Java Arsivleri",
    ".cpp": "C++ Kodlari", ".cc": "C++ Kodlari", ".cxx": "C++ Kodlari",
    ".c": "C Kodlari", ".h": "C Baslik Dosyalari", ".hpp": "C++ Baslik Dosyalari",
    ".cs": "CSharp Kodlari", ".go": "Go Kodlari", ".rs": "Rust Kodlari",
    ".rb": "Ruby Kodlari", ".swift": "Swift Kodlari", ".kt": "Kotlin Kodlari",
    ".r": "R Istatistik Kodlari", ".m": "MATLAB Kodlari",
    ".ipynb": "Jupyter Notebooks", ".lua": "Lua Kodlari", ".pl": "Perl Kodlari",
    ".sql": "SQL Sorgulari",
    ".json": "JSON Veri", ".xml": "XML Veri",
    ".yaml": "YAML Konfigurasyon", ".yml": "YAML Konfigurasyon",
    ".toml": "TOML Konfigurasyon", ".ini": "Konfigurasyon Dosyalari",
    ".cfg": "Konfigurasyon Dosyalari",
    ".env": "Ortam Degiskenleri", ".log": "Log Dosyalari",
    ".db": "Veritabanlari", ".sqlite": "Veritabanlari",
    ".sqlite3": "Veritabanlari",
    ".mdb": "Access Veritabanlari", ".accdb": "Access Veritabanlari",
    ".psd": "Photoshop Dosyalari", ".psb": "Photoshop Dosyalari",
    ".xcf": "GIMP Dosyalari", ".fig": "Figma Dosyalari",
    ".sketch": "Sketch Dosyalari", ".indd": "InDesign Dosyalari",
    ".afdesign": "Affinity Designer", ".afphoto": "Affinity Photo",
    ".dwg": "AutoCAD Cizimler", ".dxf": "CAD Takas Dosyalari",
    ".dws": "AutoCAD Standartlar", ".dwt": "AutoCAD Sablonlar",
    ".ifc": "BIM Modeller", ".rvt": "Revit Projeler", ".rfa": "Revit Aileler",
    ".step": "3D CAD Modeller", ".stp": "3D CAD Modeller",
    ".iges": "3D CAD Modeller", ".igs": "3D CAD Modeller",
    ".stl": "3D Baski Dosyalari", ".obj": "3D Modeller",
    ".fbx": "3D Animasyon Modeller", ".3ds": "3D Studio Modeller",
    ".blend": "Blender Dosyalari", ".max": "3ds Max Dosyalari",
    ".skp": "SketchUp Modeller", ".f3d": "Fusion 360 Dosyalari",
    ".bak": "Yedek Dosyalar",
    ".ttf": "Yazi Tipleri", ".otf": "Yazi Tipleri",
    ".woff": "Web Yazi Tipleri", ".woff2": "Web Yazi Tipleri",
    ".eml": "E-posta Dosyalari", ".msg": "Outlook Mesajlari",
    ".pst": "Outlook Arsivleri",
    ".lnk": "Kisayollar", ".url": "Kisayollar",
    ".torrent": "Torrent Dosyalari", ".ics": "Takvim Dosyalari",
    ".vcf": "Rehber Dosyalari", ".gpx": "GPS Rota Dosyalari",
}

NAME_RULES_EN = [
    ("invoice",    "Invoices"),
    ("receipt",    "Receipts"),
    ("contract",   "Contracts"),
    ("resume",     "CV"),
    ("project",    "Projects"),
    ("screenshot", "Screenshots"),
    ("backup",     "Backups"),
]

NAME_RULES_TR = [
    ("fatura",     "Faturalar"),
    ("invoice",    "Faturalar"),
    ("sozlesme",   "Sozlesmeler"),
    ("contract",   "Sozlesmeler"),
    ("ozgecmis",   "CV"),
    ("resume",     "CV"),
    ("proje",      "Projeler"),
    ("project",    "Projeler"),
    ("screenshot", "Ekran Goruntuleri"),
    ("ekran",      "Ekran Goruntuleri"),
    ("yedek",      "Yedekler"),
]

# ─────────────────────────────────────────────────────────────────────────────
# COLORS
# ─────────────────────────────────────────────────────────────────────────────
BG     = "#12121a"
PANEL  = "#1c1c28"
BORDER = "#2a2a3d"
FG     = "#e2e2f0"
DIM    = "#6b6b8a"
ACCENT = "#5b7fff"
GREEN  = "#3ddc84"
PURPLE = "#b388ff"


# ─────────────────────────────────────────────────────────────────────────────
# APP
# ─────────────────────────────────────────────────────────────────────────────
class OrganizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.lang = load_lang()
        self.minsize(580, 440)
        self.geometry("920x660")
        self.configure(bg=BG)

        self.target_folder = tk.StringVar(value=str(Path.home() / "Desktop"))
        self.plan      = []
        self.undo_log  = []

        self._styles()
        self._build()
        self._refresh_text()

    # ── helpers ──────────────────────────────────────────────────────────────
    def s(self, key, **kw):
        """Return localised string, optionally formatted."""
        t = STRINGS[self.lang].get(key, key)
        return t.format(**kw) if kw else t

    def _ext_map(self):
        return EXTENSION_MAP_TR if self.lang == "tr" else EXTENSION_MAP_EN

    def _name_rules(self):
        return NAME_RULES_TR if self.lang == "tr" else NAME_RULES_EN

    # ── styles ───────────────────────────────────────────────────────────────
    def _styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TFrame",        background=BG)
        s.configure("TLabel",        background=BG, foreground=FG, font=("Segoe UI", 10))
        s.configure("Treeview",      background=PANEL, foreground=FG,
                    fieldbackground=PANEL, font=("Segoe UI", 9), rowheight=28)
        s.configure("Treeview.Heading", background=BORDER, foreground=DIM,
                    font=("Segoe UI", 9, "bold"), relief="flat")
        s.map("Treeview", background=[("selected", "#2a2a46")],
                          foreground=[("selected", FG)])
        s.configure("Vertical.TScrollbar",   background=PANEL, troughcolor=BG,
                    bordercolor=BG, arrowcolor=DIM, relief="flat", width=10)
        s.configure("Horizontal.TScrollbar", background=PANEL, troughcolor=BG,
                    bordercolor=BG, arrowcolor=DIM, relief="flat", width=10)

    # ── build ─────────────────────────────────────────────────────────────────
    def _build(self):
        self.columnconfigure(0, weight=1)
        for r, w in [(0,0),(1,0),(2,1),(3,0)]:
            self.rowconfigure(r, weight=w)
        self._make_header()
        self._make_controls()
        self._make_tree()
        self._make_footer()

    def _mk_btn(self, parent, text, cmd, bg, fg,
                font=("Segoe UI", 9), pady=6, state="normal"):
        return tk.Button(parent, text=text, command=cmd,
                         bg=bg, fg=fg, relief="flat", font=font,
                         padx=14, pady=pady, cursor="hand2", bd=0,
                         state=state, activebackground=bg, activeforeground=fg)

    def _make_header(self):
        f = tk.Frame(self, bg=BG, padx=20, pady=14)
        f.grid(row=0, column=0, sticky="ew")
        f.columnconfigure(1, weight=1)

        self.lbl_title = tk.Label(f, text="", bg=BG, fg=FG,
                                  font=("Segoe UI", 14, "bold"))
        self.lbl_title.grid(row=0, column=0, sticky="w")

        right = tk.Frame(f, bg=BG)
        right.grid(row=0, column=1, sticky="e")

        # Language toggle
        self.lbl_lang = tk.Label(right, text="", bg=BG, fg=DIM,
                                 font=("Segoe UI", 9))
        self.lbl_lang.pack(side="left", padx=(0, 6))

        self.lang_var = tk.StringVar(value=self.lang)
        lang_menu = ttk.Combobox(right, textvariable=self.lang_var,
                                 values=["en", "tr"], width=4,
                                 state="readonly", font=("Segoe UI", 9))
        lang_menu.pack(side="left", padx=(0, 14))
        lang_menu.bind("<<ComboboxSelected>>", self._on_lang_change)

        self.hdr_status = tk.Label(right, text="", bg=BG, fg=DIM,
                                   font=("Segoe UI", 9))
        self.hdr_status.pack(side="left", padx=(0, 14))

        self.undo_btn = self._mk_btn(right, "", self._undo,
                                     "#261840", PURPLE,
                                     font=("Segoe UI", 9, "bold"), pady=5)
        # shown after organize

    def _make_controls(self):
        f = tk.Frame(self, bg=PANEL, padx=18, pady=12)
        f.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))
        f.columnconfigure(1, weight=1)
        self._ctrl_frame = f

        self.lbl_folder = tk.Label(f, text="", bg=PANEL, fg=DIM,
                                   font=("Segoe UI", 9))
        self.lbl_folder.grid(row=0, column=0, sticky="w", padx=(0, 8))

        entry = tk.Entry(f, textvariable=self.target_folder,
                         bg="#0d0d16", fg=FG, insertbackground=FG,
                         relief="flat", font=("Segoe UI", 10),
                         highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=ACCENT, bd=4)
        entry.grid(row=0, column=1, sticky="ew", ipady=5, padx=(0, 8))

        btns = tk.Frame(f, bg=PANEL)
        btns.grid(row=0, column=2)
        self.btn_browse  = self._mk_btn(btns, "", self._browse,
                                        "#1e1e2e", DIM)
        self.btn_browse.pack(side="left", padx=(0, 6))
        self.btn_desktop = self._mk_btn(btns, "", self._set_desktop,
                                        "#162030", "#6ab0ff")
        self.btn_desktop.pack(side="left")

        tk.Frame(f, bg=BORDER, height=1).grid(
            row=1, column=0, columnspan=3, sticky="ew", pady=10)

        ar = tk.Frame(f, bg=PANEL)
        ar.grid(row=2, column=0, columnspan=3, sticky="ew")
        ar.columnconfigure(0, weight=1)
        ar.columnconfigure(1, weight=1)

        self.scan_btn = self._mk_btn(ar, "", self._scan,
                                     "#182040", "#88aaff",
                                     font=("Segoe UI", 10, "bold"), pady=10)
        self.scan_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.org_btn = self._mk_btn(ar, "", self._confirm_run,
                                    "#0e2018", GREEN,
                                    font=("Segoe UI", 10, "bold"), pady=10,
                                    state="disabled")
        self.org_btn.grid(row=0, column=1, sticky="ew")

    def _make_tree(self):
        wrap = tk.Frame(self, bg=BG)
        wrap.grid(row=2, column=0, sticky="nsew", padx=14)
        wrap.columnconfigure(0, weight=1)
        wrap.rowconfigure(1, weight=1)

        self.lbl_plan = tk.Label(wrap, text="", bg=BG, fg=DIM,
                                 font=("Segoe UI", 9))
        self.lbl_plan.grid(row=0, column=0, sticky="w", pady=(0, 4))

        cols = ("file", "dest", "rule")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings",
                                  selectmode="extended")
        self.tree.column("file", width=340, minwidth=140, stretch=True)
        self.tree.column("dest", width=240, minwidth=100, stretch=True)
        self.tree.column("rule", width=160, minwidth=80,  stretch=True)
        self.tree.tag_configure("done", foreground=GREEN)

        vsb = ttk.Scrollbar(wrap, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=1, column=0, sticky="nsew")
        vsb.grid(row=1, column=1, sticky="ns")
        hsb.grid(row=2, column=0, sticky="ew")

        self.ctx = tk.Menu(self, tearoff=0, bg=PANEL, fg=FG,
                           activebackground="#2a2a46", font=("Segoe UI", 9))
        self.tree.bind("<Button-3>",
            lambda e: self.ctx.post(e.x_root, e.y_root)
            if self.tree.selection() else None)

    def _make_footer(self):
        self.footer = tk.Label(self, text="", bg="#0d0d16", fg=DIM,
                               font=("Segoe UI", 8), anchor="w",
                               padx=16, pady=7)
        self.footer.grid(row=3, column=0, sticky="ew")

    # ── language ─────────────────────────────────────────────────────────────
    def _on_lang_change(self, _=None):
        new = self.lang_var.get()
        if new != self.lang:
            self.lang = new
            save_lang(new)
            self._refresh_text()
            # re-scan to update folder names in plan
            if self.plan:
                self._scan()

    def _refresh_text(self):
        self.title(self.s("app_title"))
        self.lbl_title.config(text=self.s("app_title"))
        self.lbl_lang.config(text=self.s("lang_label"))
        self.lbl_folder.config(text=self.s("folder_label"))
        self.btn_browse.config(text=self.s("btn_browse"))
        self.btn_desktop.config(text=self.s("btn_desktop"))
        self.scan_btn.config(text=self.s("btn_scan"))
        self.footer.config(text=self.s("footer_ready"))
        # tree headings
        self.tree.heading("file", text=self.s("col_file"))
        self.tree.heading("dest", text=self.s("col_dest"))
        self.tree.heading("rule", text=self.s("col_rule"))
        # context menu
        self.ctx.delete(0, "end")
        self.ctx.add_command(label=self.s("ctx_skip"), command=self._skip)
        # undo / org buttons (only update text if already placed)
        self.undo_btn.config(text=self.s("btn_undo"))
        current_org = self.org_btn.cget("state")
        label = self.s("btn_organized") if self.undo_log else self.s("btn_organize")
        self.org_btn.config(text=label)
        # plan label
        self.lbl_plan.config(text=self.s("col_dest") if False else "")

    # ── folder ───────────────────────────────────────────────────────────────
    def _browse(self):
        d = filedialog.askdirectory()
        if d:
            self.target_folder.set(d)

    def _set_desktop(self):
        self.target_folder.set(str(Path.home() / "Desktop"))

    # ── classify ──────────────────────────────────────────────────────────────
    def _classify(self, path: Path):
        """
        Returns (dest_folder_name, rule_label) or (None, None).
        Only shutil.move() is used — file contents are never read or modified.
        .lnk shortcut targets remain intact after moving.
        """
        name_lower = path.name.lower()
        for kw, folder in self._name_rules():
            if kw in name_lower:
                return folder, self.s("rule_name", k=kw.strip())
        ext = path.suffix.lower()
        if ext in self._ext_map():
            return self._ext_map()[ext], self.s("rule_ext", e=ext)
        if ext:
            return f"{ext.lstrip('.').upper()} Files", self.s("rule_unknown")
        return None, None

    # ── scan ──────────────────────────────────────────────────────────────────
    def _scan(self):
        folder = Path(self.target_folder.get())
        if not folder.exists():
            messagebox.showerror(self.s("err_title"), self.s("err_folder", p=folder))
            return
        self.plan.clear()
        self.tree.delete(*self.tree.get_children())

        files = [f for f in folder.iterdir()
                 if f.is_file() and not f.name.startswith(".")]
        no_ext = 0
        for f in files:
            dest, rule = self._classify(f)
            if dest:
                self.plan.append((f, dest))
                self.tree.insert("", "end", values=(f.name, dest, rule))
            else:
                no_ext += 1

        n = len(self.plan)
        msg = self.s("footer_found", n=n)
        if no_ext:
            msg += self.s("footer_skipped", n=no_ext)
        self.footer.config(text=msg)
        self.hdr_status.config(text=self.s("hdr_found", n=n))
        self.org_btn.config(
            state="normal" if n > 0 else "disabled",
            text=self.s("btn_organize"),
            bg="#0e2018"
        )

    # ── skip ──────────────────────────────────────────────────────────────────
    def _skip(self):
        for iid in self.tree.selection():
            name = self.tree.item(iid, "values")[0]
            self.plan = [(p, d) for p, d in self.plan if p.name != name]
            self.tree.delete(iid)
        self.footer.config(text=self.s("footer_updated", n=len(self.plan)))

    # ── organize ──────────────────────────────────────────────────────────────
    def _confirm_run(self):
        n = len(self.plan)
        if messagebox.askyesno(self.s("confirm_title"),
                               self.s("confirm_msg", n=n), icon="question"):
            self.org_btn.config(state="disabled")
            self.scan_btn.config(state="disabled")
            threading.Thread(target=self._do_organize, daemon=True).start()

    def _do_organize(self):
        folder = Path(self.target_folder.get())
        self.undo_log.clear()
        errors = []
        children = self.tree.get_children()

        for i, (src, dest_name) in enumerate(self.plan):
            dest_dir  = folder / dest_name
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest_path = dest_dir / src.name
            if dest_path.exists():
                ts = datetime.now().strftime("%H%M%S")
                dest_path = dest_dir / f"{src.stem}_{ts}{src.suffix}"
            try:
                shutil.move(str(src), str(dest_path))
                self.undo_log.append((dest_path, src))
                if i < len(children):
                    iid = children[i]
                    self.after(0, lambda x=iid: self.tree.item(x, tags=("done",)))
            except Exception as e:
                errors.append(f"{src.name}: {e}")

        self.after(0, self._finish, errors)

    def _finish(self, errors):
        self.scan_btn.config(state="normal")
        n = len(self.undo_log)
        if errors:
            messagebox.showwarning(self.s("done_title"),
                self.s("done_warn", n=n, e="\n".join(errors)))
        else:
            messagebox.showinfo(self.s("done_title"), self.s("done_msg", n=n))
        self.footer.config(text=self.s("footer_done", n=n))
        self.org_btn.config(text=self.s("btn_organized"), bg="#0a140e")
        self.undo_btn.pack(side="left", padx=(0, 14))

    # ── undo ──────────────────────────────────────────────────────────────────
    def _undo(self):
        if not self.undo_log:
            return
        if not messagebox.askyesno(self.s("undo_title"),
                                   self.s("undo_msg", n=len(self.undo_log))):
            return
        errors = []
        for dest, src in self.undo_log:
            try:
                shutil.move(str(dest), str(src))
            except Exception as e:
                errors.append(f"{dest.name}: {e}")
        self.undo_log.clear()
        self.undo_btn.pack_forget()
        self.org_btn.config(text=self.s("btn_organize"), bg="#0e2018", state="disabled")
        if errors:
            messagebox.showwarning(self.s("undo_title"),
                self.s("undo_err", e="\n".join(errors)))
        else:
            messagebox.showinfo(self.s("undo_title"), self.s("undo_done"))
        self._scan()


if __name__ == "__main__":
    app = OrganizerApp()
    app.mainloop()
