#!/usr/bin/env python3
"""Render a Markdown file as one plain, self-contained web page.

Usage: md-html.py [--no-source] FILE.md > DIR/index.html

Used for /android/ (from ANDROID.md). The Markdown is rendered by markdown-it (the Debian package
python3-markdown-it), CommonMark plus tables; any HTML written in the file is shown as text, never
used as markup. The page title is the file's first "# " heading. A file tracked in git gets a
SOURCE button in the upper right corner (the site's outlined button, layout.txt) that opens the
file on GitHub, unless --no-source is given (/video/ has none).
"""
import build_python  # first: the venv's Python when this one lacks the build's packages
import datetime
import html
import os
import re
import subprocess
import sys

from markdown_it import MarkdownIt

no_source = "--no-source" in sys.argv[1:]
args = [a for a in sys.argv[1:] if a != "--no-source"]
text = open(args[0], encoding="utf-8").read()
m = re.search(r"^# (.+)$", text, flags=re.M)
title = m.group(1).strip() if m else "multiply.by"

STYLE = """
body { margin: 0 auto; max-width: 52rem; padding: 1rem 16px 3rem; background: #fff; color: #1a1a1a;
  font: 16px/1.55 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; overflow-wrap: anywhere; }
h1, h2, h3 { line-height: 1.25; margin: 1.6em 0 0.5em; }
a { color: #1e40af; }
code { font: 0.9em ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; background: #f3f3f3;
  padding: 0.1em 0.3em; border-radius: 3px; }
pre { background: #f6f6f6; border: 1px solid #e3e3e3; border-radius: 6px; padding: 0.8em 1em;
  overflow-x: auto; font: 0.85em/1.45 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
pre code { background: none; padding: 0; font: inherit; }
table { border-collapse: collapse; margin: 0.5em 0 1em; display: block; overflow-x: auto; }
th, td { border: 1px solid #e3e3e3; padding: 0.3em 0.6em; text-align: left; vertical-align: top; }
th { background: #f6f6f6; }
th.n, td.n { white-space: nowrap; }
td.n { text-align: right; }   /* a number alone never wraps */
table.av { display: table; width: 100%; table-layout: fixed; }   /* a video script: equal columns */
table.av td { overflow-wrap: anywhere; }
.source { display: flex; justify-content: flex-end; }
.menu-button { display: flex; align-items: center; height: 1.75rem; padding: 0 10px;
  border: 1.5px solid #2563eb; border-radius: 0.375rem; background: white; color: #1e40af;
  font-size: 12px; font-weight: bold; letter-spacing: 0.02em; text-decoration: none;
  white-space: nowrap; cursor: pointer; }
.menu-button:hover, .menu-button:focus-visible { background: #eff6ff; }
.source + h1 { margin-top: 0.6em; }
footer { margin-top: 3rem; padding-top: 0.75rem; border-top: 1px solid #e5e7eb; color: #6b7280;
  font-size: 0.8rem; text-align: center; }
@media (prefers-color-scheme: dark) {
  body { background: #161616; color: #e6e6e6; }
  footer { border-color: #333; color: #9ca3af; }
  a { color: #93c5fd; }
  code, pre, th { background: #222; }
  pre, th, td { border-color: #333; }
  .menu-button { background: none; color: #93c5fd; border-color: #60a5fa; }
  .menu-button:hover, .menu-button:focus-visible { background: #1e293b; }
}
"""
# The site's copyright line (as layout.txt's footer), at the end of the page.
FOOTER = (f'<footer>Copyright (c) {datetime.date.today().year} by <a href="https://functional.by" '
          'target="_blank" rel="noreferrer">Functional AI Inc</a>. Published under the '
          '<a href="https://opensource.org/licenses/MIT" target="_blank" rel="noreferrer">MIT '
          'License</a>.</footer>\n')
# SOURCE: the file on GitHub, when it is tracked in git (chat-gpt-local.md is not).
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.relpath(os.path.abspath(args[0]), REPO)
tracked = subprocess.run(["git", "-C", REPO, "ls-files", "--error-unmatch", path],
                         capture_output=True).returncode == 0 and not no_source
SOURCE = (f'<nav class="source"><a class="menu-button" id="source-link" href="https://github.com/'
          f'functional-ai-inc/multiply.by/blob/main/{html.escape(path)}">SOURCE</a></nav>\n'
          if tracked else "")
body = MarkdownIt("commonmark", {"html": False}).enable("table").render(text)
body = re.sub(r"<td>(\d+)</td>", r'<td class="n">\1</td>', body)   # a number
body = re.sub(r"<table>(\s*<thead>\s*<tr>\s*<th>Video</th>\s*<th>Audio</th>\s*</tr>)",
              r'<table class="av">\1', body)   # a Video | Audio script table
body = re.sub(r"<th>(\w{1,6})</th>", r'<th class="n">\1</th>', body)   # a short heading (Time, #) too
sys.stdout.write(
    '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    '<link rel="icon" type="image/svg+xml" href="/icon.svg">\n'
    f"<title>{html.escape(title)}</title>\n<style>{STYLE}</style>\n{SOURCE}{body}{FOOTER}</html>\n")
