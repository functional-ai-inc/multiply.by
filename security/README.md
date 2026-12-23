# Security

The Security page, https://multiply.by/security/: what three AI models answer when asked whether
https://multiply.by/gamify, the prompt behind every game, holds anything malicious. A table: the
model, the first sentence of its answer or, where it has one, of its verdict (a "Full response" link shows all of it), and the
effort, tokens, time and cost of the call.

- `page.txt`: its spec.
- `Makefile`: `make` here assembles `prompt.txt` and builds the page with an AI model; `make check`
  asks the models again.
- `check.py`: sends each model the prompt and the live /gamify page exactly as the server sends it,
  all through OpenRouter (which reports tokens and cost), and writes `results.json` (generated),
  which the page reads each time it opens. A run costs about $1.70. Each model is asked at
  its own default effort. `make check ONLY='"Gemini 4 Carbon"'`
  asks one model again and keeps the others' answers. The answers are a model's opinion on that
  day, not a proof.
