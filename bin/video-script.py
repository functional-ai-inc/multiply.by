#!/usr/bin/env python3
"""The promo video's script: the Google Doc (until 2026-12-11 a Sheet) that docs/VIDEO.md links to, kept as
docs/video-script.csv and shown as VIDEO.md's Script table, right under its title.

Usage: video-script.py --fetch [docs/video-script.csv]   the sheet into the CSV
       video-script.py [docs/VIDEO.md]                     the CSV into VIDEO.md's Script table

--fetch reads the script (the first Google Docs or Sheets link in VIDEO.md's "The script" section)
through its Markdown (a Doc) or CSV (a Sheet) export, which needs no key: anyone with the link
can view it. The CSV is rewritten only when the sheet changed, so make sees a new date only
then; without the network the old CSV is kept and a warning printed: the build goes on.

Without --fetch, VIDEO.md's section TABLE (from its heading to the next "## " heading) is made
again from the CSV's Script and Image Source columns (found by their headings) as a Markdown table
and put right under the page's title, first thing on the page; the text after it must start with
a "## " heading. The CSV is
the one snapshot of the script: the Script table and bin/make-video.py both read it.
"""
import csv
import io
import os
import re
import sys
import urllib.request

TABLE = "## Script"
OLD_NOTE = "The Script table at the top is made"
OLD_APPENDIX = "## Appendix: the script"   # where the table was until 2026-12-11; removed
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
CSV_PATH = os.path.join(DOCS, "video-script.csv")
MD_PATH = os.path.join(DOCS, "VIDEO.md")


def sheet(md_path=MD_PATH):
    """The script's source: the first Google Docs or Google Sheets link in VIDEO.md's "The script"
    section, as (edit address, export address, kind). A Doc (the script since 2026-12-11) is read
    as Markdown, its first table with Video and Audio headings; a Sheet as CSV. Point that link
    at another file to use another script."""
    text = open(md_path, encoding="utf-8").read()
    at = text.find("\n## The script")
    part = text[at:text.find("\n## ", at + 5)] if at >= 0 else text
    m = re.search(r"https://docs\.google\.com/(document|spreadsheets)/d/([\w-]+)[^\s)]*", part)
    if not m:
        raise SystemExit(f"{md_path}: no Google Docs or Sheets link in its \"The script\" section")
    if m[1] == "document":
        return (f"https://docs.google.com/document/d/{m[2]}/edit",
                f"https://docs.google.com/document/d/{m[2]}/export?format=md", "doc")
    g = re.search(r"[#?&]gid=(\d+)", m[0])
    gid = g[1] if g else "0"
    return (f"https://docs.google.com/spreadsheets/d/{m[2]}/edit?gid={gid}#gid={gid}",
            f"https://docs.google.com/spreadsheets/d/{m[2]}/export?format=csv&gid={gid}", "sheet")


def doc_table(md):
    """The Doc's script table, from its Markdown export, as CSV text: the first table whose
    header row has Video and Audio. Google escapes some characters (\\#, \\*, \\|); they are
    unescaped, and **bold** is kept (an on-screen heading)."""
    lines = md.splitlines()
    def cells(line):
        parts = re.split(r"(?<!\\)\|", line.strip())[1:-1]
        # a link Docs made of an address ([multiply.by/x](http://multiply.by/x)): its words only
        parts = [re.sub(r"\[([^\]]*)\]\([^)\s]*\)", r"\1", c) for c in parts]
        return [re.sub(r"\\([^\w\s])", r"\1", c).strip() for c in parts]
    for k, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        head = [c.lower() for c in cells(line)]
        if "video" in head and "audio" in head:
            out = io.StringIO()
            w = csv.writer(out, lineterminator="\n")
            w.writerow(cells(line))
            for row in lines[k + 1:]:
                if not row.lstrip().startswith("|"):
                    break
                c = cells(row)
                if c and all(re.fullmatch(r":?-+:?", x) for x in c):   # the |---| line
                    continue
                w.writerow(c)
            return out.getvalue()
    raise SystemExit("the script's Doc has no table with Video and Audio headings")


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
        if sheet(md_path)[2] == "doc":
            text = doc_table(text)
    except Exception as e:   # keep the old snapshot
        print(f"video-script.py: could not read the script ({e}); {path} is unchanged",
              file=sys.stderr)
        return
    if not text.endswith("\n"):
        text += "\n"
    if write_if_changed(path, text):
        print(f"video-script.py: {path} is the script as it is now")


def rows(path=CSV_PATH):
    """The script's scenes, (Audio, Video), from the CSV; empty rows left out."""
    table = list(csv.reader(open(path, encoding="utf-8", newline="")))
    names = [c.strip().lower() for c in table[0]] if table else []
    # the standard AV script's headings, Video (what is seen) and Audio (what is heard); the old
    # names, Image Source and Script, still read
    vid = next((names.index(n) for n in ("video", "image source") if n in names), None)
    aud = next((names.index(n) for n in ("audio", "script") if n in names), None)
    if vid is None or aud is None:
        raise SystemExit(f"{path}: no Video and Audio headings in the first row")
    a, b = aud, vid
    out = [((r[a] if a < len(r) else "").strip(), (r[b] if b < len(r) else "").strip())
           for r in table[1:]]
    return [r for r in out if r[0] or r[1]]


def appendix(md_path):   # the old name, kept: make-video.py calls it
    """VIDEO.md's Script table, under the title and its subtitle, made from the CSV."""
    def cell(s):
        return " ".join(s.split()).replace("|", "\\|")
    lines = [TABLE, "", "| Video | Audio |", "|---|---|"]
    lines += [f"| {cell(src)} | {cell(s)} |" for s, src in rows()]
    url, _, kind = sheet(md_path)
    name = "Doc" if kind == "doc" else "Sheet"
    note = (f"The Script table above is made from a [Google {name}]({url}), by `make`"
            f" (`bin/video-script.py`) from a snapshot of the {name} at `docs/video-script.csv`: edit"
            f" the {name}, not this copy.")
    block = "\n".join(lines) + "\n\n" + note + "\n\n"
    text = open(md_path, encoding="utf-8").read()
    old = text.find("\n" + OLD_APPENDIX + "\n")
    if old >= 0:
        text = text[:old].rstrip("\n") + "\n"
    at = text.find("\n" + TABLE + "\n")
    if at >= 0:   # taken out, to go in again right under the title
        end = text.find("\n## ", at + 1)
        text = text[:at + 1] + (text[end + 1:] if end >= 0 else "")
    title = text.find("\n") + 1 if text.startswith("# ") else 0
    # the paragraphs under the title before the first "## " heading (the subtitle) stay above it
    first = text.find("\n## ", title - 1)
    lead = text[title:first + 1 if first >= 0 else title].strip("\n")
    rest = text[first + 1 if first >= 0 else title:].lstrip("\n")
    new = text[:title] + ("\n" if title else "") + (lead + "\n\n" if lead else "") + block + rest
    # the note's old place, the file's last paragraph
    new = "\n".join(l for l in new.rstrip("\n").split("\n") if not l.startswith(OLD_NOTE)) + "\n"
    if write_if_changed(md_path, new):
        print(f"video-script.py: {md_path} has the script's {len(lines) - 4} rows")
    else:
        os.utime(md_path)   # up to date with the CSV, for make

if __name__ == "__main__":
    if sys.argv[1:2] == ["--fetch"]:
        fetch(sys.argv[2] if len(sys.argv) > 2 else CSV_PATH)
    else:
        appendix(sys.argv[1] if len(sys.argv) > 1 else os.path.join(DOCS, "VIDEO.md"))
