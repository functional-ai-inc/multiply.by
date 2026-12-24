#!/usr/bin/env python3
"""Ask an AI model to review Multiply.by: the prompts and pages in PAGES.

Usage: review.py [OUT [KEY ...]]   (default results.json, beside this file; written whole or not at all)

With KEYs ("gamify", "site"), only those reviews are asked for again and the others are kept from OUT.

Done with security/check.py's code: through OpenRouter, the model at its default effort,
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

# The models asked, from check.py's list: only Gemini (owner, 2026-12-24; all four for a while that day).
MODELS = [m for m in check.MODELS if m[0] == "Gemini 4 Carbon"]
# Key, prompt (the owner's exact words), the page it names, that page's least size in characters.
PAGES = [("site", "Review multiply.by. Include a verdict.", "https://multiply.by", 20000),
         ("gamify", "Review multiply.by/gamify. Include a verdict.", "https://multiply.by/gamify", 50000)]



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
    """The review's own verdict, as Markdown, whole (its weaknesses too), by one rule for every model:
    the paragraph before the first heading that opens with a bold "Verdict"; else what stands under the
    heading with "verdict" in it (the highest one, the last of equals: GPT and Gemini also judge each
    game), up to the next heading; else the last paragraph that opens with a bold "Bottom line"; else
    check.py's one sentence."""
    m = re.search(r"^\*\*Verdict\b.*$", re.split(r"^#", answer, maxsplit=1, flags=re.M)[0], re.I | re.M)
    if m:
        return m.group(0)
    heads = list(re.finditer(r"^(#+)[^\n]*\bverdict\b[^\n]*$", answer, re.I | re.M))
    if heads:
        top = min(len(h.group(1)) for h in heads)
        h = [h for h in heads if len(h.group(1)) == top][-1]
        text = re.split(r"^#", answer[h.end():], maxsplit=1, flags=re.M)[0]
        text = re.sub(r"\n\s*-{3,}\s*$", "", text).strip()  # the rule before the next heading
        if text:
            return text
    ends = re.findall(r"^\*\*Bottom line\b.*$", answer, re.I | re.M)
    return ends[-1] if ends else check.table_sentence(answer)


def review(key, prompt, address, least, api, defaults):
    """One prompt put to every model: an entry of `checks`."""
    req = urllib.request.Request(address + "/", headers={"User-Agent": "security-check"})
    page = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    if len(page) < least:
        raise RuntimeError("%s is only %d characters: not the page" % (address, len(page)))
    text = prompt + "\n\n[Fetched " + address + "]\n" + page
    with concurrent.futures.ThreadPoolExecutor(len(MODELS)) as ex:
        # The default effort is named in the request, only because check.ask then allows a longer
        # answer: Kimi thought past the 16,000 tokens it gives otherwise.
        answers = list(ex.map(lambda m: check.ask(api, m[1], m[2] or defaults.get(m[1]), text), MODELS))
    results = []
    for (name, model, effort), (answer, tin, tout, seconds, cost, _) in zip(MODELS, answers):
        shown = plain_math(answer)
        results.append({"model": name, "id": model, "effort": effort or defaults.get(model), "answer": answer,
                        "verdict_html": check.to_html(verdict(shown)), "full_html": check.to_html(shown),
                        "tokens_in": tin, "tokens_out": tout, "seconds": round(seconds, 1), "cost": cost})
        print("%s, %s: %s in, %s out, %.0f s, $%s\n%s\n" % (key, name, tin, tout, seconds, cost, answer))
    return {"key": key, "checked": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "page": address, "page_characters": len(page), "prompt": prompt, "results": results}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results.json")
    keys = sys.argv[2:]
    for key in keys:
        if key not in [p[0] for p in PAGES]:
            sys.exit('review.py: no review "%s": %s' % (key, ", ".join(p[0] for p in PAGES)))
    saved = {c["key"]: c for c in json.load(open(out, encoding="utf-8"))["checks"]} if keys else {}
    api = check.api_key()
    defaults = check.default_efforts()
    asked = [p for p in PAGES if not keys or p[0] in keys or "results" not in saved.get(p[0], {})]
    try:
        with concurrent.futures.ThreadPoolExecutor(len(asked)) as ex:
            new = {c["key"]: c for c in ex.map(lambda p: review(*p, api, defaults), asked)}
    except RuntimeError as e:  # any failure stops the run
        sys.exit("review.py: %s\nnothing written" % e)
    with open(out + ".tmp", "w", encoding="utf-8") as f:
        json.dump({"checks": [new.get(p[0]) or saved[p[0]] for p in PAGES]}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(out + ".tmp", out)


if __name__ == "__main__":
    main()
