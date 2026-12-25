#!/usr/bin/env python3
"""Ask AI models (MODELS) to review Multiply.by: the prompts and pages in PAGES. Between them the page
also shows PLAYED, a saved review (browser/) by a model that played the games; "review.py OUT played"
only puts that one in and asks no model.

Usage: review.py [OUT [NAME ...]]   (default results.json, beside this file; written whole or not at all)

A NAME is a page's key ("gamify", "site") or a model ("Claude Fable 5.2"). With keys, only those prompts
are asked again; with models, only those models are; every other review is kept from OUT.

Done with security/check.py's code: through OpenRouter, each model at its default effort,
given the prompt and then the live page it names exactly as the server sends it, and nothing else
(no game's page: what a review says of the games comes from that page). The Reviews page
(https://multiply.by/reviews/, page.txt) reads OUT each time it opens: it shows each review's
verdict (`verdict_html`), with a link that shows the whole review (`full_html`). OUT also keeps the
tokens, time and cost, which the page does not show.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "security"))
import check  # first: it finds the Python that has the build's packages
import concurrent.futures, datetime, json, re, urllib.request

# The models asked, from check.py's list: only Gemini (owner, 2026-12-24; with Fable and GPT for a while on 2026-12-25).
MODELS = [m for m in check.MODELS if m[0] == "Gemini 4 Carbon"]
# Key, prompt (the owner's exact words), the page it names, that page's least size in characters.
PAGES = [("site", "Review multiply.by. Include a verdict.", "https://multiply.by", 20000),
         ("gamify", "Review multiply.by/gamify. Include a verdict.", "https://multiply.by/gamify", 50000)]

NOTES = {"site": "Read the front page; didn't play the games.", "gamify": "Read the whole page; didn't build a game."}
# The saved review shown after the first block (owner, 2026-12-25: the best-sounding Opus review).
PLAYED = ("browser/2026-12-25-3-opus-5.6-api.md", "Claude Opus 5.6", "Review multiply.by. Include a verdict.",
          "Played three of the games in a browser; wasn't told whose site it is.")


def played():
    """PLAYED as an entry of `checks`: the review is the file's text after its first rule."""
    path, model, prompt, note = PLAYED
    answer = open(os.path.join(HERE, path), encoding="utf-8").read().split("\n---\n", 1)[1].strip()
    return {"key": "played", "prompt": prompt, "note": note, "results": [
        {"model": model, "answer": answer, "verdict_html": check.to_html(verdict(answer)), "full_html": check.to_html(answer)}]}


def plain_math(answer):
    """The answer with its LaTeX ("$7 \\times 9$") in plain signs ("7 × 9"), which is what a chatbot
    shows: the page draws no LaTeX. Code is left as it is."""
    def signs(m):
        if m.group(1) is None:  # code
            return m.group(0)
        t = re.sub(r"\\text\{([^}]*)\}", r"\1", m.group(1))
        t = re.sub(r"\\frac\{([^}]*)\}\{([^}]*)\}", r"\1/\2", t)
        for tex, sign in ((r"\times", "×"), (r"\div", "÷"), (r"\pm", "±"), (r"\cdot", "·"), (r"\ge", "≥"), (r"\le", "≤"),
                          (r"\in", "∈"), (r"\approx", "≈"), (r"\rightarrow", "→"), (r"\to", "→"), (r"\{", "{"), (r"\}", "}")):
            t = re.sub(re.escape(tex) + (r"(?![a-zA-Z])" if tex[-1].isalpha() else ""), sign, t)
        return t
    answer = re.sub(r"\$\$\s*(.*?)\s*\$\$|\\\[\s*(.*?)\s*\\\]|\\\(\s*(.*?)\s*\\\)",
                    lambda m: "$" + " ".join(next(g for g in m.groups() if g is not None).split()) + "$", answer, flags=re.S)
    return re.sub(r"```.*?```|`[^`\n]*`|\$(?=\S)([^$\n]{1,80}?)(?<=\S)\$(?!\d)", signs, answer, flags=re.S)


def verdict(answer):
    """The review's own verdict, as Markdown, whole (its weaknesses too), by one rule for every model;
    of two verdicts, the final one (owner, 2026-12-25). In this order: the last table with a "Verdict"
    column ("Evaluation | Verdict"; the page shows it as a list); what stands under the heading with
    "verdict" in it (the highest one, the last of equals: GPT and Gemini also judge each game), up to
    the next heading; the paragraph before the first heading (the review's title aside) that opens with
    a bold "Verdict"; the last paragraph that opens with a bold "Bottom line"; check.py's one sentence."""
    tables = re.findall(r"^\|[^\n]*\bverdict\b[^\n]*\|[ \t]*\n\|[ \t:|-]+\|[ \t]*(?:\n\|[^\n]*)+", answer, re.I | re.M)
    if tables:
        return tables[-1]
    heads = list(re.finditer(r"^(#+)[^\n]*\bverdict\b[^\n]*$", answer, re.I | re.M))
    if heads:
        top = min(len(h.group(1)) for h in heads)
        h = [h for h in heads if len(h.group(1)) == top][-1]
        text = re.split(r"^#", answer[h.end():], maxsplit=1, flags=re.M)[0]
        text = re.sub(r"\n\s*-{3,}\s*$", "", text).strip()  # the rule before the next heading
        if text:
            return text
    m = re.search(r"^\*\*Verdict\b.*$", re.split(r"^#", re.sub(r"\A\s*#[^\n]*\n", "", answer), maxsplit=1, flags=re.M)[0], re.I | re.M)
    if m:
        return m.group(0)
    ends = re.findall(r"^\*\*Bottom line\b.*$", answer, re.I | re.M)
    return ends[-1] if ends else check.table_sentence(answer)


def review(key, prompt, address, least, old, only, api, defaults):
    """One prompt put to every model (with `only`, model names, to those and to any with no review in
    `old`, the prompt's saved entry; the others' reviews are kept): an entry of `checks`."""
    kept = {}
    if only and old:
        if old.get("prompt") != prompt:
            raise RuntimeError("the saved reviews of %s answer another prompt: ask all the models" % key)
        kept = {r["model"]: dict({"checked": old["checked"]}, **r) for r in old["results"] if r["model"] not in only}
    asked = [m for m in MODELS if m[0] not in kept]
    if not asked:
        return old
    req = urllib.request.Request(address + "/", headers={"User-Agent": "security-check"})
    page = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    if len(page) < least:
        raise RuntimeError("%s is only %d characters: not the page" % (address, len(page)))
    text = prompt + "\n\n[Fetched " + address + "]\n" + page
    with concurrent.futures.ThreadPoolExecutor(len(asked)) as ex:
        # The default effort is named in the request, only because check.ask then allows a longer
        # answer: Kimi thought past the 16,000 tokens it gives otherwise.
        answers = list(ex.map(lambda m: check.ask(api, m[1], m[2] or defaults.get(m[1]), text), asked))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for (name, model, effort), (answer, tin, tout, seconds, cost, _) in zip(asked, answers):
        shown = plain_math(answer)
        kept[name] = {"model": name, "id": model, "checked": now, "effort": effort or defaults.get(model), "answer": answer,
                        "verdict_html": check.to_html(verdict(shown)), "full_html": check.to_html(shown),
                        "tokens_in": tin, "tokens_out": tout, "seconds": round(seconds, 1), "cost": cost}
        print("%s, %s: %s in, %s out, %.0f s, $%s\n%s\n" % (key, name, tin, tout, seconds, cost, answer))
    return {"key": key, "checked": now, "page": address, "page_characters": len(page), "prompt": prompt,
            "results": [kept[m[0]] for m in MODELS]}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results.json")
    names = sys.argv[2:]
    known = [p[0] for p in PAGES] + [m[0] for m in MODELS] + ["played"]
    for name in names:
        if name not in known:
            sys.exit('review.py: no page or model "%s": %s' % (name, ", ".join(known)))
    keys = [p[0] for p in PAGES if p[0] in names]
    only = [m[0] for m in MODELS if m[0] in names]
    saved = {c["key"]: c for c in json.load(open(out, encoding="utf-8"))["checks"]} if names else {}
    asked = [p for p in PAGES if not keys or p[0] in keys or "results" not in saved.get(p[0], {})]
    if names == ["played"]:
        asked = []
    api, defaults = (check.api_key(), check.default_efforts()) if asked else (None, None)
    new = {}
    try:
        with concurrent.futures.ThreadPoolExecutor(max(1, len(asked))) as ex:
            new = {c["key"]: c for c in ex.map(lambda p: review(*p, saved.get(p[0]), only, api, defaults), asked)}
    except RuntimeError as e:  # any failure stops the run
        sys.exit("review.py: %s\nnothing written" % e)
    with open(out + ".tmp", "w", encoding="utf-8") as f:
        checks = [dict(new.get(p[0]) or saved[p[0]], note=NOTES[p[0]]) for p in PAGES]
        json.dump({"checks": checks[:1] + [played()] + checks[1:]}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(out + ".tmp", out)


if __name__ == "__main__":
    main()
