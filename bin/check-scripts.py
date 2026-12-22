#!/usr/bin/env python3
"""Syntax-check every inline <script> in an HTML page with Chromium's JavaScript engine.

Usage: check-scripts.py PAGE.html
Exits non-zero if any script has a syntax error, so make stops before the page goes live.
Each script is compiled, never run (the DevTools call Runtime.compileScript), through
Playwright's Chromium, the one the screenshots use: no Node.js needed.
"""
import build_python  # first: the venv's Python when this one lacks the build's packages
import re
import sys

from playwright.sync_api import sync_playwright

page_file = sys.argv[1]
html = open(page_file, encoding="utf-8").read()
scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
if not scripts:
    sys.exit(f"{page_file}: no inline <script> found")

failed = False
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    cdp = page.context.new_cdp_session(page)
    cdp.send("Runtime.enable")
    for number, code in enumerate(scripts, 1):
        result = cdp.send("Runtime.compileScript", {
            "expression": code, "sourceURL": f"script-{number}.js", "persistScript": False})
        error = result.get("exceptionDetails")
        if error:
            failed = True
            message = error.get("exception", {}).get("description") or error.get("text", "")
            message = message.splitlines()[0] if message else "syntax error"
            line = error.get("lineNumber", 0) + 1
            column = error.get("columnNumber", 0) + 1
            lines = code.splitlines()
            print(f"{page_file}: script {number} has a syntax error at line {line}, column {column}:",
                  file=sys.stderr)
            if 0 < line <= len(lines):
                print("  " + lines[line - 1].strip()[:200], file=sys.stderr)
            print("  " + message, file=sys.stderr)
    browser.close()

if failed:
    sys.exit(1)
print(f"{page_file}: {len(scripts)} scripts OK")
