# Clone test: build the whole site from scratch on a fresh VM

Instructions for an AI agent (Claude Code on the multiply.by server, with the gcloud CLI). The
test shows that README's "Build the whole site from scratch" works on a machine that has never
seen the site: a fresh VM runs only the three commands README gives, and nothing else is done
to help it. The VM serves the folder at https://test.multiply.by from before the build starts, so
the owner can watch the pages appear. Then the result is checked against this server and the
run's time and tokens are logged. The VM stays up until the next run replaces it.

Run it when the owner asks ("run the clone test"). It costs a full build (about 1.2 million input
and 1.1 million output tokens through OpenRouter, the ChatGPT games included) and a few hours.

## 0. Before the VM

- The VM clones GitHub's `main`, so the test checks what is pushed. Check that this server's
  working tree is committed and pushed (`git status --short`, `git log origin/main..main`); if
  not, stop and tell the owner (commit only when the owner asks).
- Bring this server's generated files up to date with the pushed sources, without rebuilding the
  games: `make KEEP_GAMES=1` (step 4 compares the VM's files with these). It may rebuild the base
  game and the front page; run it in the background and wait for it.
- Note the time and the git commit (`git rev-parse --short HEAD`).

## 1. Create the VM

A stock Ubuntu LTS image, nothing preinstalled (it is the "fresh install"); the project and zone
come from `gcloud config list`. SSH goes through IAP (`--tunnel-through-iap`).

- The VM of the last run is still up (it serves test.multiply.by): delete it first,
  `gcloud compute instances delete multiply-test --quiet`, if `gcloud compute instances list`
  shows it. Before that, keep its HTTPS certificate on this server, for the new VM:
  `gcloud compute ssh multiply-test --tunnel-through-iap --command 'sudo tar czf - -C /etc
  letsencrypt' > ~/.local/share/multiply.by/test-letsencrypt.tgz` (not in git). Let's Encrypt
  issues at most 5 certificates a week for one name: on 2026-12-07 a sixth VM got none.
- The VM takes the reserved static address `multiply-test-ip` (in the zone's region), which the
  DNS record of test.multiply.by points to, so the record never changes between runs. If
  `gcloud compute addresses describe multiply-test-ip` finds none, reserve it
  (`gcloud compute addresses create multiply-test-ip --region REGION`) and ask the owner to add
  an A record `test` -> that address at multiply.by's DNS host (DigitalOcean; no tool for it on
  this server). Check with `dig +short test.multiply.by` that the name gives the address.

```sh
gcloud compute instances create multiply-test --machine-type e2-small \
  --image-family ubuntu-2404-lts-amd64 --image-project ubuntu-os-cloud --boot-disk-size 10GB \
  --address multiply-test-ip --labels purpose=multiply-clone-test
```

2 shared CPUs, 2 GB of memory and 10 GB of disk, less than an ordinary laptop: the build mostly
waits for the models and runs one thing at a time, and its heaviest part is one headless
Chromium. The memory and disk log of step 3 shows whether that is enough.

Ports 80 and 443 are open to every VM in the project (firewall rules `allow-http`,
`allow-https`).

Wait until `gcloud compute ssh multiply-test --tunnel-through-iap --command true` works (a minute
or two after creating it).

## 2. Serve it at test.multiply.by

Before the build, so the owner can open https://test.multiply.by and watch the pages appear as
make writes them (it answers 404 until `git clone` has made the folder). nginx and certbot are not
build tools and do not help the build: certbot comes as a snap, so it adds no Python packages to
the system's Python. On the VM:

1. `sudo apt-get install -y nginx`, `sudo snap install --classic certbot`, and `chmod 711 ~` so
   nginx can reach the clone (`~/multiply.by`; Ubuntu's home folders are closed to other users).
2. Write `/etc/nginx/sites-available/test.multiply.by` from the FIRST server block of this server's
   `/etc/nginx/sites-enabled/multiply.by` (so the test site behaves like the live one: the .git
   block, redirects, no-cache blocks, charset, .md as text), changed only so:
   - `server_name test.multiply.by;` and `root` the clone's full path (`/home/USER/multiply.by`);
   - the `listen 443 ssl` and `ssl_*`/letsencrypt lines removed and `listen 80;` put in their place
     (certbot adds HTTPS in item 3);
   - `add_header X-Robots-Tag "noindex, nofollow" always;` added at the server level, so search
     engines do not index a copy of the site. (A location block with its own `add_header` drops
     the server's: add the same line to each such block too.)
   - the pages' full addresses pointed at the test copy, so its links stay on it (the pages link
     to https://multiply.by/... in full, so they work from a downloaded file), with these lines
     at the server level (nginx rewrites the HTML it sends; the files on disk stay as built):
     ```nginx
     sub_filter_once off;
     sub_filter '"https://multiply.by/' '"https://test.multiply.by/';
     sub_filter "'https://multiply.by/" "'https://test.multiply.by/";
     sub_filter '`https://multiply.by/' '`https://test.multiply.by/';
     ```
   Link it into `sites-enabled/`, remove `sites-enabled/default`, `sudo nginx -t`, `sudo systemctl
   reload nginx`.
3. HTTPS: if this server has `~/.local/share/multiply.by/test-letsencrypt.tgz` (step 1), put it
   back first (`gcloud compute scp` it to the VM, `sudo tar xzf test-letsencrypt.tgz -C /etc`), so
   certbot reuses that certificate instead of asking for a new one. Then `sudo /snap/bin/certbot
   --nginx -d test.multiply.by --non-interactive --agree-tos --register-unsafely-without-email
   --redirect` (needs the DNS record of step 1). If Let's Encrypt refuses (the weekly limit),
   serve plain HTTP for now: change the sub_filter lines' `https://test.multiply.by/` to
   `http://test.multiply.by/`, and run certbot again once the limit's date has passed.
4. Check from this server: `curl -sI https://test.multiply.by/` answers (404 for now) with the
   X-Robots-Tag header, and `http://test.multiply.by/` redirects to https.

Tell the owner the address: the build can be watched there from now on.

## 3. Run the three commands

Prepare only what README's "Build the whole site from scratch" asks a reader to have:

- The API keys: copy each of this server's key files that is there, `~/.openrouter-key`,
  `~/.anthropic_key`, `~/.google-key` (Gemini API) and `~/.openai-key`, to the VM's home folder
  under the same name (`gcloud compute scp ... multiply-test:~/NAME`), then `chmod 600` them.
  Never print a key. Each model then goes to its own provider (Carbon, Neon and Hydrogen to Google, Fable and Opus to Anthropic) and the rest through OpenRouter (mk-gamify, pick_call): since
  2026-12-07 the test does not run everything through OpenRouter, whose long Carbon streams broke
  off three times in a row (clone-test-log.md, fourth run). README's "any one key" builds are
  not what this tests.
- The programs README's "Needs" names that the image lacks: install those, and only those (besides
  step 2's nginx and certbot), with `sudo apt-get install -y` (stock Ubuntu 24.04 has git, curl
  and Python 3 but not `make`). Note each one in the log: README should name every program a
  fresh machine has to install. The system libraries and fonts Chromium needs are not installed
  here: `make` adds them itself with sudo (the VM's sudo asks no password).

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
  cd multiply.by && make; echo \$? > ~/exit; date +%s > ~/end" > ~/make.log 2>&1 &
  nohup bash -c "while [ ! -e ~/exit ]; do echo \$(date +%s) \$(free -m | grep Mem:) \$(df -m --output=used / | tail -1); sleep 60; done" > ~/usage.log 2>&1 &'
```

`~/usage.log` gets one line a minute: the time, free's `Mem:` line (total, used, ... in MB) and the
disk used (MB).

Check on it every 10 to 15 minutes (`tail ~/make.log`; done when `~/exit` exists). Do not touch
the VM's files, rerun a step, add a key or fix anything while it runs: the test is what the three
commands do alone.

If `make` stops with an error, that is the test's result (a stop at its tool check means `make`
could not install what it needs: a finding): remove the keys (next paragraph), log it (step 5) with
the end of make.log, and stop. Running `make` again to carry on is a separate, second result,
done only when the owner asks.

When `~/exit` exists, delete the API keys from the VM (`rm -f ~/.openrouter-key ~/.anthropic_key
~/.google-key ~/.openai-key`): the VM stays up and nothing after the build calls a model.

## 4. Verify the site

On the VM, with the build done (`~/exit` is 0):

1. **Every served file is there.** The top-level `make` with nothing to do (`make -q` exits 0).
   Each of these exists and is not empty: `index.html`, `base/index.html`, every game's
   `GAME/index.html` and `GAME/prompt/index.html` (how-its-made/Makefile's GAMES), `about/index.html`,
   `how-its-made/index.html`, `how-its-made/GAME.png` for each game, `thumbnails/GAME-thumbnail.png`,
   `gamify/index.html`, `sitemap.xml`, the icons and `og-image.png`, the Play store pictures
   (`android/assets/phone/`).
2. **The pages the models wrote work.** For each page a model built (base game, front page,
   every game, About, How It's Made): `python3 bin/check-scripts.py PAGE` passes (`bin/frame-check.py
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
     `how-its-made/prompt.txt`;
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
6. **test.multiply.by serves it like the live site.** From this server: `curl -sI
   https://test.multiply.by/` is 200 with the X-Robots-Tag header; `/gamify/` has
   `Cache-Control: no-cache`; `/docs/clone-test.md` is `text/plain`; `/.git/config` is 404;
   `/games/` is a 301 to `/`. Then `bin/page-check.py https://test.multiply.by/` (the front page).

Model-built pages (the games, base game, front page, About, How It's Made) and the screenshots of
them are never the same twice: they are checked by item 2, not compared.

Then make the VM small: serving a static site needs almost nothing, and the VM stays up until the
next run. `gcloud compute instances stop multiply-test`, `gcloud compute instances
set-machine-type multiply-test --machine-type e2-micro`, `gcloud compute instances start
multiply-test` (it keeps its address, and nginx starts with it).

## 5. Log time and tokens

Add a section to `clone-test-log.md` (in docs/, beside this file; not in git; newest first) with:

- date, git commit, VM image and machine type, the programs installed before `git clone`;
- whether https://test.multiply.by serves the build (step 4, item 6);
- the most memory and disk used during the build (the largest numbers in `~/usage.log`), against
  the VM's 2 GB and 10 GB (if memory ran short, the next run takes e2-medium, 4 GB);
- the result (passed, or where it stopped and why), and every finding of step 4;
- time: `git clone` to the end of `make` (`~/end` minus `~/start`), and the slowest steps (the
  times in each build.txt);
- tokens and cost of each model build, as a table with a total: the base game
  (`build/build.txt`), the front page (`build/home/build.txt`) and each game (`GAME/build.txt`):
  input, output and thinking tokens and cost; About and How It's Made write no build.txt: take theirs
  from the "API USAGE & COST" blocks in make.log. Then OpenRouter's usage after minus before (the
  dollars actually charged; the build.txt costs are estimates);
- any model a page was built with instead of its own (the "Note: built with" lines).

Delete the copied files in the scratchpad. Tell the owner the result, the findings, the totals and
the address https://test.multiply.by in a few lines.

## 6. Deploy (only when the owner asks)

When the owner, having looked at https://test.multiply.by, says to deploy it: `make deploy` in
this folder (`bin/deploy-from-test`). It copies every file the VM's make generated and each
game's `build.txt` over this folder, the live site, and deletes nothing. It leaves out the games
whose model is gpt (their live pages are built in ChatGPT's web app, whose image tool makes
photos; the API build draws their pictures), except their prompt pages, and How It's Made (rebuild it
here, `make` in how-its-made/, when the owner asks). It refuses when the VM's build did not pass or was made from another commit than this
folder's HEAD, and keeps the files it replaces in `build/deploy-backup-TIME.tar.gz` (to undo:
`tar xzf` it here). Then, as after any rebuild, run `bin/page-check.py` (`--chatgpt` for the
gpt games) and `bin/play-test.py` on the live front page and every game, and tell the owner the
changed `build.txt` files are ready to commit.
