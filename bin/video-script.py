#!/usr/bin/env python3
"""The promo video's script: the Google Sheet that docs/VIDEO.md links to, kept as
docs/video-script.csv and shown in VIDEO.md's appendix.

Usage: video-script.py --fetch [docs/video-script.csv]   the sheet into the CSV
       video-script.py [docs/VIDEO.md]                     the CSV into VIDEO.md's appendix

--fetch reads the sheet (the first Google Sheets link in VIDEO.md's "The script" section)
through its CSV export, which needs no key: anyone with the
link can view it. The CSV is rewritten only when the sheet changed, so make sees a new date only
then; without the network the old CSV is kept and a warning printed: the build goes on.

Without --fetch, everything in VIDEO.md from the line APPENDIX on is replaced by the CSV's Script
and Image Source columns (found by their headings) as a Markdown table. The CSV is the one
snapshot of the script: the appendix and bin/make-video.py both read it.
"""
import csv
import io
import os
import re
import sys
import urllib.request

APPENDIX = "## Appendix: the script"
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
CSV_PATH = os.path.join(DOCS, "video-script.csv")
MD_PATH = os.path.join(DOCS, "VIDEO.md")


def sheet(md_path=MD_PATH):
    """The script's sheet: the first Google Sheets link in VIDEO.md's "The script" section, as
    (edit address, CSV export address). Point that link at another sheet to use another script."""
    text = open(md_path, encoding="utf-8").read()
    at = text.find("\n## The script")
    part = text[at:text.find("\n## ", at + 5)] if at >= 0 else text
    m = re.search(r"https://docs\.google\.com/spreadsheets/d/([\w-]+)[^\s)]*", part)
    if not m:
        raise SystemExit(f"{md_path}: no Google Sheets link in its \"The script\" section")
    g = re.search(r"[#?&]gid=(\d+)", m[0])
    gid = g[1] if g else "0"
    return (f"https://docs.google.com/spreadsheets/d/{m[1]}/edit?gid={gid}#gid={gid}",
            f"https://docs.google.com/spreadsheets/d/{m[1]}/export?format=csv&gid={gid}")


def write_if_changed(path, text):
    old = open(path, encoding="utf-8", newline="").read() if os.path.exists(path) else None
    if text != old:
        with open(path + ".tmp", "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.replace(path + ".tmp", path)
        return True
    return False


def fetch(path=CSV_PATH, md_path=MD_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        req = urllib.request.Request(sheet(md_path)[1], headers={"User-Agent": "multiply.by-build"})
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode("utf-8")
    except Exception as e:   # keep the old snapshot
        print(f"video-script.py: could not read the sheet ({e}); {path} is unchanged",
              file=sys.stderr)
        return
    if not text.endswith("\n"):
        text += "\n"
    if write_if_changed(path, text):
        print(f"video-script.py: {path} is the sheet as it is now")


def rows(path=CSV_PATH):
    """The script's scenes, (Script, Image Source), from the CSV; empty rows left out."""
    table = list(csv.reader(open(path, encoding="utf-8", newline="")))
    names = [c.strip().lower() for c in table[0]] if table else []
    if "script" not in names or "image source" not in names:
        raise SystemExit(f"{path}: no Script and Image Source headings in the first row")
    a, b = names.index("script"), names.index("image source")
    out = [((r[a] if a < len(r) else "").strip(), (r[b] if b < len(r) else "").strip())
           for r in table[1:]]
    return [r for r in out if r[0] or r[1]]


def appendix(md_path):
    def cell(s):
        return " ".join(s.split()).replace("|", "\\|")
    lines = [APPENDIX, "",
             f"Made by `make` (`bin/video-script.py`) from `docs/video-script.csv`, the snapshot of the"
             f" Google Sheet [the script]({sheet(md_path)[0]}) that the video is built from:"
             f" edit the sheet, not this copy.", "",
             "| # | Script | Image Source |", "|---|---|---|"]
    lines += [f"| {i} | {cell(s)} | {cell(src)} |" for i, (s, src) in enumerate(rows(), 1)]
    text = open(md_path, encoding="utf-8").read()
    at = text.find("\n" + APPENDIX + "\n")
    new = (text[:at + 1] if at >= 0 else text.rstrip("\n") + "\n\n") + "\n".join(lines) + "\n"
    if write_if_changed(md_path, new):
        print(f"video-script.py: {md_path} has the script's {len(lines) - 6} rows")
    else:
        os.utime(md_path)   # up to date with the CSV, for make


if __name__ == "__main__":
    if sys.argv[1:2] == ["--fetch"]:
        fetch(sys.argv[2] if len(sys.argv) > 2 else CSV_PATH)
    else:
        appendix(sys.argv[1] if len(sys.argv) > 1 else os.path.join(DOCS, "VIDEO.md"))
