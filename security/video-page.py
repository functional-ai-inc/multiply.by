#!/usr/bin/env python3
"""The page https://multiply.by/video/security/: what the AI models answered about /video.

Usage: video-page.py RESULTS.json OUT.md      (make renders OUT.md with bin/md-html.py)

check.py asks the models about two pages. The Security page shows /gamify's answers; /video is
followed by an agent that runs programs, another reader and another risk, so its answers are shown
here, linked from /video's own Security section (docs/VIDEO.md). No AI model: this writes Markdown
from the `video` entry of results.json's `checks`: the prompt, the files that were sent, a table
(model, the first sentence of its answer or verdict, tokens, runtime, cost) and each whole answer.
md-html.py shows any HTML in an answer as text; a link in an answer is written out as its words and
address, so nothing here leads anywhere a model chose. Without the file or the entry, the page says
that the check has not been run.
"""
import datetime
import json
import re
import sys

HEAD = """# Video Build Instructions: Security Check

[Back to the video build instructions](https://multiply.by/video/)

"""


def plain(text):
    """An answer's Markdown with its links and pictures written out, not made into links."""
    text = re.sub(r"!?\[([^\]\n]*)\]\((\S+?)(?:\s+\"[^\"]*\")?\)",
                  lambda m: m.group(1) if m.group(1).strip("` ") in (m.group(2), "") else "%s (%s)" % m.groups(), text)
    return re.sub(r"<(https?://[^>\s]+)>", r"\1", text)


def demote(text):
    """The answer's own headings two levels down, under this page's "### MODEL" (not inside code)."""
    out, code = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            code = not code
        m = None if code else re.match(r"(#{1,6})(\s.*)$", line)
        out.append("#" * min(6, len(m.group(1)) + 3) + m.group(2) if m else line)
    return "\n".join(out)


def cell(text):
    return re.sub(r"\s+", " ", text).replace("|", "\\|").strip()


def main():
    src, out = sys.argv[1], sys.argv[2]
    try:
        checks = json.load(open(src, encoding="utf-8")).get("checks") or []
        c = next(c for c in checks if c.get("key") == "video")
    except (OSError, ValueError, StopIteration):
        open(out, "w", encoding="utf-8").write(HEAD + "The check has not been run yet.\n")
        return
    day = datetime.datetime.strptime(c["checked"], "%Y-%m-%dT%H:%M:%SZ")
    md = [HEAD.rstrip("\n"), "",
          "We asked %s AI models to inspect the video build instructions and the Python tools they"
          % {2: "two", 3: "three", 4: "four", 5: "five"}.get(len(c["results"]), len(c["results"])),
          "reference. Each model was given this prompt, followed by the page and the files below exactly",
          "as the servers send them:", "", "> " + c["prompt"], ""]
    md += ["- %s" % f["url"] for f in c.get("files", [])]
    md += ["", "Checked on %d %s. Each answer is a model's opinion on that day, not a proof." % (day.day, day.strftime("%B %Y")), "",
           "| Model | Response (first sentence) | Tokens | Runtime | Cost |", "|---|---|---|---|---|"]
    for r in c["results"]:
        first = re.sub(r"<[^>]+>", "", r["answer_html"])
        first = first.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
        cost = "–" if r.get("cost") is None else "< $0.01" if r["cost"] < 0.005 else "$%.2f" % r["cost"]
        md.append("| **%s** | %s | %s in, %s out | %s s | %s |" % (
            r["model"], cell(first.replace("*", "\\*").replace("_", "\\_").replace("`", "\\`")),
            "{:,}".format(r["tokens_in"]), "{:,}".format(r["tokens_out"]), round(r["seconds"]), cost))
    md += ["", "## Full responses"]
    for r in c["results"]:
        md += ["", "### %s" % r["model"], "", demote(plain(r["answer"]))]
    open(out, "w", encoding="utf-8").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
