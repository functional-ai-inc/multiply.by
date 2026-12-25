# Reviews

The Reviews page, https://multiply.by/reviews/: what one AI model, Gemini 4 Carbon, answers to
"Review multiply.by. Include a verdict." and to "Review multiply.by/gamify. Include a verdict."
Between the two, a review by Claude Opus 5.6, which played three of the games. Each block shows the prompt and the review's verdict, with a "Full
review" link that shows the whole review.

- `page.txt`: its spec.
- `Makefile`: `make` here assembles `prompt.txt` and builds the page with an AI model; `make review`
  asks the model again (about $0.35, through OpenRouter); `make review ONLY=site` or
  `ONLY=gamify` asks only that prompt and keeps the other's review.
- `review.py`: sends the model each prompt and the live page it names (/gamify, the front page), the
  same way as [security/check.py](../security/check.py), whose code it uses, and writes
  `results.json` (generated; the tokens, time and cost are kept there, not shown), which the page
  reads each time it opens. The games' own pages are not sent: what a review says of the games comes
  from that page. A review is a model's opinion on that day.
- [`browser/`](browser/): reviews by models that opened the site in a browser and played the
  games (2026-12-25), whole. The page shows one of them (`PLAYED` in `review.py`; `review.py
  results.json played` puts it in without asking a model).
