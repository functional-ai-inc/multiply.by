#!/usr/bin/env python3
"""Copy the promo video's script, a Google Sheet, into the appendix at the end of docs/VIDEO.md.

Usage: video-script.py [docs/VIDEO.md]

The sheet (SHEET below) is read through its CSV export, which needs no key: anyone with the link
can view it. Everything in VIDEO.md from the line APPENDIX on is replaced by the sheet's rows as a
Markdown table; the file is rewritten only when that changes, so make sees a new date only then.
When the sheet cannot be read (no network), the old appendix is kept and a warning printed: the
build goes on.
"""
import csv
import io
import os
import sys
import urllib.request

SHEET = "1zoAzJbrtwC07F2Gb0EB5oKMCucDmBHTBSEE5nVV1FO8"
EDIT_URL = f"https://docs.google.com/spreadsheets/d/{SHEET}/edit?gid=0#gid=0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET}/export?format=csv&gid=0"
APPENDIX = "## Appendix: the script"

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "VIDEO.md")
text = open(path, encoding="utf-8").read()

try:
    req = urllib.request.Request(CSV_URL, headers={"User-Agent": "multiply.by-build"})
    with urllib.request.urlopen(req, timeout=30) as r:
        rows = list(csv.reader(io.StringIO(r.read().decode("utf-8"))))
except Exception as e:  # keep the old appendix
    print(f"video-script.py: could not read the sheet ({e}); {path} is unchanged", file=sys.stderr)
    sys.exit(0)


def cell(s):
    return " ".join(s.split()).replace("|", "\\|")


# The columns by their headings (the sheet's own "#" column is left out: the table numbers its rows)
names = [c.strip().lower() for c in rows[0]] if rows else []
cols = [names.index(h) if h in names else i for i, h in enumerate(("script", "image source"))]
rows = [[(r[k] if k < len(r) else "") for k in cols] for r in rows]
rows = [r for r in rows if any(c.strip() for c in r)]
head, body = (rows[0], rows[1:]) if rows else (["Script", "Image Source"], [])

lines = [APPENDIX, "",
         f"Made by `make` (`bin/video-script.py`) from the Google Sheet [Multiply.by Promo Video]"
         f"({EDIT_URL}), the script itself: edit the sheet, not this copy.", "",
         "| # | " + " | ".join(cell(c) for c in head) + " |", "|---|---|---|"]
lines += [f"| {i} | " + " | ".join(cell(c) for c in r) + " |" for i, r in enumerate(body, 1)]
appendix = "\n".join(lines) + "\n"

at = text.find("\n" + APPENDIX + "\n")
new = (text[:at + 1] if at >= 0 else text.rstrip("\n") + "\n\n") + appendix
if new != text:
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write(new)
    os.replace(path + ".tmp", path)
    print(f"video-script.py: {path} has the sheet's {len(body)} rows")
