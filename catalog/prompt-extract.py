#!/usr/bin/env python3
"""Write the Catalog's prompt box for one game: its prompt without the parts about the game
itself, and the model that built it, as JSON.

Usage: prompt-extract.py GAME OUT.json   (reads ../GAME/prompt.txt, ../GAME/build.txt, cuts.txt)

THE PROMPT: the game's whole prompt.txt, word for word, less
- in every game: "Your deliverable is ... open in my browser.", the line that links to
  https://multiply.by/gamify ("Use", "Follow", "Details at") and "Instead of the question format
  in the spec below, use this format: 2 x ? = 4.";
- the paragraphs and list items cuts.txt names for this game (parts about play, sounds and
  rewards, not about what the end page shows). A cut that matches nothing stops with an error;
- the words that only say where the block goes: "On the finish screen,", "at the bottom of the
  page,", "At the bottom of the finish page", "at the bottom" (a sentence's new first word gets a
  capital).
Nothing else changes: the lines that stay keep their line breaks; paragraphs stay apart by one
blank line.
THE MODEL: build.txt's "Model:" line: the model's name (claude-fable-5-2 "Claude Fable 5.2", ...),
its effort, and whether it was built in a chatbot's web app (ChatGPT) or through the API.
Output: {"prompt": TEXT, "model": "Claude Fable 5.2", "effort": "high", "chat": "ChatGPT" or ""}
"""
import json, os, re, sys

game, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(here, "..", game, "prompt.txt"), encoding="utf-8").read().strip()

ALWAYS = [
    r"Your\s+deliverable\s+is\s+a\s+(complete,\s+)?playable,\s+standalone\s+index\.html\s+file\s+"
    r"that\s+I\s+can\s+download\s+and\s+open\s+in\s+my\s+browser\.?",
    r"^[ \t]*(Use|Follow|Details\s+at)\s+https://multiply\.by/gamify\S*[ \t]*$",
    r"Instead\s+of\s+the\s+question\s+format\s+in\s+the\s+spec\s+below,\s+use\s+this\s+format:\s*"
    r"2\s*x\s*\?\s*=\s*4\.?",
]
for pat in ALWAYS:
    text = re.sub(pat, "", text, flags=re.I | re.M)

# cuts.txt: [game] then the first words of each paragraph or list item to leave out
cuts, section = [], None
for line in open(os.path.join(here, "cuts.txt"), encoding="utf-8"):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    m = re.fullmatch(r"\[(\S+)\]", line)
    if m:
        section = m[1]
    elif section == game:
        cuts.append(line)


def starts(block, words):
    return re.match(r"\s+".join(map(re.escape, words.split())), block.strip()) is not None


ITEM = re.compile(r"\n(?=[ \t]*(?:\d+\)|[-•*])\s)")  # a list item starts a new line
paras = [p.strip("\n") for p in re.split(r"\n\s*\n", text)]
used = set()
kept = []
for par in paras:
    if not par.strip():
        continue
    if any(starts(par, c) and not used.add(c) for c in cuts):
        continue
    items = ITEM.split(par)
    left = [it for it in items if not any(starts(it, c) and not used.add(c) for c in cuts)]
    par = "\n".join(it.rstrip() for it in left).strip("\n")
    if par.strip():
        kept.append("\n".join(l.rstrip() for l in par.split("\n")))
missing = [c for c in cuts if c not in used]
if missing:
    sys.exit(f"prompt-extract: {game}: cuts.txt names text its prompt.txt no longer has: {missing}")
prompt = "\n\n".join(kept)

# Words that only say where the block goes (every block is at the bottom of the finish screen):
# "On the finish screen,", "at the bottom of the page,", "At the bottom of the finish page", and
# "at the bottom" before the block's name. The word that then starts a sentence gets a capital.
PLACE = [r"\bon\s+the\s+finish\s+(screen|page)\s*[,:]?[ \t]*\n?[ \t]*",
         r"\bat\s+the\s+bottom\s+of\s+the\s+(finish\s+)?(page|screen)\s*,?[ \t]*\n?[ \t]*",
         r"[ \t]+at\s+the\s+bottom\b(?=\s*[:\"“])"]
def cut(m):
    """Drop the words; the next word gets a capital where the cut began a sentence."""
    before = m.string[:m.start()]
    nxt = m["next"]
    if not before.strip() or re.search(r"(\n\s*\n|[.!?][ \t]*\n?)[ \t]*$", before):
        nxt = nxt.upper()
    return nxt


for pat in PLACE:
    prompt = re.sub(pat + r"(?P<next>\S?)", cut, prompt, flags=re.I)

NAMES = {"claude-fable-5-2": "Claude Fable 5.2", "claude-opus-5-5": "Claude Opus 5.5",
         "claude-sonnet-5-5": "Claude Sonnet 5.5",
         "gemini-4-carbon": "Gemini 4 Carbon", "gemini-4-neon": "Gemini 4 Neon",
         "gemini-4-hydrogen": "Gemini 4 Hydrogen", "gemini-4-argon": "Gemini 4 Argon",
         "gpt-6.1-terra": "GPT-6.1 Terra", "gpt-6.1-terra-pro": "GPT-6.1 Terra Pro",
         "gpt-6.3-astra": "GPT-6.3 Astra", "gpt-6.2-astra": "GPT-6.2 Astra", "gpt-6.2-sol": "GPT-6.2 Sol",
         "kimi-k3.1-pro": "Kimi K3.1 Pro"}
model = effort = chat = ""
try:
    build = open(os.path.join(here, "..", game, "build.txt"), encoding="utf-8").read()
    m = re.search(r"^Model:\s*(.+)$", build, re.M)
    if m:
        line = m[1]
        mid = line.split()[0].lower().split("/")[-1]
        model = NAMES.get(mid, line.split()[0])
        e = re.search(r"effort\s+(\w+)", line)
        effort = e[1].lower() if e else ""
        c = re.search(r"built in an? (\w+) chat", line, re.I)
        chat = c[1] if c else ""
except OSError:
    pass

with open(out, "w", encoding="utf-8") as f:
    json.dump({"prompt": prompt, "model": model, "effort": effort, "chat": chat}, f,
              ensure_ascii=False, indent=1)
