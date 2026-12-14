#!/usr/bin/env python3
"""The promo video's script: the Google Doc (until 2026-12-11 a Sheet) that docs/VIDEO.md links to, kept as
docs/video-script.csv and shown as the Script table at the top of the /video/ page.

Usage: video-script.py --fetch [docs/video-script.csv]   the sheet into the CSV
       video-script.py --page docs/VIDEO.md OUT.md        VIDEO.md with the Script table, for /video/

--fetch reads the script (the first Google Docs or Sheets link in VIDEO.md's "The script" section)
through its Markdown (a Doc) or CSV (a Sheet) export, which needs no key: anyone with the link
can view it. The CSV is rewritten only when the sheet changed, so make sees a new date only
then; without the network the old CSV is kept and a warning printed: the build goes on.

--page writes OUT.md: VIDEO.md with a Markdown table made from the CSV's Video and Audio columns
(found by their headings) right under its TABLE heading, above the link to the script (near the
top); make renders it as /video/. VIDEO.md itself has no table (since 2026-12-12; it read as a jumble
in the .txt download). The CSV is the one
snapshot of the script: the Script table and bin/make-video.py both read it.
"""
import csv
import io
import os
import re
import sys
import urllib.request

TABLE = "## Script"
OLD_APPENDIX = "## Appendix: the script"   # where the table was until 2026-12-11; removed
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
CSV_PATH = os.path.join(DOCS, "video-script.csv")
MD_PATH = os.path.join(DOCS, "VIDEO.md")


def sheet(md_path=MD_PATH):
    """The script's source: the first Google Docs or Google Sheets link in VIDEO.md's "Script"
    section (at the top; until 2026-12-12 its "The script" section, still read when there is no
    "Script"), as (edit address, export address, kind). A Doc (the script since 2026-12-11) is read
    as Markdown, its first table with Video and Audio headings; a Sheet as CSV. Point that link
    at another file to use another script."""
    text = open(md_path, encoding="utf-8").read()
    at = text.find("\n" + TABLE + "\n")
    if at < 0:
        at = text.find("\n## The script")
    part = text[at:text.find("\n## ", at + 5)] if at >= 0 else text
    m = re.search(r"https://docs\.google\.com/(document|spreadsheets)/d/([\w-]+)[^\s)]*", part)
    if not m:
        raise SystemExit(f"{md_path}: no Google Docs or Sheets link in its \"Script\" section")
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
    lines = []   # a cell with a line break (e.g. after a bold heading) runs on to the next line
    for line in md.splitlines():
        if lines and lines[-1].lstrip().startswith("|") and not re.search(r"(?<!\\)\|\s*$", lines[-1]):
            lines[-1] = lines[-1].rstrip() + " " + line.strip()
        else:
            lines.append(line)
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


def page(md_path, out_path):
    """VIDEO.md with the Script table right under its "Script" heading, into out_path."""
    def cell(s):
        return " ".join(s.split()).replace("|", "\\|")
    lines = ["| Video | Audio |", "|---|---|"]
    lines += [f"| {cell(src)} | {cell(s)} |" for s, src in rows()]
    table = "\n".join(lines) + "\n"
    text = open(md_path, encoding="utf-8").read()
    at = text.find("\n" + OLD_APPENDIX + "\n")   # where the table was until 2026-12-11
    if at >= 0:
        end = text.find("\n## ", at + 1)
        text = text[:at + 1] + (text[end + 1:] if end >= 0 else "")
    at = text.find("\n" + TABLE + "\n")
    if at < 0:
        raise SystemExit(f"{md_path}: no {TABLE!r} section")
    head = text.find("\n", at + 1) + 1   # right under the heading, above the Doc's link
    new = text[:head] + "\n" + table + "\n" + text[head:].lstrip("\n")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    write_if_changed(out_path, new)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--fetch"]:
        fetch(sys.argv[2] if len(sys.argv) > 2 else CSV_PATH)
    elif sys.argv[1:2] == ["--page"] and len(sys.argv) == 4:
        page(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(__doc__)
