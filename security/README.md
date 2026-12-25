# Security

The Security page, https://multiply.by/security/: what three AI models answer when asked whether
https://multiply.by/gamify, the prompt behind every game, holds anything malicious, and the same
for https://multiply.by/video, the instructions for making the video, with the Python tools it
references. The Security page is only about /gamify; /video's answers are shown at
https://multiply.by/video/security/. A table: the
model, the first sentence of its answer or, where it has one, of its verdict (a "Full response" link shows all of it), and the
time of the call (the tokens and cost are kept in `results.json`, not shown).

- `page.txt`: its spec.
- `Makefile`: `make` here assembles `prompt.txt` and builds the page with an AI model; `make check`
  asks the models again.
- `check.py`: sends each model the prompt and the live page (/gamify, then /video) exactly as the
  server sends it, all through OpenRouter (which reports tokens and cost), and writes
  `results.json` (generated), which the page reads each time it opens. A run costs about $3.20.
  Each model is asked at its own default effort. `make check ONLY=video` checks one page again,
  `make check ONLY='"Gemini 4 Carbon"'` asks one model again; the rest is kept.
- `video-page.py`: writes the /video/security/ page (Markdown, rendered by the top-level make) from
  the `video` check in `results.json`; no AI model. The answers are a model's opinion on that
  day, not a proof.
