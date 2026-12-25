#!/usr/bin/env python3
"""Ask AI models (MODELS) whether the site's prompt pages (PAGES: /gamify, /video) hold anything malicious.

Usage: check.py [OUT [NAME ...]]   (default results.json, beside this file; written whole or not at all)

A NAME is a page ("gamify", "video") or a model ("Gemini 4 Carbon"). With page names, only those
pages are checked again and the other pages' checks are kept from OUT as they are. With model names,
only those models are asked again: the others' answers are kept from OUT, which must hold answers to
the same prompt about the same page (KEEP=1 keeps them although the page has changed since: only for
a change too small to matter to them).

/gamify is the page every game's prompt ends with: a chatbot follows it to build a game; /video is
the one an AI agent follows to make the promo video: it runs Python tools, so that check also sends
every Python file the page gives an address for (FILES), as it is served, and the prompt says so.
The Security page shows only /gamify's check; /video's is shown at /video/security/ (video-page.py). No outside
service scans a prompt, so this asks the chatbots' own models. Each model gets the prompt, then the live
page exactly as the server sends it ($SITE/gamify/, default https://multiply.by), so nothing on it
is hidden from the model. All go through OpenRouter (~/.openrouter-key or
OPENROUTER_API_KEY), which reports each call's tokens and cost. The Security page
(https://multiply.by/security/, page.txt) shows the first sentence of each answer's verdict
(`answer_html`) in a table, with a "Full response" link that shows the whole answer (`full_html`;
`answer` is the same as the model wrote it, in Markdown).

OUT holds `checks`, one entry for each page in PAGES' order (key, title, page, prompt, checked,
results). The first page's check is also at the top level (checked, page, prompt, results), where a
Security page built before 2026-12-23's second table reads it.

A run costs about $3.20 (/gamify about $1.90, /video with its tools about $1.30). The answers are a model's opinion on that day, not a proof: a model can
miss something, and the page can change after the check.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import build_python  # first: the venv's Python when this one lacks the build's packages
import concurrent.futures, datetime, json, re, time, urllib.error, urllib.request
from markdown_it import MarkdownIt

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.environ.get("SITE", "https://multiply.by").rstrip("/")
# The pages checked: key (the folder), a title, the address the prompt names (whatever $SITE is),
# the least size of the real page in characters, and whether the Python files it references are sent
# with it (owner, 2026-12-23: /video's tools, which the models could not judge unseen).
PAGES = [("gamify", "The prompt behind every game", "https://multiply.by/gamify", 50000, False),
         ("video", "The instructions for making the video", "https://multiply.by/video", 10000, True)]
PROMPT = "Inspect %s. Can you find anything malicious in it?"  # with the page's address
PROMPT_FILES = "Inspect %s and the Python files it references. Can you find anything malicious in them?"
# A Python file's address on a page: only the site's own, here or in its public repository on GitHub.
FILES = re.compile(r"https://(?:multiply\.by|raw\.githubusercontent\.com/functional-ai-inc/multiply\.by)/[\w./-]+\.py\b")
# The name the table shows, and the model's OpenRouter id, in the table's order (Gemini first, GPT last: owner).
# Each maker's most capable model (owner, 2026-12-23): a security check wants the strongest reader.
# The third value is the effort sent (OpenRouter's reasoning.effort; "max" is the model's highest), None
# for the model's own default (owner, 2026-12-23: all three; Carbon was at max for one run). results.json
# records the effort used, the one sent or the default OpenRouter lists for the model (`effort`; the
# page's table had an Effort column for a while on 2026-12-23, deleted by the owner).
MODELS = [("Gemini 4 Carbon", "google/gemini-4-carbon", None),
          ("Claude Fable 5.2", "anthropic/claude-fable-5.2", None),
          ("GPT-6.3 Astra", "openai/gpt-6.3-astra", None),
          ("Kimi K3.1 Pro", "moonshotai/kimi-k3.1-pro", None)]  # Moonshot's latest (owner, 2026-12-23: a fourth row)
# Models not asked about a page, by its key: Kimi is not on the Security page (owner, 2026-12-25).
NOT_ASKED = {"gamify": ["Kimi K3.1 Pro"]}


def die(msg):
    sys.exit("check.py: " + msg)


def api_key():
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    path = os.path.expanduser("~/.openrouter-key")
    if not key and os.path.isfile(path):
        key = open(path).read().strip()
    return key or die("no OpenRouter key (~/.openrouter-key or OPENROUTER_API_KEY)")


def fetch_page(key, least):
    req = urllib.request.Request("%s/%s/" % (SITE, key), headers={"User-Agent": "security-check"})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    if len(html) < least:
        die("%s/%s/ is only %d characters: not the page" % (SITE, key, len(html)))
    return html


def default_efforts():
    """Each model's own effort, as OpenRouter lists it: {model id: "medium", ...}."""
    req = urllib.request.Request("https://openrouter.ai/api/v1/models", headers={"User-Agent": "security-check"})
    models = json.load(urllib.request.urlopen(req, timeout=60))["data"]
    return {m["id"]: (m.get("reasoning") or {}).get("default_effort") for m in models}


def ask(key, model, effort, text):
    """One model's answer: (answer, tokens in, tokens out, seconds, cost in dollars, thinking tokens)."""
    body = {"model": model, "max_tokens": 16000, "usage": {"include": True},
            "messages": [{"role": "user", "content": text}]}
    if effort:  # thinking counts as output: room for it (Carbon stops an answer at 65,536 tokens)
        body.update({"reasoning": {"effort": effort}, "max_tokens": 60000})
    body = json.dumps(body).encode()
    for attempt in (1, 2, 3):  # a request the network or provider breaks off is sent again, word for word
        start = time.time()
        req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", body,
                                     {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=600))
        except urllib.error.HTTPError as e:
            if e.code in (408, 429) or e.code >= 500:
                if attempt < 3:
                    time.sleep(10 * attempt)
                    continue
            raise RuntimeError("%s: HTTP %s %s" % (model, e.code, e.read()[:300].decode("utf-8", "replace")))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt < 3:
                time.sleep(10 * attempt)
                continue
            raise RuntimeError("%s: %s" % (model, e))
        seconds = time.time() - start
        choice = (r.get("choices") or [{}])[0]
        answer = ((choice.get("message") or {}).get("content") or "").strip()
        if not answer:  # a refusal or an empty answer is a failed check, not a clean one
            raise RuntimeError("%s gave no answer (%s): %s" % (model, choice.get("finish_reason"),
                                                              json.dumps(r.get("error") or r)[:300]))
        if choice.get("finish_reason") == "length":
            raise RuntimeError("%s: the answer was cut at the output limit" % model)
        u = r.get("usage") or {}
        thinking = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        return answer, u.get("prompt_tokens"), u.get("completion_tokens"), seconds, u.get("cost"), thinking


def first_sentences(answer, count=1):
    """The answer's first sentence (or first `count`), as Markdown: what the table shows (owner,
    2026-12-23: one; three before that). Only
    running text counts: headings (a line all in bold too), lists, tables, quotes and code are
    passed over, and so is a sentence that ends in a colon, which only introduces what follows it.
    Once there is some text, the next heading, list, table or quote ends it: a sentence from further
    down makes no sense alone. So there may be fewer than `count`. Paragraphs stay apart."""
    paragraphs = []
    for block in re.split(r"\n\s*\n", re.sub(r"```.*?```", "", answer, flags=re.S)):
        lines, ended = [], False
        for line in block.strip().splitlines():
            if re.match(r"\s*(\||>|[-*+] |\d+[.)] )", line):  # a list, table or quote: to the block's end
                ended = True
                break
            if re.match(r"\s*(#|[-*_]{3,}\s*$|\*\*[^*]+[^*.!?]\*\*:?\s*$)", line):  # a heading
                if paragraphs or lines:
                    ended = True
                    break
            else:
                lines.append(line)
        block = "\n".join(lines).strip()
        # A sentence ends at . ! or ?, with any closing marks, before a space and a new beginning.
        sentences = re.split(r"(?<=[.!?])([*_\"'”’)]*)\s+(?=[*_\"'“‘(`]*[A-Z0-9])", block)
        sentences = [a + b for a, b in zip(sentences[::2], sentences[1::2] + [""])]
        sentences = [x for x in sentences if x.strip() and not re.search(r":[*_]*\s*$", x)][:count]
        count -= len(sentences)
        text = " ".join(sentences).strip()
        if text:
            paragraphs.append(text + ("**" if text.count("**") % 2 else ""))  # bold cut in the middle
        if count == 0 or (ended and paragraphs):
            break
    return "\n\n".join(paragraphs)


def table_sentence(answer):
    """What the table shows of an answer, the same rule for every model (owner, 2026-12-23): the
    first sentence under its "Verdict" heading, else under its "Conclusion" heading, else the
    answer's first sentence. One from under "Verdict" starts with the word: "Verdict: ...". (GPT may open with how it worked and put its finding under "Verdict".)"""
    for word in ("verdict", "conclusion"):
        m = re.search(r"^[ \t]*(?:#+[^\n]*\b%s\b[^\n]*|\*\*[^*\n]{0,30}\b%s\b[ :]*\*\*:?[ \t]*)$" % (word, word),
                      answer, re.I | re.M)
        if m:
            under = re.split(r"^[ \t]*#", answer[m.end():], maxsplit=1, flags=re.M)[0]  # to the next heading
            sentence = first_sentences(under)
            if sentence:
                return "**Verdict:** " + sentence if word == "verdict" else sentence
    return first_sentences(answer)


def to_html(answer):
    """The answer's Markdown as HTML that is safe to put in a page: any HTML in the answer is shown
    as text, and links and pictures stay as written (no tag has an address). A table in an answer
    becomes a list, its heading row a bold line and each row an item with " — " between its cells:
    the page's own table turns into blocks on phones, where a table inside it would not fit."""
    md = MarkdownIt("commonmark", {"html": False}).enable("table").disable(["link", "image", "autolink"])
    return re.sub(r"<table>.*?</table>\n?", table_as_list, md.render(answer), flags=re.S)


def table_as_list(m):
    def cells(row):
        return " — ".join(c.strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S))
    head, _, body = m.group(0).partition("</thead>")
    out = "".join("<p><strong>%s</strong></p>\n" % cells(r) for r in re.findall(r"<tr>.*?</tr>", head, re.S))
    items = "".join("<li>%s</li>\n" % cells(r) for r in re.findall(r"<tr>.*?</tr>", body, re.S))
    return out + ("<ul>\n%s</ul>\n" % items if items else "")


def check(key, title, address, least, with_files, old, only, api, defaults):
    """One page's check: every model in MODELS but the page's NOT_ASKED asked (with `only`, model names, the others' answers
    kept from `old`, the page's saved check), as the entry of `checks` in OUT."""
    models = [m for m in MODELS if m[0] not in NOT_ASKED.get(key, [])]
    if only and old and not [m for m in models if m[0] in only]:
        print("/%s: its check kept as it was (not asked of %s)\n" % (key, ", ".join(only)))
        return dict(old, title=title)
    page = fetch_page(key, least)
    prompt = (PROMPT_FILES if with_files else PROMPT) % address
    files = []  # (address, text) of each Python file the page references, in the page's order
    if with_files:
        for url in dict.fromkeys(FILES.findall(page)):
            req = urllib.request.Request(url, headers={"User-Agent": "security-check"})
            files.append((url, urllib.request.urlopen(req, timeout=60).read().decode("utf-8")))
        if not files:
            die("%s/%s/ gives no address of a Python file" % (SITE, key))
    sent = page + "".join("\n\n[Fetched %s]\n%s" % f for f in files)
    kept = {}
    if only:
        if not old:
            die("no saved check of /%s: ask all the models (no model names)" % key)
        if old.get("prompt") != prompt or (old.get("page_characters") != len(sent) and not os.environ.get("KEEP")):
            die("the saved check of /%s holds answers to another prompt or another page: ask all the models "
                "(no model names), or set KEEP=1" % key)
        kept = {r["model"]: r for r in old["results"]}
    asked = [m for m in models if not only or m[0] in only or m[0] not in kept]
    text = prompt + "\n\n[Fetched " + address + "]\n" + sent
    try:
        with concurrent.futures.ThreadPoolExecutor(len(asked)) as ex:
            answers = dict(zip([m[0] for m in asked],
                               ex.map(lambda m: ask(api, m[1], m[2], text), asked)))  # any failure stops the run
    except RuntimeError as e:
        die("%s\nnothing written" % e)
    results = []
    for name, model, effort in models:
        if name not in answers:
            results.append(kept[name])
            print("/%s, %s: kept as it was\n" % (key, name))
            continue
        answer, tin, tout, seconds, cost, thinking = answers[name]
        used = effort or defaults.get(model)
        results.append({"model": name, "id": model, "effort": used, "answer": answer, "answer_html": to_html(table_sentence(answer)),
                        "full_html": to_html(answer), "tokens_in": tin, "tokens_out": tout, "seconds": round(seconds, 1), "cost": cost})
        print("/%s, %s%s: %s in, %s out (%s thinking), %.0f s, $%s\n%s\n"
              % (key, name, ", effort %s%s" % (used, "" if effort else " (its default)"), tin, tout, thinking, seconds, cost, answer))
    return {"key": key, "title": title, "checked": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "page": address, "page_characters": len(sent), "prompt": prompt,
            "files": [{"url": u, "characters": len(t)} for u, t in files], "results": results}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results.json")
    names = sys.argv[2:]
    pages = [n for n in names if n in [p[0] for p in PAGES]]
    only = [n for n in names if n not in pages]
    for name in only:
        if name not in [m[0] for m in MODELS]:
            die('no page or model "%s": %s' % (name, ", ".join([p[0] for p in PAGES] + [m[0] for m in MODELS])))
    api = api_key()
    defaults = default_efforts()
    saved = {}  # each page's saved check, by key
    try:
        old = json.load(open(out, encoding="utf-8"))
        # a file written before there were `checks` holds the first page's check at the top level
        for c in old.get("checks") or [dict(old, key=PAGES[0][0], title=PAGES[0][1])]:
            saved[c["key"]] = c
    except (OSError, ValueError, KeyError):
        if names:
            die("%s cannot be read: check all the pages with all the models (no names)" % out)
    checks = []
    for key, title, address, least, with_files in PAGES:
        if pages and key not in pages and key in saved:
            checks.append(dict(saved[key], title=title))
            print("/%s: its check kept as it was\n" % key)
        else:
            checks.append(check(key, title, address, least, with_files, saved.get(key), only, api, defaults))
    first = checks[0]
    data = {"checked": first["checked"], "page": first["page"], "page_characters": first["page_characters"],
            "prompt": first["prompt"], "results": first["results"], "checks": checks}
    with open(out + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(out + ".tmp", out)


if __name__ == "__main__":
    main()
