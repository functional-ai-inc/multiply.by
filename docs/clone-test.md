# Clone test: build the whole site from scratch on a fresh VM

Instructions for an AI agent (Claude Code on the multiply.by server, with the gcloud CLI). The
test shows that README's "Build the whole site from scratch" works on a machine that has never
seen the site: a fresh VM runs only the three commands README gives, and nothing else is done
to help it. Then the result is checked against this server and the run's time and tokens are
logged.

Run it when the owner asks ("run the clone test"). It costs a full build (about 1.2 million input
and 1.1 million output tokens through OpenRouter, the ChatGPT games included) and a few hours.

## 0. Before the VM

- The VM clones GitHub's `main`, so the test checks what is pushed. Check that this server's
  working tree is committed and pushed (`git status --short`, `git log origin/main..main`); if
  not, stop and tell the owner (commit only when the owner asks).
- Bring this server's generated files up to date with the pushed sources, without rebuilding the
  games: `make KEEP_GAMES=1` (step 3 compares the VM's files with these). It may rebuild the base
  game and the front page; run it in the background and wait for it.
- Note the time and the git commit (`git rev-parse --short HEAD`).

## 1. Create the VM

A stock Ubuntu LTS image, nothing preinstalled (it is the "fresh install"); the project and zone
come from `gcloud config list`. SSH goes through IAP (`--tunnel-through-iap`).

```sh
gcloud compute instances create multiply-test --machine-type e2-standard-4 \
  --image-family ubuntu-2404-lts-amd64 --image-project ubuntu-os-cloud --boot-disk-size 30GB \
  --labels purpose=multiply-clone-test
```

Wait until `gcloud compute ssh multiply-test --tunnel-through-iap --command true` works (a minute
or two after creating it).

## 2. Run the three commands

Prepare only what README's "Build the whole site from scratch" asks a reader to have:

- The API key: copy `~/.openrouter-key` from this server to the VM's home folder
  (`gcloud compute scp ... multiply-test:~/.openrouter-key`), then `chmod 600` it. Never print it.
- The programs README's "Needs" names that the image lacks: install those, and only those, with
  `sudo apt-get install -y` (stock Ubuntu 24.04 has git, curl and Python 3 but not `make`). Note
  each one in the log: README should name every program a fresh machine has to install.

Note the OpenRouter usage before the build, on the VM:
`curl -s https://openrouter.ai/api/v1/key -H "Authorization: Bearer $(cat ~/.openrouter-key)"`
(its `data.usage`, in dollars).

Then run exactly these three commands, as one command line that keeps running after SSH
disconnects, with its output and time in a log:

```sh
git clone https://github.com/functional-ai-inc/multiply.by.git
cd multiply.by
make
```

```sh
gcloud compute ssh multiply-test --tunnel-through-iap --command 'nohup bash -c "
  date +%s > ~/start; git clone https://github.com/functional-ai-inc/multiply.by.git &&
  cd multiply.by && make; echo \$? > ~/exit; date +%s > ~/end" > ~/make.log 2>&1 &'
```

Check on it every 10 to 15 minutes (`tail ~/make.log`; done when `~/exit` exists). Do not touch
the VM's files, rerun a step, add a key or fix anything while it runs: the test is what the three
commands do alone. If `make` stops with an error, that is the test's result: log it (step 4) with
the end of make.log, then stop (step 5). Running `make` again to carry on is a separate, second
result, done only when the owner asks.

## 3. Verify the site

On the VM, with the build done (`~/exit` is 0):

1. **Every served file is there.** The top-level `make` with nothing to do (`make -q` exits 0).
   Each of these exists and is not empty: `index.html`, `base/index.html`, every game's
   `GAME/index.html` and `GAME/prompt/index.html` (build-it/Makefile's GAMES), `about/index.html`,
   `build-it/index.html`, `build-it/GAME.png` for each game, `thumbnails/GAME-thumbnail.png`,
   `gamify/index.html`, `sitemap.xml`, the icons and `og-image.png`, the Play store pictures
   (`android/assets/phone/`).
2. **The pages the models wrote work.** For each page a model built (base game, front page,
   every game, About, Build It): `python3 bin/check-scripts.py PAGE` passes (`bin/frame-check.py
   PAGE` only notes how far the frame's code differs from layout.txt: log it, not a failure).
   Serve the folder on the VM (`python3 -m http.server 8000 &`), then run the acceptance checks,
   `bin/page-check.py`, on the front page, the base game and every game, and
   `bin/play-test.py http://localhost:8000/base/ http://localhost:8000/GAME/ ...` for the base
   game and every game: each passes page-check and plays to the finish screen with no console
   error. A game whose `model` file is `gpt` (the ChatGPT games, built here through the API) gets
   the ChatGPT check, `bin/page-check.py --chatgpt URL`; every other page the full one. Use the
   VM's virtual environment Python (`~/.local/share/multiply.by/venv/bin/python3`, which make set
   up).
3. **Files made without a model match this server exactly.** Copy the VM's built folder back
   (`tar czf` on the VM, `gcloud compute scp` to the scratchpad; never into
   /var/www/multiply.by) and `cmp` each of these with the same file here:
   - the assembled prompts: `prompt.txt`, `base/prompt.txt`, `about/prompt.txt`,
     `build-it/prompt.txt`;
   - every prompt page, `*/prompt/index.html` and `prompt/index.html`;
   - `gamify/index.html`, `grid/prompt/index.html`, `android/index.html`, `f-droid/index.html`,
     `ios/index.html`,
     `privacy/index.html`, `privacy/website/index.html`;
   - head.txt's files: `sw.js`, `pwa.js`, `manifest.webmanifest`, `icon.svg`, `pwa-icon.svg`,
     `pwa-icon-maskable.svg`, `og-image.svg`.
   A difference is a finding: show it (`diff`), and say whether the cause is the source (this
   server's working tree differs from the commit) or the build (it should not differ).
4. **Pictures rendered from SVG match closely.** The icons (`icon-*.png`, `pwa-icon-*.png`) and
   `og-image.png`: same size, and compared pixel by pixel with Pillow (the share of pixels that
   differ; fonts can differ slightly between machines). Look at any that differ by more than 1%.
5. **sitemap.xml lists the same addresses** as this server's (its dates differ).

Model-built pages (the games, base game, front page, About, Build It) and the screenshots of
them are never the same twice: they are checked by step 2, not compared.

## 4. Log time and tokens

Add a section to `clone-test-log.md` (in docs/, beside this file; not in git; newest first) with:

- date, git commit, VM image and machine type, the programs installed before `git clone`;
- the result (passed, or where it stopped and why), and every finding of step 3;
- time: `git clone` to the end of `make` (`~/end` minus `~/start`), and the slowest steps (the
  times in each build.txt);
- tokens and cost of each model build, as a table with a total: the base game
  (`build/build.txt`), the front page (`build/home/build.txt`) and each game (`GAME/build.txt`):
  input, output and thinking tokens and cost; About and Build It write no build.txt: take theirs
  from the "API USAGE & COST" blocks in make.log. Then OpenRouter's usage after minus before (the
  dollars actually charged; the build.txt costs are estimates);
- any model a page was built with instead of its own (the "Note: built with" lines).

Tell the owner the result, the findings and the totals in a few lines.

## 5. Delete the VM

Always, also when the build failed (it holds the API key):
`gcloud compute instances delete multiply-test --quiet`. Check with `gcloud compute instances
list` that it is gone, and delete the copied files in the scratchpad.
