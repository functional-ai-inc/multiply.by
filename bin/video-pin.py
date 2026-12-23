#!/usr/bin/env python3
"""The commit docs/VIDEO.md takes the video tools from: is it still the right one?

Usage: video-pin.py            a note when the pin is out of date (always exit 0: make runs it)
       video-pin.py --update   put the right commit into docs/VIDEO.md

VIDEO.md ("Getting started") tells an agent to download the video tools from GitHub at ONE commit
(https://raw.githubusercontent.com/functional-ai-inc/multiply.by/COMMIT/bin/NAME.py), not from the
live site, so the files cannot change after a person has read the instructions (since 2026-12-23).
The right commit is the last one that changed any of the tools VIDEO.md names. After a change to a
tool: commit, push, `bin/video-pin.py --update`, commit VIDEO.md, then `make check ONLY=video` in
security/ (the models' answers at /video/security/ are about the pinned files).
Without git (a downloaded copy of the site) it says nothing.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "docs", "VIDEO.md")
PIN = re.compile(r"(https://raw\.githubusercontent\.com/functional-ai-inc/multiply\.by/)([0-9a-f]{40})(/bin/([\w.-]+\.py))")


def git(*args):
    r = subprocess.run(("git", "-C", ROOT) + args, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def main():
    text = open(MD, encoding="utf-8").read()
    pins = PIN.findall(text)
    if not pins:
        sys.exit("video-pin.py: docs/VIDEO.md names no tool at a commit")
    files = sorted({"bin/" + p[3] for p in pins})
    commits = sorted({p[1] for p in pins})
    if git("rev-parse", "--git-dir") is None:
        return  # no git here: nothing to compare with
    notes = []
    if len(commits) > 1:
        notes.append("the tools are taken from %d different commits" % len(commits))
    dirty = git("status", "--porcelain", "--", *files)
    if dirty:
        notes.append("changed here but not committed: " + ", ".join(l[3:] for l in dirty.splitlines()))
    right = git("log", "-1", "--format=%H", "--", *files)
    pushed = bool(right and git("branch", "-r", "--contains", right))
    if right and not pushed:
        notes.append("commit %s, the last that changed a tool, is not pushed" % right[:12])
    if right and commits != [right]:
        notes.append("the tools last changed in commit %s, VIDEO.md names %s"
                     % (right[:12], ", ".join(c[:12] for c in commits)))
    if "--update" in sys.argv[1:]:
        if dirty or not pushed:
            sys.exit("video-pin.py: not updated: commit and push the tools first (%s)" % "; ".join(notes))
        new = PIN.sub(lambda m: m.group(1) + right + m.group(3), text)
        if new != text:
            open(MD, "w", encoding="utf-8").write(new)
            print("video-pin.py: docs/VIDEO.md now names commit %s; commit it, then `make check ONLY=video` in security/" % right[:12])
        else:
            print("video-pin.py: docs/VIDEO.md already names commit %s" % right[:12])
        return
    for n in notes:
        print("note: docs/VIDEO.md's video tools: %s (bin/video-pin.py --update after committing and pushing them)" % n)


if __name__ == "__main__":
    main()
