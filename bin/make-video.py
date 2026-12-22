#!/usr/bin/env python3
"""Make the promo video from its script, as docs/VIDEO.md describes.

Usage: make-video.py [--stage 1|2] [--row N ...] [--site URL] [--force]

First, in the site's clone, `make video/index.html video/VIDEO.txt`: the Doc read into
docs/video-script.csv and the /video/ page (its Script table) remade from it, so the page shows
the script of the video being made. With the notes alone (no Makefile), only the Doc is read.
Stage 1: each row's Video cell becomes its image in build/video/NN/ (image.mp4, or
image-01.png, image-02.png, ...): one model call per row (the model in video/model, default opus)
writes a Python program using bin/video_lib.py, which is run as it is. A row whose image is there
is kept unless its Video cell changed (or --force, or --row names it), except the last row,
whose kept program is run again at every build (its last frame stays after the video ends). A
row of generated photos (generate_picture) is never remade by --force: only a changed Video cell
or --row.
Stage 2: the voice of each Audio line (Gemini's text-to-speech; video/voice/NN.mp3 replaces it),
then the scenes put together and encoded into video/. Needs the build's Python packages
(requirements.txt: make's venv, ~/.local/share/multiply.by/venv) and ffmpeg.
"""
import build_python  # first: the venv's Python when this one lacks the build's packages
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
BUILD = os.path.join(REPO, "build", "video")
OUT = os.path.join(REPO, "video")
MODELS = {"opus": "claude-opus-5-5", "fable": "claude-fable-5-2", "sonnet": "claude-sonnet-5-5"}
PRICES = {"claude-opus-5-5": (4, 20), "claude-fable-5-2": (8, 40), "claude-sonnet-5-5": (2, 10)}
TTS_MODEL = "gemini-3.8-flash-tts"
STT_MODEL = "gemini-3.5-flash"   # hears each take that says the name
VOICE = "Kore"
FADE = 0.4         # cross-fade between scenes, s
LEAD = 0.3         # the voice starts this long after its scene
W, H = 1080, 1920

ap = argparse.ArgumentParser()
ap.add_argument("--stage", choices=["1", "2"])
ap.add_argument("--row", type=int, action="append", default=[])
ap.add_argument("--site", default=os.environ.get("SITE", "https://multiply.by"))
ap.add_argument("--force", action="store_true")
ap.add_argument("--all", action="store_true",
                help="stage 2 also makes the YouTube files (promo-youtube.mp4, its cover) and "
                     "promo.webm; without it, only the website's promo.mp4, its poster and captions")
args = ap.parse_args()
os.environ["SITE"] = args.site.rstrip("/")


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", path], capture_output=True, text=True,
                                check=True).stdout.strip())


def read_script():
    """The script from docs/video-script.csv, after bringing it up to date with the Doc
    (bin/video-script.py), the snapshot the /video/ page's Script table shows too."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("video_script", os.path.join(HERE, "video-script.py"))
    vs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vs)
    for d in (BUILD, OUT, os.path.dirname(vs.MD_PATH)):
        os.makedirs(d, exist_ok=True)
    if not os.path.exists(vs.MD_PATH):   # the notes, from the website, when not given
        url = os.environ["SITE"] + "/docs/VIDEO.md"
        with open(vs.MD_PATH, "w", encoding="utf-8") as f:
            f.write(urllib.request.urlopen(url, timeout=30).read().decode("utf-8"))
        print(f"{vs.MD_PATH}: from {url}")
    if os.path.exists(os.path.join(REPO, "Makefile")) and shutil.which("make"):
        # The site's clone: the first step of every build is make's /video/ page (and its .txt
        # download), which reads the Doc into the CSV and remakes the page's Script table from it,
        # so the page always shows the script this video is made from.
        run(["make", "-C", REPO, "video/index.html", "video/VIDEO.txt"])
    else:   # the notes alone (a visitor's own video): no page to make
        vs.fetch()
    if not os.path.exists(vs.CSV_PATH):
        raise SystemExit(f"no {vs.CSV_PATH} and the sheet cannot be read")
    return vs.rows()


def row_dir(n):
    return os.path.join(BUILD, f"{n:02d}")


def images(n):
    d = row_dir(n)
    if os.path.exists(os.path.join(d, "image.mp4")):
        return [os.path.join(d, "image.mp4")]
    return sorted(os.path.join(d, f) for f in os.listdir(d)
                  if re.fullmatch(r"image-\d+\.png", f)) if os.path.isdir(d) else []


# ---------------------------------------------------------------- stage 1: the images

def model_name():
    p = os.path.join(OUT, "model")
    word = open(p).read().split()[0] if os.path.exists(p) else "opus"
    return MODELS.get(word, word)


PROMPT = """You write one short Python program that makes the picture or clip for one scene of a
promo video for https://multiply.by, a website of times-tables games for children (each game a
single web page; the game board at https://multiply.by/ shows all twelve). The video is upright,
1080 x 1920, 30 fps. Make exactly what the scene's Video cell below asks for, nothing more.

The program is run as `python3 program.py OUT`, with the module video_lib importable. It must
write into the folder OUT (sys.argv[1]) EITHER one clip, OUT/image.mp4, made with
video_lib.record(), OR one or more pictures, OUT/image-01.png, OUT/image-02.png, ..., made with
video_lib.render_html() or video_lib.generate_picture(), shown one after another over the scene.
Use only video_lib and Python's standard library. The scene's length is set later by its
narration (usually 3 to 15 s): a clip is sped up or held on its last frame to fit, so keep a clip
between about 4 and 20 s. In a recording, keep the first step a short ("wait", 1).

Layout: a bold heading, if the scene has one, is laid over the top 240 px later; keep anything
important out of the bottom 320 px (captions and YouTube's buttons go there).

This is video_lib's documentation:

{doc}

{context}The scene's Video cell (what is seen):

{source}

Answer with the program alone, in one ```python block."""


def name(n):
    """'row N (its Audio line's first words…)': a Doc's table shows no row numbers."""
    words = (rows[n - 1][0] or rows[n - 1][1]).split()
    short = " ".join(words[:5]) + ("…" if len(words) > 5 else "")
    return f"row {n} ({short})"


def stage1_row(n, source, prev):
    d = row_dir(n)
    stamp = os.path.join(d, "source.txt")
    prog = os.path.join(d, "program.py")
    photos = os.path.exists(prog) and "generate_picture(" in open(prog, encoding="utf-8").read()
    if (images(n) and (photos or not args.force) and n not in args.row and os.path.exists(stamp)
            and open(stamp, encoding="utf-8").read() == source):
        return f"{name(n)}: kept"
    if not source:
        raise RuntimeError(f"{name(n)}: the Video cell is empty: every scene needs an image")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    import video_lib
    context = ("For context only, the scene before this one shows: " + prev + "\n\n") if prev else ""
    text = PROMPT.format(doc=video_lib.__doc__.strip(), context=context, source=source)
    from anthropic import Anthropic
    model = model_name()
    import video_lib
    key = video_lib.api_key("anthropic")
    t0 = time.time()
    with Anthropic(api_key=key).beta.messages.stream(
            model=model, max_tokens=32000, betas=["server-side-fallback-2026-07-01"],
            extra_body={"fallbacks": "default", "output_config": {"effort": "high"}},
            messages=[{"role": "user", "content": text}]) as stream:
        msg = stream.get_final_message()
    if msg.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"{name(n)}: the model stopped ({msg.stop_reason})")
    answer = "".join(b.text for b in msg.content if b.type == "text")
    with open(os.path.join(d, "answer.md"), "w", encoding="utf-8") as f:
        f.write(answer)
    m = re.search(r"```python\n(.*?)```", answer, re.S)
    if not m:
        raise RuntimeError(f"{name(n)}: no ```python block in the answer ({d}/answer.md)")
    with open(os.path.join(d, "program.py"), "w", encoding="utf-8") as f:
        f.write(m[1])
    pin, pout = PRICES.get(msg.model, (8, 40))
    cost = msg.usage.input_tokens / 1e6 * pin + msg.usage.output_tokens / 1e6 * pout
    with open(os.path.join(d, "build.txt"), "w") as f:
        f.write(f"model {msg.model}\ntokens {msg.usage.input_tokens} in, "
                f"{msg.usage.output_tokens} out\ncost ${cost:.3f}\n"
                f"model time {time.time() - t0:.0f} s\n")
    return d, cost


def stage1_run(n, source):
    d = row_dir(n)
    t0 = time.time()
    env = dict(os.environ, PYTHONPATH=HERE)
    r = subprocess.run([sys.executable, os.path.join(d, "program.py"), d], env=env,
                       capture_output=True, text=True, timeout=900)
    with open(os.path.join(d, "run.log"), "w") as f:
        f.write(r.stdout + r.stderr)
    if r.returncode != 0 or not images(n):
        raise RuntimeError(f"{name(n)}: the program failed or made no image "
                           f"(see {d}/run.log):\n{(r.stderr or r.stdout)[-1500:]}")
    with open(os.path.join(d, "build.txt"), "a") as f:
        f.write(f"run time {time.time() - t0:.0f} s\n")
    with open(os.path.join(d, "source.txt"), "w", encoding="utf-8") as f:
        f.write(source)
    # one frame from the middle, for the contact sheet
    img = images(n)
    src = img[len(img) // 2]
    mid = ["-ss", f"{duration(src) / 2:.2f}"] if src.endswith(".mp4") else []
    run(["ffmpeg", "-loglevel", "error", "-y", *mid, "-i", src, "-frames:v", "1",
         "-vf", "scale=270:480", os.path.join(d, "frame.png")])


def stage1(rows):
    failed, cost = [], 0.0
    todo = [n for n in range(1, len(rows) + 1) if not args.row or n in args.row]
    called = []
    with concurrent.futures.ThreadPoolExecutor(4) as pool:   # the model calls side by side
        futs = {pool.submit(stage1_row, n, rows[n - 1][1], rows[n - 2][1] if n > 1 else ""): n
                for n in todo}
        for fu in concurrent.futures.as_completed(futs):
            n = futs[fu]
            try:
                res = fu.result()
                if isinstance(res, str):
                    print(res)
                else:
                    cost += res[1]
                    called.append(n)
                    print(f"{name(n)}: program written")
            except Exception as e:
                failed.append(n)
                print(f"FAILED {e}")
    # ONE browser session for the whole video (docs/VIDEO.md): every recording shares the storage
    # of the ones before it, so a game board recorded last shows each game's results. Each
    # recording leaves a copy of the session as it ended (NN/browser-after); when a recording is
    # made again, it and every recording after it are, in order (their programs are kept: no
    # model calls), starting from the copy the recording before it left, so the results always
    # match the clips and a change near the end records only the end.
    progs = [(n, os.path.join(row_dir(n), "program.py")) for n in range(1, len(rows) + 1)]
    recorders = [n for n, f in progs
                 if os.path.exists(f) and "record(" in open(f, encoding="utf-8").read()]
    profile = os.path.join(BUILD, "browser")
    listed = os.path.join(BUILD, "recorders.json")   # which rows recorded last time
    before = json.load(open(listed)) if os.path.exists(listed) else None
    after = lambda n: os.path.join(row_dir(n), "browser-after")
    run_now = set(called)
    changed = set(called) & set(recorders)
    if before is not None:
        changed |= set(before) ^ set(recorders)   # a row that started or stopped recording
    if not os.path.isdir(profile) or before is None:
        changed |= set(recorders[:1])
    # The last row is made again at every build (its program kept: no model call): its last
    # frame stays on screen after the video ends, so it shows the site as it is now (docs/VIDEO.md).
    last = len(rows)
    if last not in failed and os.path.exists(progs[-1][1]):
        run_now.add(last)
        if last in recorders:
            changed.add(last)
    if recorders and changed:
        start = min(changed)
        prior = [n for n in recorders if n < start]
        if prior and not os.path.isdir(after(prior[-1])):   # no copy to start from: all again
            start, prior = recorders[0], []
        shutil.rmtree(profile, ignore_errors=True)
        if prior:
            shutil.copytree(after(prior[-1]), profile)
        again = [n for n in recorders if n >= start]
        run_now |= set(again) - set(failed)
        print(f"recordings again from {name(start)}: {len(again)} of {len(recorders)}")
    with open(listed, "w") as f:
        json.dump(recorders, f)
    os.environ["VIDEO_PROFILE"] = profile
    skip = shutil.ignore_patterns("Cache", "Code Cache", "GPUCache", "*Cache", "Singleton*")
    for n in sorted(run_now):   # the programs one at a time: recordings need a quiet machine
        try:
            stage1_run(n, rows[n - 1][1])
            print(f"{name(n)}: {', '.join(os.path.basename(p) for p in images(n))}")
            if n in recorders:
                shutil.rmtree(after(n), ignore_errors=True)
                shutil.copytree(profile, after(n), ignore=skip)
        except Exception as e:
            failed.append(n)
            shutil.rmtree(after(n), ignore_errors=True)
            print(f"FAILED {e}")
    print(f"stage 1: model calls ${cost:.2f}")
    return sorted(failed)


# ---------------------------------------------------------------- stage 2: voice and assembly

def heading_and_words(script):
    m = re.match(r"\s*\*\*(.+?)\*\*\s*(.*)", script, re.S)
    return (m[1].strip(), m[2].strip()) if m else ("", script.strip())


def make_voice(n, spoken, key, out):
    """One take of the Audio line by Gemini's text-to-speech, into out (silence trimmed)."""
    body = {"contents": [{"parts": [{"text": spoken}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    for attempt in range(6):   # the TTS model now and then refuses (400) what it takes a minute later
        try:
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{TTS_MODEL}:generateContent",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "x-goog-api-key": key})
            d = json.load(urllib.request.urlopen(req, timeout=180))
            data = d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            break
        except Exception as e:
            why = str(e)
            if isinstance(e, urllib.error.HTTPError):
                why += ": " + e.read().decode("utf-8", "replace")[:300].replace("\n", " ")
            if attempt == 5:
                raise SystemExit(f"{name(n)}: no voice ({why})")
            print(f"{name(n)}: voice try {attempt + 1} failed ({why}); again", flush=True)
            time.sleep(5 * (attempt + 1))
    import base64
    raw = out + ".raw"
    with open(raw, "wb") as f:
        f.write(base64.b64decode(data))
    fmt = [] if open(raw, "rb").read(4) == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
    # the silence before and after the words trimmed away
    run(["ffmpeg", "-loglevel", "error", "-y", *fmt, "-i", raw, "-af",
         "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
         "silenceremove=start_periods=1:start_threshold=-50dB,areverse",
         "-ar", "48000", "-ac", "1", out])
    os.unlink(raw)


def hear(wav, key):
    """What a listener hears: the take transcribed by a Gemini text model (the name as spoken)."""
    import base64
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "mp3", "-"],
                         capture_output=True, check=True).stdout
    body = {"contents": [{"parts": [
        {"text": "Transcribe this audio word for word. Write a website name exactly as it is "
                 "pronounced, e.g. 'multiply dot com' or 'multiply dot by'."},
        {"inlineData": {"mimeType": "audio/mp3", "data": base64.b64encode(mp3).decode()}}]}]}
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{STT_MODEL}:generateContent",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "x-goog-api-key": key})
            d = json.load(urllib.request.urlopen(req, timeout=120))
            return d["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            time.sleep(5)
    return "multiply dot by"   # no transcript: the take is kept


def voice(n, words):
    own = os.path.join(OUT, "voice", f"{n:02d}.mp3")
    out = os.path.join(row_dir(n), "voice.wav")
    said = os.path.join(row_dir(n), "voice.txt")
    if os.path.exists(own):
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", own, "-ar", "48000", "-ac", "1", out])
        return out
    if not words:
        return None
    # the name, like "ibm dot com"; spelt "bye" (said the same): sent as "by", the voice model said
    # "multiply dot com" in 2 of 5 takes, as "bye" in none of 5 (2026-12-12)
    spoken = re.sub(r"multiply\.by", "multiply dot bye", words, flags=re.I)
    spoken = spoken.replace("/", " slash ")   # multiply.by/video: the captions keep the address
    if (os.path.exists(out) and os.path.exists(said)
            and open(said, encoding="utf-8").read() == spoken):
        return out
    import video_lib
    key = video_lib.api_key("google")
    named = "multiply dot by" in spoken.lower()
    for tries in range(1, 5):   # the voice model sometimes says "multiply dot com": heard, made again
        make_voice(n, spoken, key, out)
        if not named:
            break
        heard = hear(out, key).lower()
        if "dot by" in heard and "dot com" not in heard:
            break
        print(f"{name(n)}: the voice said {heard!r}: made again ({tries})", flush=True)
    else:
        print(f"{name(n)}: WARNING: the name still not heard as \"multiply dot by\"", flush=True)
    with open(said, "w", encoding="utf-8") as f:
        f.write(spoken)
    return out


def heading_png(text, path):
    import video_lib
    video_lib.render_html(
        f"""<!doctype html><html><head><meta charset="utf-8"><style>
html, body {{ margin: 0; background: transparent; }}
.band {{ height: 240px; background: rgba(255,255,255,.96); display: flex; align-items: center;
  justify-content: center; font: 800 96px/1 system-ui, sans-serif; color: #2563eb;
  border-bottom: 2px solid #e5e7eb; }}
</style></head><body><div class="band">{text}</div></body></html>""", path)
    from PIL import Image   # render_html draws on white: make everything under the band clear
    im = Image.open(path).convert("RGBA")
    px = im.load()
    for y in range(242, H):
        for x in range(W):
            px[x, y] = (0, 0, 0, 0)
    im.save(path)


MAX_SPEED = 8.0     # a recorded clip runs at most this much faster to fit its narration


def holds_of(clip):
    """The clip's holds ("hold for N seconds" in its Video cell), [[from, to], ...] in clip time:
    stretches that are never sped up."""
    f = os.path.splitext(clip)[0] + ".holds.json"
    return json.load(open(f)) if os.path.exists(f) else []


def peak_db(path):
    """The loudest sample of a file's sound, in dB (0 for silence: nothing to raise)."""
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"max_volume: (-?[0-9.]+) dB", r.stderr)
    v = float(m[1]) if m else 0.0
    return -1.0 if v < -80 else v


def scene(n, imgs, length, vstart, vend, heading, out):
    """One scene's clip: `length` s of picture and the page's own sound, at 1080 x 1920, 30 fps;
    the page's sound raised so its loudest sound peaks at -1 dB, and 6 dB lower while the voice
    speaks (at 18 dB lower it could not be heard)."""
    d = row_dir(n)
    mkv = out.replace(".mp4", ".mkv")
    # A scene made from the same pictures, length, voice timing and heading is kept.
    key = json.dumps([[p, os.path.getmtime(p)] for p in imgs] + [round(length, 3), round(vstart, 3),
                     round(vend, 3), heading, "sound -1 dB, duck 6 dB"])
    keyfile = os.path.join(d, "scene.key")
    if (os.path.exists(mkv) and os.path.exists(keyfile)
            and open(keyfile, encoding="utf-8").read() == key):
        return mkv
    duck = f"volume='if(between(t,{vstart:.3f},{vend:.3f}),0.5,1)':eval=frame"
    if imgs[0].endswith(".mp4"):
        src = imgs[0]
        c = duration(src)
        speed = min(c / length, MAX_SPEED) if c > length else 1.0
        cut = max(0.0, c / speed - length)   # still too long: its start goes, its end stays
        hl = holds_of(src)
        if hl and c > length:   # the holds at normal speed, the rest faster (stage2 made room)
            held = sum(z - a for a, z in hl)
            speed = min(max((c - held) / max(length - held, 0.1), 1.0), MAX_SPEED)
            cut = 0.0
        tempo = []
        s = speed
        while s > 2.0:
            tempo.append("atempo=2.0")
            s /= 2.0
        tempo.append(f"atempo={s:.4f}")
        gain = -1.0 - peak_db(src)   # quiet clicks and chimes up to -1 dB at their loudest
        if hl and speed > 1.0:
            # pieces: sped up between the holds, normal speed in them, joined again
            pieces, t0 = [], 0.0
            for a, z in hl:
                pieces += [(t0, a, speed), (a, z, 1.0)]
                t0 = z
            pieces.append((t0, c, speed))
            pieces = [x for x in pieces if x[1] - x[0] > 0.02]
            vs, aus = [], []
            for i, (a, z, sp) in enumerate(pieces):
                tp, r = [], sp
                while r > 2.0:
                    tp.append("atempo=2.0")
                    r /= 2.0
                tp.append(f"atempo={r:.4f}")
                vs.append(f"[0:v]trim=start={a:.3f}:end={z:.3f},setpts=(PTS-STARTPTS)/{sp:.4f}[pv{i}]")
                aus.append(f"[0:a]atrim=start={a:.3f}:end={z:.3f},asetpts=PTS-STARTPTS,{','.join(tp)}[pa{i}]")
            k = len(pieces)
            vf = (";".join(vs) + ";" + "".join(f"[pv{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,"
                  f"fps=30,scale={W}:{H},tpad=stop_mode=clone:stop_duration={length:.3f},"
                  f"trim=duration={length:.3f},setpts=PTS-STARTPTS[v]")
            af = (";".join(aus) + ";" + "".join(f"[pa{i}]" for i in range(k)) + f"concat=n={k}:v=0:a=1,"
                  f"volume={gain:.1f}dB,apad,atrim=duration={length:.3f},asetpts=PTS-STARTPTS,{duck}[a]")
        else:
            vf = (f"[0:v]setpts=PTS/{speed:.4f},fps=30,scale={W}:{H},trim=start={cut:.3f},setpts=PTS-STARTPTS,"
                  f"tpad=stop_mode=clone:stop_duration={length:.3f},trim=duration={length:.3f},setpts=PTS-STARTPTS[v]")
            af = (f"[0:a]volume={gain:.1f}dB,{','.join(tempo)},atrim=start={cut:.3f},asetpts=PTS-STARTPTS,apad,"
                  f"atrim=duration={length:.3f},asetpts=PTS-STARTPTS,{duck}[a]")
        inputs = ["-i", src]
    else:
        each = length / len(imgs)
        frames = max(1, round(each * 30))
        parts, inputs = [], []
        for i, p in enumerate(imgs):
            inputs += ["-loop", "1", "-framerate", "30", "-t", f"{each:.3f}", "-i", p]
            parts.append(f"[{i}:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,"
                         f"crop={W * 2}:{H * 2},zoompan=z='1+0.03*on/{frames}':"
                         f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,"
                         f"trim=duration={each:.3f},setpts=PTS-STARTPTS[p{i}]")
        vf = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(len(imgs))) + \
            f"concat=n={len(imgs)}:v=1:a=0,trim=duration={length:.3f},setpts=PTS-STARTPTS[v]"
        inputs += ["-f", "lavfi", "-t", f"{length:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        af = f"[{len(imgs)}:a]anull[a]"
    if heading:
        hp = os.path.join(d, "heading.png")
        heading_png(heading, hp)
        k = len([x for x in inputs if x == "-i"])
        inputs += ["-i", hp]
        vf = vf.replace("[v]", "[v0]") + f";[v0][{k}:v]overlay=0:0[v]"
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", vf + ";" + af,
         "-map", "[v]", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-crf", "14",
         "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000",
         "-ac", "2", mkv])
    with open(keyfile, "w", encoding="utf-8") as f:
        f.write(key)
    return mkv


def stamp(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def captions(cues):
    srt, vtt = [], ["WEBVTT", ""]
    for i, (a, z, text) in enumerate(cues, 1):
        srt += [str(i), f"{stamp(a).replace('.', ',')} --> {stamp(z).replace('.', ',')}", text, ""]
        vtt += [f"{stamp(a)} --> {stamp(z)}", text, ""]
    with open(os.path.join(OUT, "promo-youtube.srt"), "w", encoding="utf-8") as f:
        f.write("\n".join(srt))
    with open(os.path.join(OUT, "promo.vtt"), "w", encoding="utf-8") as f:
        f.write("\n".join(vtt))


def split_cues(words, a, z):
    """A line's words as cues of whole sentences (long ones at commas), timed by their length."""
    parts = []
    for s in re.split(r"(?<=[.!?])\s+", words):
        while len(s) > 90 and "," in s[20:-10]:
            k = s.index(",", 20) + 1
            parts.append(s[:k].strip())
            s = s[k:].strip()
        parts.append(s)
    total = sum(len(p) for p in parts) or 1
    out, t = [], a
    for p in parts:
        u = t + (z - a) * len(p) / total
        out.append((t, u, p))
        t = u
    return out


def stage2(rows):
    missing = [n for n in range(1, len(rows) + 1) if not images(n)]
    if missing:
        raise SystemExit(f"stage 2: no image for row(s) {missing}: run stage 1 first")
    os.makedirs(OUT, exist_ok=True)
    plan, t = [], 0.0
    for n, (script, source) in enumerate(rows, 1):
        heading, words = heading_and_words(script)
        v = voice(n, words)
        vlen = duration(v) if v else 0.0
        m = re.search(r"\((\d+(?:\.\d+)?)\s*s\)\s*$", source)
        length = max(3.0, vlen + LEAD + 0.6)
        if m:
            length = max(float(m[1]), vlen + LEAD + 0.3)
        img = images(n)
        if img and img[0].endswith(".mp4") and holds_of(img[0]):
            # every hold kept whole: the scene grows when the rest at MAX_SPEED still does not fit
            c, held = duration(img[0]), sum(z - a for a, z in holds_of(img[0]))
            length = max(length, held + (c - held) / MAX_SPEED + 0.2)
        plan.append(dict(n=n, words=words, heading=heading, voice=v, vlen=vlen, start=t,
                         length=length))
        t += length
    total = t
    clips = []
    for i, p in enumerate(plan):
        extra = FADE if i < len(plan) - 1 else 0.0
        clips.append(scene(p["n"], images(p["n"]), p["length"] + extra, LEAD, LEAD + p["vlen"],
                           p["heading"], os.path.join(row_dir(p["n"]), "scene.mp4")))
        print(f"scene {p['n']}: {p['length']:.1f} s")
    # the picture: scenes cross-faded; the sound: each scene's sound and voice at its start
    ins, vf, af, prev = [], [], [], "[0:v]"
    for c in clips:
        ins += ["-i", c]
    for i in range(1, len(clips)):
        off = sum(p["length"] for p in plan[:i])
        vf.append(f"{prev}[{i}:v]xfade=transition=fade:duration={FADE}:offset={off:.3f}[x{i}]")
        prev = f"[x{i}]"
    mix = []
    for i, p in enumerate(plan):
        ms = round(p["start"] * 1000)
        fade_out = p["length"] + (FADE if i < len(plan) - 1 else 0) - FADE
        af.append(f"[{i}:a]afade=t=in:d={FADE},afade=t=out:st={fade_out:.3f}:d={FADE},"
                  f"adelay={ms}|{ms}[g{i}]")
        mix.append(f"[g{i}]")
    k = len(clips)
    for p in plan:
        if p["voice"]:
            ins += ["-i", p["voice"]]
            ms = round((p["start"] + LEAD) * 1000)
            af.append(f"[{k}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,adelay={ms}|{ms}[s{k}]")
            mix.append(f"[s{k}]")
            k += 1
    af.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,"
              f"atrim=duration={total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    graph = ";".join(vf + af).replace(prev, "[v]") if vf else ";".join(af)
    vmap = "[v]" if vf else "0:v"
    master = os.path.join(BUILD, "master.mkv")
    run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", graph, "-map", vmap,
         "-map", "[a]", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt",
         "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", master])
    # captions: each line, from when its voice starts to when it ends
    cues = []
    for p in plan:
        if p["words"] and p["vlen"]:
            cues += split_cues(p["words"], p["start"] + LEAD, p["start"] + LEAD + p["vlen"])
    captions(cues)
    def encode(name, *opts):   # written beside, then moved in: the site never serves half a file
        part = os.path.join(OUT, "part-" + name)
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", master, *opts, part])
        os.replace(part, os.path.join(OUT, name))
    if args.all:   # only when asked: the slow encodes
        # YouTube goes back to the cover when a video ends: hold the last frame 5 s, in silence
        encode("promo-youtube.mp4", "-vf", "tpad=stop_mode=clone:stop_duration=5",
               "-af", "apad=pad_dur=5", "-c:v", "libx264", "-profile:v", "high", "-crf", "16",
               "-preset", "slow", "-g", "15", "-bf", "2", "-flags", "+cgop", "-pix_fmt", "yuv420p",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
               "-c:a", "aac", "-b:a", "384k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart")
    encode("promo.mp4", "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264",
           "-profile:v", "high", "-crf", "24", "-preset", "slow", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart")
    if args.all:
        encode("promo.webm", "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libvpx-vp9",
               "-crf", "34", "-b:v", "0", "-row-mt", "1", "-c:a", "libopus", "-b:a", "96k")
    first = plan[0]["start"] + plan[0]["length"] / 2
    if args.all:
        run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{first:.2f}", "-i", master,
             "-frames:v", "1", "-q:v", "3", os.path.join(OUT, "promo-thumb.jpg")])
    run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{first:.2f}", "-i", master,
         "-frames:v", "1", "-vf", "scale=720:1280", "-q:v", "3", os.path.join(OUT, "promo.jpg")])
    # the contact sheet: the middle of every scene
    sheet = os.path.join(BUILD, "contact.jpg")
    cols = min(len(plan), 7)
    rows_n = -(-len(plan) // cols)
    sel = "+".join(f"eq(n\\,{round((p['start'] + p['length'] / 2) * 30)})" for p in plan)
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", master, "-vf",
         f"select='{sel}',scale=216:384,tile={cols}x{rows_n}", "-frames:v", "1", "-vsync", "0",
         sheet])
    print(f"stage 2: {total:.1f} s, {len(plan)} scenes")
    for f in sorted(os.listdir(OUT)):
        if f.startswith("promo"):
            path = os.path.join(OUT, f)
            old = "  (from an earlier build)" if os.path.getmtime(path) < os.path.getmtime(master) else ""
            print(f"  {path}  {os.path.getsize(path) / 1e6:.1f} MB{old}")
    print(f"  contact sheet: {sheet}")


rows = read_script()
print(f"the script: {len(rows)} rows")
failed = []
if args.stage in (None, "1"):
    failed = stage1(rows)
    if failed:
        raise SystemExit(f"stage 1 failed for row(s) {failed}: reword the Video cell, then "
                         f"make-video.py --row N")
if args.stage in (None, "2"):
    stage2(rows)
