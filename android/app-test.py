#!/usr/bin/env python3
"""Tests the Android app on an emulator (or a phone) over adb: the app must survive its page
engine dying, every game must open and play inside the app with no error, and nothing may crash. Run by
.github/workflows/android-test.yml on emulators with little memory; ANDROID.md, "Emulator test".

Usage: python3 app-test.py --apk APP.apk [--out DIR] [--games trains,dino,...] [--wrong 0.25]

Needs adb on PATH, a device with root (an emulator "google_apis" image, not "google_play": the
test kills the page engine), a DEBUG build (the test drives the pages through WebView's
DevTools socket, which only a debug build opens) and Python's websocket-client (the DevTools
protocol, spoken directly: Playwright can't attach to an Android WebView).

1. ENGINE DEATH (Android 8 and newer): opens a game, kills the WebView's renderer process (as
   Android does when memory runs out). The app must stay open and reload that game. A second
   kill within a minute: the app stays open on the front page. A third: the app closes (by
   design, MainActivity.onRenderProcessGone), rather than reload in a loop.
2. PLAY: each game (how-its-made/Makefile's GAMES, and base) is played to its end screen with about a
   quarter of the answers wrong, as play-test.py does on the website. FAILS only on what the app
   can cause: a game that does not open, a console error or an uncaught exception (a file the app
   does not bundle, an API WebView lacks). How a game plays (a question that stops advancing, an
   answer the test can't find, no end screen) is a NOTE: play-test.py tests that on the website,
   and no game has yet failed on Android alone (since 2026-12-16; the rebuilt Evolution's solved
   sum "6 x 9 = 54", shown after each answer, failed every run). If the page engine dies during a game (too
   little memory), that game is reported as ENGINE DIED, a warning, not a failure: the result
   depends on the emulator's memory that minute. The engine's memory (PSS) after each game is
   printed, so the heaviest games stand out.
3. CRASHES AND ANRS: after the games, the device's crash log and "ANR in" lines for the app must
   be empty.
Writes OUT/summary.md (also to $GITHUB_STEP_SUMMARY when set), OUT/logcat.txt and a screenshot
for each failure. Exit status 1 on any failure.
"""
import argparse, itertools, json, os, random, re, subprocess, sys, time, urllib.request
import websocket   # pip install websocket-client

PKG = "multiply.by.app"
ACTIVITY = PKG + "/by.multiply.app.MainActivity"
SITE = "https://multiply.by"
PORT = 9222
HERE = os.path.dirname(os.path.abspath(__file__))

ap = argparse.ArgumentParser()
ap.add_argument("--apk", required=True)
ap.add_argument("--out", default="app-test-out")
ap.add_argument("--games", help="comma-separated folders (default: how-its-made/Makefile's GAMES and base)")
ap.add_argument("--wrong", type=float, default=0.25)
ap.add_argument("--max", type=int, default=200, help="moves before giving up on a game")
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
report = []          # lines of summary.md
failures = []


def say(line):
    print(line, flush=True)
    report.append(line)


def adb(*a, check=True, timeout=120):
    try:
        r = subprocess.run(["adb", *a], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        if check:
            sys.exit(f"adb {' '.join(a)}: no answer in {timeout} s")
        return ""
    if check and r.returncode:
        sys.exit(f"adb {' '.join(a)} failed: {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout.strip()


def sh(cmd):
    return adb("shell", cmd, check=False)


def app_pid():
    p = sh(f"pidof {PKG}").split()
    return p[0] if p else None


def renderer_pids():
    return [p for p in sh("pgrep -f sandboxed_process").split() if p.isdigit()]


def screenshot(name):
    path = os.path.join(args.out, name + ".png")
    with open(path, "wb") as f:
        f.write(subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout)
    return path


def wait(cond, timeout, step=0.5):
    end = time.time() + timeout
    while time.time() < end:
        v = cond()
        if v:
            return v
        time.sleep(step)
    return None


def start_app():
    """Starts the app afresh and forwards its WebView DevTools socket to PORT; returns its pid."""
    adb("shell", "am", "force-stop", PKG)
    adb("shell", "am", "start", "-W", "-n", ACTIVITY)
    pid = wait(app_pid, 30)
    if not pid:
        sys.exit("the app did not start")
    sock = f"webview_devtools_remote_{pid}"
    if not wait(lambda: sock in sh("cat /proc/net/unix"), 30):
        sys.exit(f"no {sock}: is this a debug build?")
    adb("forward", "--remove-all", check=False)
    adb("forward", f"tcp:{PORT}", f"localabstract:{sock}")
    wait(lambda: page_urls(), 30)
    return pid


def targets():
    """The WebView's pages (DevTools targets), [] if none answers."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json", timeout=5) as r:
            return [t for t in json.load(r) if t.get("type") == "page"]
    except Exception:
        return []


def page_urls():
    return [t["url"] for t in targets()]


class Page:
    """The app's page, over the DevTools protocol: evaluate, tap, wait. Collects console errors
    and uncaught exceptions in .errors."""

    def __init__(self):
        ts = wait(lambda: [t for t in targets() if t.get("url", "").startswith(SITE)]
                  or targets(), 30)
        if not ts:
            raise RuntimeError("no page in the app's WebView")
        # The target's own webSocketDebuggerUrl may lack the host: build it.
        self.ws = websocket.create_connection(
            f"ws://127.0.0.1:{PORT}/devtools/page/{ts[0]['id']}", timeout=60, suppress_origin=True)
        self.ids = itertools.count(1)
        self.errors = []
        for domain in ("Runtime", "Log", "Page"):
            self.send(domain + ".enable")
        self.errors.clear()    # messages from before (enable replays them)

    def send(self, method, **params):
        i = next(self.ids)
        self.ws.send(json.dumps({"id": i, "method": method, "params": params}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") == i:
                if "error" in m:
                    raise RuntimeError(f"{method}: {m['error'].get('message')}")
                return m.get("result", {})
            self.event(m)

    def event(self, m):
        meth, p = m.get("method"), m.get("params", {})
        if meth == "Runtime.exceptionThrown":
            d = p["exceptionDetails"]
            self.errors.append("exception: " + (d.get("exception", {}).get("description") or d.get("text", "")).splitlines()[0])
        elif meth == "Runtime.consoleAPICalled" and p.get("type") == "error":
            self.errors.append("console: " + " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", [])))
        elif meth == "Log.entryAdded" and p["entry"].get("level") == "error" \
                and not p["entry"].get("url", "").endswith("/favicon.ico"):
            # (A page with no icon link makes WebView ask for /favicon.ico, which the site
            # hasn't got: harmless, no tab shows it in the app.)
            self.errors.append("console: " + p["entry"].get("text", "") + " " + p["entry"].get("url", ""))

    def evaluate(self, fn, arg=None):
        """Runs a JavaScript function expression with arg; returns its value."""
        r = self.send("Runtime.evaluate", expression=f"({fn})({json.dumps(arg)})",
                      returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise RuntimeError("evaluate: " + r["exceptionDetails"].get("text", "?"))
        return r["result"].get("value")

    def wait_for(self, fn, arg=None, timeout=15):
        end = time.time() + timeout
        while time.time() < end:
            if self.evaluate(fn, arg):
                return
            time.sleep(0.2)
        raise TimeoutError(f"waited {timeout} s")

    def goto(self, url):
        self.send("Page.navigate", url=url)
        self.wait_for("u => location.href === u && document.readyState === 'complete'", url, 60)
        time.sleep(0.8)

    def tap(self, sel, k):
        """Taps the k-th element matching sel in its middle, as a finger would."""
        pt = self.evaluate("""([sel, k]) => { const e = document.querySelectorAll(sel)[k];
          if (!e) return null; e.scrollIntoView({block: 'nearest'});
          const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }""",
                           [sel, k])
        if not pt:
            raise RuntimeError(f"no {sel} number {k}")
        for t in ("mousePressed", "mouseReleased"):
            self.send("Input.dispatchMouseEvent", type=t, x=pt[0], y=pt[1], button="left", clickCount=1)

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def open_page(url):
    """Connects to the app's WebView and loads url in it; returns the Page."""
    pg = Page()
    pg.goto(url)
    return pg


# The device log, recorded from the start into OUT/logcat.txt and OUT/crash.txt by two
# `adb logcat` processes (main(); `adb logcat -d` on demand hung on the emulators).
LOG = os.path.join(args.out, "logcat.txt")
CRASH = os.path.join(args.out, "crash.txt")


def log_text(path):
    try:
        with open(path, errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def engine_deaths():
    return log_text(LOG).count("Page engine gone")


# ---------------------------------------------------------------- 1. engine death

def engine_test(game):
    say("## Page engine death")
    if int(sh("getprop ro.build.version.sdk") or 0) < 26:
        say("Skipped: before Android 8 the page engine runs inside the app.")
        return
    pid = start_app()
    url = f"{SITE}/{game}/"
    open_page(url).close()
    steps = [("1st kill: the app stays open and reloads the game", url),
             ("2nd kill within a minute: the app stays open on the front page", SITE + "/"),
             ("3rd kill within a minute: the app closes instead of reloading in a loop", None)]
    for n, (what, expect) in enumerate(steps, 1):
        if not wait(renderer_pids, 15):
            fail(f"engine death {n}: no page engine process to kill")
            return
        sh("pkill -9 -f sandboxed_process")
        if expect:
            ok = wait(lambda: app_pid() == pid and expect in page_urls(), 30)
            got = f"app {'open' if app_pid() == pid else 'CLOSED'}, pages {page_urls()}"
        else:
            ok = wait(lambda: app_pid() is None, 15)
            got = f"app {'still open' if app_pid() else 'closed'}"
        if ok:
            say(f"- OK {what}")
        else:
            fail(f"engine death: {what}: got {got}", screenshot(f"engine-death-{n}"))
            return
        time.sleep(2)


# ---------------------------------------------------------------- 2. play every game

STATE = """() => {
  const q = document.querySelector('#question, #question-text');
  const b = [...document.querySelectorAll('#answers button')];
  // The answer, leaving out the button's key number (1-4): on its own line above or below it,
  // or in its own element (Planets' absolutely placed .key-hint, which innerText runs into the
  // answer: "172" for 72).
  const ans = (x, i) => {
    const key = [...x.querySelectorAll('*')].find(e => !e.children.length && e.textContent.trim() === String(i + 1));
    if (key && x.textContent.replace(key.textContent, '').trim()) {
      const c = x.cloneNode(true);
      c.querySelectorAll('*')[[...x.querySelectorAll('*')].indexOf(key)].remove();
      return c.textContent.trim();
    }
    let l = x.innerText.trim().split(String.fromCharCode(10)).map(t => t.trim()).filter(Boolean);
    if (l.length > 1) { const k = l.lastIndexOf(String(i + 1)); if (k >= 0) l.splice(k, 1); }
    return (l.pop() || '').trim();
  };
  return {q: q ? q.innerText.trim() : '', a: b.map(ans),
          // The finish screen: "You Won!", or (gamified games since 2026-12-07) the games grid's
          // replay tile, whose "Play again" is only its aria-label.
          won: (/you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('a[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label'))))};
}"""
CHANGED = """old => { const q = document.querySelector('#question, #question-text');
  const a = [...document.querySelectorAll('#answers button')].map(x => x.innerText.trim().split(String.fromCharCode(10)).pop().trim()).join('|');
  return (q ? q.innerText.trim() : '') !== old.q || a !== old.a.join('|')
         || (/you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('a[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label')))); }"""
PAD_OK = re.compile(r"ok|enter|go|next|finish|done|submit|check|✓|✔", re.I)


def right_answer(q):
    """The right answer to "3 x 7", "3 x ? = 21" or "? x 7 = 21", or None."""
    mf = (re.search(r"(\d+)\s*[x×]\s*(?:_+|\?)\s*=\s*(\d+)", q)
          or re.search(r"(?:_+|\?)\s*[x×]\s*(\d+)\s*=\s*(\d+)", q))
    if mf:
        return str(int(mf[2]) // int(mf[1]))
    m = re.search(r"(\d+)\s*[x×]\s*(\d+)", q)
    return str(int(m[1]) * int(m[2])) if m else None


# A solved sum ("6 x 9 = 54"), which some games show for a moment after an answer (Evolution), is
# not the next question: wait while it shows.
SOLVED_GONE = """() => { const q = document.querySelector('#question, #question-text');
  return !/\\d+\\s*[x×÷]\\s*\\d+\\s*=\\s*\\d+/.test(q ? q.innerText : '')
    || /you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('a[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label'))); }"""


def play(pg, rnd):
    """Plays the loaded game to its end screen; returns (moves, problem or None)."""
    move = 0
    for move in range(1, args.max + 1):
        try:
            pg.wait_for(SOLVED_GONE, timeout=10)
        except TimeoutError:
            return move, f"a solved sum stayed on screen for 10 s: {pg.evaluate(STATE)['q']!r}"
        s = pg.evaluate(STATE)
        if s["won"]:
            return move, None
        right = right_answer(s["q"])
        if right is None:
            return move, f"no question in #question / #question-text: {s['q']!r}"
        pad = all(str(d) in s["a"] for d in range(10)) and any(PAD_OK.fullmatch(t) for t in s["a"])
        if not pad and right not in s["a"]:
            return move, f"the answer {right} is not among the buttons {s['a']}"
        wrong = rnd.random() < args.wrong
        value = (str(int(right) + 1) if pad else next(t for t in s["a"] if t != right)) if wrong else right

        def answer(v, s=s, pad=pad):
            if pad:
                for d in v:
                    pg.tap("#answers button", s["a"].index(d))
                pg.tap("#answers button", next(i for i, t in enumerate(s["a"]) if PAD_OK.fullmatch(t)))
            else:
                pg.tap("#answers button", s["a"].index(v))

        try:
            answer(value)
            pg.wait_for(CHANGED, s)
        except Exception as e:
            if move == 1:
                return move, f"the FIRST tap was ignored: {s['q']!r} {s['a']}"
            try:       # the same question may come again by chance: answer it right once more
                s = pg.evaluate(STATE)
                answer(right, s)
                pg.wait_for(CHANGED, s)
            except Exception:
                return move, f"FROZE at move {move}: {s['q']!r} {s['a']} ({str(e).splitlines()[0]})"
        time.sleep(0.25)
    return move, f"no end screen after {args.max} moves"


def engine_pss():
    """The page engine's memory (PSS, MB) from /proc, or None. Not `dumpsys meminfo PID`: that
    asks the process itself, and WebView 109's sandboxed renderer (Android 13) crashes on it."""
    best = None
    for p in renderer_pids():
        m = re.search(r"^Pss:\s+(\d+) kB", sh(f"cat /proc/{p}/smaps_rollup"), re.M)
        if m:
            best = max(best or 0, int(m[1]) // 1024)
    return best


def play_all(games):
    say("\n## Games, played to the end in the app")
    rnd = random.Random(1)
    start_app()
    for game in games:
        url = f"{SITE}/{game}/" if game else SITE + "/"
        deaths = engine_deaths()
        problem, moves = None, 0
        try:
            pg = open_page(url)
        except Exception as e:
            fail(f"{game}: did not open ({str(e).splitlines()[0]})", screenshot(f"open-{game}"))
            start_app()
            continue
        t0 = time.time()
        try:
            moves, problem = play(pg, rnd)
        except Exception as e:
            problem = f"stopped: {str(e).splitlines()[0]}"
        secs = time.time() - t0
        try:      # events that came after the last answer
            pg.evaluate("() => 0")
        except Exception:
            pass
        errors = pg.errors
        pg.close()
        mem = engine_pss()
        note = f"{moves} moves, {secs:.0f} s" + (f", engine {mem} MB" if mem else "")
        if engine_deaths() > deaths:
            say(f"- ENGINE DIED {game} ({note}): the page engine was killed during the game "
                f"(memory?); the app stayed open: {app_pid() is not None}")
            screenshot(f"engine-died-{game}")
            if app_pid() is None:
                fail(f"{game}: the app closed after the page engine died")
            start_app()
        elif errors:
            fail(f"{game} ({note}): {len(errors)} error(s), first: {errors[0]}"
                 + (f"; also {problem}" if problem else ""), screenshot(f"fail-{game}"))
        elif problem:
            # How the game plays: play-test.py's job on the website, not a fault of the app.
            say(f"- NOTE {game} ({note}): {problem} (screenshot {os.path.basename(screenshot(f'note-{game}'))})")
        else:
            say(f"- OK {game} ({note})")
        if app_pid() is None:
            fail(f"{game}: the app closed during the game", screenshot(f"closed-{game}"))
            start_app()


# ---------------------------------------------------------------- 3. crashes and ANRs

crash_from = 0     # where the crash log starts to count (after the engine test's closing)


def crash_check():
    say("\n## Crashes and ANRs")
    time.sleep(2)
    crash = log_text(CRASH)[crash_from:]
    anr = [l for l in log_text(LOG).splitlines() if f"ANR in {PKG}" in l]
    mine = PKG in crash
    if mine:
        fail("the app crashed (crash log in logcat.txt):\n\n```\n" + crash[-3000:] + "\n```")
    if anr:
        fail(f"the app did not respond (ANR): {anr[0]}")
    if not mine and not anr:
        say("- OK none")


def fail(msg, shot=None):
    failures.append(msg)
    say(f"- **FAIL** {msg}" + (f" (screenshot {os.path.basename(shot)})" if shot else ""))


def main():
    if args.games:
        games = [g.strip() for g in args.games.split(",") if g.strip()]
    else:
        mk = open(os.path.join(HERE, "..", "how-its-made", "Makefile")).read()
        games = ["base"] + re.search(r"^GAMES\s*=\s*(.+)$", mk, re.M)[1].split()
    adb("wait-for-device")
    adb("root", check=False)
    adb("wait-for-device")
    model = sh("getprop ro.product.model")
    sdk = sh("getprop ro.build.version.sdk")
    mem = re.search(r"MemTotal:\s*(\d+)", sh("cat /proc/meminfo"))
    webview = re.search(r"versionName=(\S+)", sh("dumpsys package com.google.android.webview")) or \
        re.search(r"versionName=(\S+)", sh("dumpsys package com.android.webview"))
    say(f"# App test: {model}, Android API {sdk}, "
        f"{int(mem[1]) // 1024 if mem else '?'} MB memory, WebView {webview[1] if webview else '?'}\n")
    adb("install", "-r", args.apk, timeout=300)
    adb("logcat", "-c", check=False, timeout=20)
    adb("logcat", "-b", "crash", "-c", check=False, timeout=20)
    loggers = [subprocess.Popen(["adb", "logcat", *b, "-v", "time"], stdout=open(path, "w"),
                                stderr=subprocess.DEVNULL)
               for b, path in (([], LOG), (["-b", "crash"], CRASH))]
    try:
        engine_test(games[1] if len(games) > 1 else games[0])
        # The engine test's third kill closes the app on purpose: not a crash to report below.
        time.sleep(2)
        global crash_from
        crash_from = len(log_text(CRASH))
        play_all(games)
        crash_check()
    except Exception as e:
        import traceback
        fail(f"the test itself stopped: {e!r}\n\n```\n{traceback.format_exc()[-2500:]}\n```",
             screenshot("test-stopped"))
    for lg in loggers:
        lg.terminate()
    say(f"\n**{'FAILED: ' + str(len(failures)) + ' problem(s)' if failures else 'PASSED'}**")
    text = "\n".join(report) + "\n"
    open(os.path.join(args.out, "summary.md"), "w").write(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(text)
    sys.exit(1 if failures else 0)


main()
