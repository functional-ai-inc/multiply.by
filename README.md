# multiply.by

Free times-tables games for children, at **https://multiply.by**, and on
[Google Play](https://play.google.com/store/apps/details?id=multiply.by.app) as an app with no ads.

Every page of the site is **one self-contained HTML file written by an AI model from a plain-text
prompt**. This repository holds the prompts and the build tools, not the code that runs in the browser: the
pages are generated and never edited by hand. To change a game, change its prompt and build it again.

Gemini 4 Carbon [called the build instructions](https://multiply.by/reviews/) "one of the
best real-world examples of 'Specification as Source Code' on the web today."

## Build a game yourself

You don't need this repository to make your own game. Paste a few lines into any chatbot that can
read web pages (Claude, ChatGPT, Gemini, ...), for example:

```
Dinosaurs version: Pterodactyl, Velociraptor, Stegosaurus, T Rex, Brontosaurus.
Show lifelike images and simple animation for how they walked or flew.

Your deliverable is a complete, playable, standalone index.html file
that I can download and open in my browser.

Use https://multiply.by/gamify
```

[/gamify](https://multiply.by/gamify) is a single page with everything the model needs: a guide to
gamifying the base game (mascot, rewards, progress pictures), the list of games, and the full
prompt of the base game. Save the answer as `index.html` and open it in a browser.

Every game on the site has a **SOURCE** button that shows the exact prompt it was built from, and
[Build it yourself](https://multiply.by/build-it/) lists each game's prompt, model and build time.
The [Catalog](https://multiply.by/catalog/) puts the end of every game in one place: its own facts,
as its finish screen shows them, with the prompt and model that made them.

## The games

| Game | Prompt | Built with |
|------|--------|------------|
| [Robot](https://multiply.by/robot/) | [robot/prompt.txt](robot/prompt.txt) | Gemini |
| [Dinosaurs](https://multiply.by/dino/) | [dino/prompt.txt](dino/prompt.txt) | Claude Fable |
| [Monster](https://multiply.by/monster/) | [monster/prompt.txt](monster/prompt.txt) | Gemini |
| [Trains](https://multiply.by/trains/) | [trains/prompt.txt](trains/prompt.txt) | ChatGPT |
| [Planes](https://multiply.by/planes/) | [planes/prompt.txt](planes/prompt.txt) | ChatGPT |
| [Reward](https://multiply.by/reward/) | [reward/prompt.txt](reward/prompt.txt) | Claude Sonnet |
| [Evolution](https://multiply.by/evolution/) | [evolution/prompt.txt](evolution/prompt.txt) | ChatGPT |
| [Block Craft](https://multiply.by/blocks/) | [blocks/prompt.txt](blocks/prompt.txt) | Gemini |
| [Chinese](https://multiply.by/chinese/) | [chinese/prompt.txt](chinese/prompt.txt) | Gemini |
| [Dot Array](https://multiply.by/dots/) | [dots/prompt.txt](dots/prompt.txt) | Claude Fable |
| [Test](https://multiply.by/test/) | [test/prompt.txt](test/prompt.txt) | Gemini |
| [Base Game](https://multiply.by/base/) | [game.txt](specs/game.txt) | Kimi |

Each game folder has its `prompt.txt`, a `model` file naming the model (and, on an optional line
`effort LEVEL`, the effort: low, medium, high, xhigh or max; default high), and `build.txt` with
the model, tokens, cost and time of the build that is live.

All games share one base game ([game.txt](specs/game.txt)): 120 multiplication facts (the 2 to 9 times
tables, 11 x 11 and the 12 times table, then the 11 and 13 to 20 times tables), missed
questions that come back at the end, and progress saved in the browser. No sign-up, and your
child's progress never leaves the browser.

## How the site is put together

- **Specs, not code.** Each page has a plain-text spec. `layout.txt` is the frame shared by every
  page (title band, menu, footer) and `footer.txt` the site info; a spec pulls them in with
  `#include` lines, and `assemble-spec` expands them into the page's `prompt.txt`, one file a
  person can paste into any chatbot.
- **Shared lists.** [grid.md](specs/grid.md) is the site's one list of games, and
  [orders.txt](specs/orders.txt) the order of their tiles everywhere. [gamify.md](specs/gamify.md) is the guide
  for building a gamified game.
- **Pages.** `/` is the front page ([home.txt](specs/home.txt)), the game board where a child picks a
  game, `/base/` ([game.txt](specs/game.txt)) the base game every other game is built from,
  `/build-it/` ([build-it/page.txt](build-it/page.txt)) shows how each game was built,
  `/catalog/` ([catalog/page.txt](catalog/page.txt)) every game's facts from its finish screen,
  `/progress/` ([progress/page.txt](progress/page.txt)) every fact's progress from the games played,
  `/security/` ([security/page.txt](security/page.txt)) what three AI models answer when asked
  whether the build prompt holds anything malicious,
  `/reviews/` ([reviews/page.txt](reviews/page.txt)) an AI model's reviews of that prompt and of the site,
  and `/about/` ([about/about.txt](about/about.txt)) is About.
- **Android app.** A thin Kotlin app in [android/](android/) that ships the site's files; see
  [ANDROID.md](docs/ANDROID.md). Privacy policies: [PRIVACY.md](docs/PRIVACY.md) (app) and
  [PRIVACY-WEBSITE.md](docs/PRIVACY-WEBSITE.md) (website).
- **Folders.** Each has a README.md saying what is in it.
  - [specs/](specs/): the site-wide specs (base game, front page, shared frame, list of games).
  - [bin/](bin/): the build tools. [docs/](docs/): the notes (apps, privacy policies).
  - One folder per game ([dino/](dino/), [trains/](trains/), ...): its prompt, model and build
    notes. [about/](about/), [build-it/](build-it/), [catalog/](catalog/),
    [progress/](progress/), [security/](security/) and [reviews/](reviews/): those pages.
  - [android/](android/), [ios/](ios/): the apps. [thumbnails/](thumbnails/): the games' small
    pictures.
  - At the top: the [Makefile](Makefile), the Python packages the build needs
    ([requirements.txt](requirements.txt)), and the files the site serves from its root.

## Building

The site is served as static files straight from the repository folder. Git holds only the
sources (specs, prompts, the model each page is built with, the build tools); every page is
built from them.

### Build the whole site from scratch

```sh
git clone https://github.com/functional-ai-inc/multiply.by.git
cd multiply.by
make
```

Then, to see it: run `python3 -m http.server 8000` in the `multiply.by` folder and open
http://localhost:8000/ in your browser.

Before `make`: put API keys from these providers in your home folder, each in its own file,
the key alone on one line (or set the usual environment variable instead):

| Provider | File | Environment variable | Default model |
| --- | --- | --- | --- |
| [Anthropic](https://console.anthropic.com/) | `~/.anthropic-key` | `ANTHROPIC_API_KEY` | Claude Fable 5.2 |
| [Google](https://aistudio.google.com/apikey) (Gemini API) | `~/.google-key` | `GEMINI_API_KEY` | Gemini 4 Carbon |
| [Moonshot AI](https://platform.moonshot.ai/) (Kimi) | `~/.kimi-key` | `MOONSHOT_API_KEY` | Kimi K3.1 Pro |
| [OpenAI](https://platform.openai.com/api-keys) | `~/.openai-key` | `OPENAI_API_KEY` | GPT-6.1 Terra |

With all four, each page is built by the model its folder names, through its own provider: the
one that built it on multiply.by, except Trains, Planes and Evolution. Those were built in ChatGPT's
web app with GPT-6.3 Astra; `make` builds them with GPT-6.1 Terra. With fewer keys, your keys'
default models stand in for the ones they can't reach, and some games may fail to build (a model
can fail on a game made for another). The front page, About and Build It, where any good model
will do, try every other key you have (with its default model above) if the first call fails.

A full build uses about 1.2 million input and 1.1 million output tokens (thinking included): 15
model builds, the games about 100,000 input and 90,000 output tokens each. Multiply by your model's
prices, and set the budget for your API keys accordingly. A key limited to some models (an OpenAI
setting) can't reach every page's own model: add `MODEL=` (below) to pick one it can.

The build takes an hour or two.

`make` builds every file the site serves: the base game, every game, the front page (the
game board), About, Build It with its screenshots, the Catalog, the prompt pages, /gamify/, icons, the Play
store pictures and the sitemap. Each page is built with the model named in its folder's `model`
file when one of your keys reaches it (with all four, every page gets the model named there);
otherwise with your key's default model above. `make MODEL=claude-opus-5-5` builds every
page with one model of your choice (a model id, or a short name: fable, opus, carbon, gpt, kimi).
Each build is new: the pages work the same as on multiply.by but are not identical to them.
Trains, Planes and Evolution are built for multiply.by in ChatGPT's web app, whose image
tool makes their pictures as photos; `make` builds them through the API, which has no image tool,
so their pictures come out as SVG drawings (for the photos, paste the game's prompt into ChatGPT).
If a build fails a check (scripts that don't parse, a wrong SOURCE link or storage name), `make`
stops; run it again to carry on from there. A site frame that differs from `layout.txt` only prints
a note. `make` doesn't play the games: do that with `bin/play-test.py` (below).

Needs: GNU make, git, curl and Python 3, which Linux and macOS (with Xcode's command line tools)
have (a minimal Linux may lack make: `sudo apt install make`). The first `make` installs everything
else in your home folder: the Python packages in `requirements.txt` in a virtual environment,
`~/.local/share/multiply.by/venv`, and Chromium for Playwright (`~/.cache/ms-playwright`), which
takes the screenshots, checks each page's scripts and renders the icons. On a bare Linux server
(such as Ubuntu's cloud images; a desktop has them) Chromium also needs system libraries and fonts:
there `make` adds them with `sudo apt-get`, asking for your password once. Where Python has no
`venv` module (Debian and Ubuntu without `python3-venv`), it downloads
[uv](https://docs.astral.sh/uv/) to `~/.local/bin`, which brings its own Python. If something is
still missing (an API key; on a Linux without apt-get, the system libraries Chromium needs, one
`sudo` command it prints), `make` says what and how to add it, then stops: add it and run `make`
again. `make PY=python3.12` picks
another Python for the model calls.

### Rebuilding one page

On a built site, `make` rebuilds the base game, the front page and each game when what they are
built from changes (a game: its prompt.txt, its model file or /gamify/, so an edit to gamify.md,
grid.md, orders.txt or the base spec rebuilds every game; `make KEEP_GAMES=1` keeps the built
games as they are). It never rebuilds About, Build It or the Catalog page (it builds those only when
they are missing; it does retake the Catalog's copy of each rebuilt game's finish screen):

```sh
make                 # everything out of date: base game, front page, games, /gamify/, prompts, ...
cd dino && ../bin/mk-gamify   # one gamified game from its prompt.txt and model file
cd build-it && make  # retake the screenshots of rebuilt games, then the Build It page
cd about && make     # the About page
cd catalog && make   # retake the finish screens of rebuilt games, then the Catalog page (if missing)
```

`mk-gamify` sends a game's prompt exactly as a chatbot user would (the prompt word for word plus
the text of each multiply.by page it links to, nothing else), so a passing build shows the
published prompt works. It keeps a copy of each build per model (`dino/opus/`, ...) for comparison.
On multiply.by, the ChatGPT games are built in the ChatGPT web app
(by the owner's own notes); a build from scratch builds them through the API.

Keys live in files in your home directory (the table above), never in the repository, and,
only with `MK_DIRECT=1` (Claude and Gemini models called directly), `~/.anthropic_key` and Google
Vertex AI (`GOOGLE_CLOUD_PROJECT`).

After a build, `bin/play-test.py URL` plays a game through to the finish screen in headless Chromium
(Playwright), with a quarter of the answers wrong, and fails on any console error or a question
that stops advancing.

## Contributing

Issues and suggestions are welcome. Because the pages are generated, a fix is a change to a spec
or a prompt, not to an `index.html`.

---

Copyright (c) 2026 by [Functional AI Inc.](https://functional.by) Published under the [MIT License](LICENSE).
