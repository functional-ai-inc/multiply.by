# Video Build Instructions

Give this page to an AI agent to make the Multiply.by promo video.

## Script

| Video | Audio |
|---|---|
| Photorealistic images of typical third grade classrooms in these countries: China, Ethiopia, Iran, USA. The image shows the teacher and some students in their usual school clothes. A smartboard (or chalkboard in Ethiopia) shows a multiplication problem with single digit factors, on the wall is a national flag, or in Iran a portrait of Khomeini (as in real classrooms). | Nearly every child in the world has to learn the times table... And they all say the same thing: it's boring. That's where Multiply.by comes in. |
| multiply.by/ (the game board three across: recorded on a 640-pixel-wide screen and shown smaller). Move the cursor to the robot game, hold for 2 seconds, then tap it. | It turns the times table into games: the antidote to boredom. |
| multiply.by/robot/ (played slowly: 2 right answers with sound and pause; then 8 right answers, played quickly and sped up) | Let's try Robot Workshop. Each right answer adds a part to the robot. |
| Play a couple of wrong answers slowly, with sound and pause. | A wrong answer teaches the right one, and the question comes back later. |
| multiply.by/dots/ (first answered, unseen, until a question with both numbers 7 or more; then played: 1 right answer, after its array has split) | Dot Array helps a child see the math. |
| multiply.by/dino/ (played 2 answers) | The dinosaur game has animations showing how each animal actually moved. |
| multiply.by/monster Play 1 right answer and 1 wrong one. | Feed the monster a cookie for each right answer. |
| multiply.by/catalog. Scroll very slowly (not to the end). | Every game ends with something to explore. Find it in the Catalog. |
| multiply.by/catalog/#dots | The Catalog also has information for parents. |
| multiply.by/build-it/#robot | Each game was built by an AI model from a short prompt. Paste it into a chatbot and build your own. |
| Scroll to the Video Build section, move the cursor to its multiply.by/video/ link, hold for 3 seconds, then click it. Show that page on a 640-pixel-wide screen, shown smaller, as the final frame. | Like everything on Multiply.by, you can build this video yourself. |

The Script table above is made from a [Google Doc](https://docs.google.com/document/d/1XueWchE58z6h-CWm4dTfk6W1VVeA-yfBtOpsTF5UHZ8/edit), by `make` (`bin/video-script.py`) from a snapshot of the Doc at `docs/video-script.csv`: edit the Doc, not this copy.

## About these notes

Notes for making the promo video, in two versions: one for the website and one for YouTube. The
script is a Google Doc (the Script table above is a copy): edit it there and the next build uses
it. This page is also at https://multiply.by/video/.

## What you need

| Need | What for |
|---|---|
| Python 3.10 or newer with `anthropic`, `playwright` and `Pillow` (`pip install anthropic playwright pillow`) | The tools |
| Playwright's Chromium (`playwright install chromium`; on Linux also `playwright install-deps chromium`) | Recording the games, drawing title cards |
| ffmpeg, with libx264, libvpx-vp9, libopus and aac (any usual build: apt, Homebrew, ffmpeg.org) | Putting the video together |
| An Anthropic API key, in `ANTHROPIC_API_KEY` | Stage 1: one model call per scene (about $0.20 for 12 scenes) |
| A Google Gemini API key, in `GEMINI_API_KEY` | Pictures made from a description, and the voice |
| The network: multiply.by, docs.google.com, api.anthropic.com, generativelanguage.googleapis.com | The games, the script, the two models |
| About 1 GB of disk and an hour | Stage 1 about 15 minutes, stage 2 about half an hour |

No git, no copy of the site and no key for the script: it is read from its Google Doc, which
anyone with the link can view. On this server the keys are also read from `~/.anthropic_key` and
`~/.google-key`.

## Getting started

In an empty folder:

1. Save this file as `docs/VIDEO.md` (without it, the tools download it from
   https://multiply.by/docs/VIDEO.md). The Google Doc linked under "The script" is the script
   used: to make a video from another script, copy the Doc (File, Make a copy), share the copy
   as "anyone with the link can view", and put its link there instead.
2. Download the three tools into `bin/`:
   `curl -O --output-dir bin https://multiply.by/bin/make-video.py`, and the same for
   `video_lib.py` and `video-script.py` (or `mkdir bin` and download them any other way).
3. Run `python3 bin/make-video.py` (in the background: it takes about an hour). It makes
   `video/`, `build/video/` and `docs/video-script.csv` as it goes.

## What it makes

The video is portrait (upright, 9:16), 1080 x 1920, like a phone held upright: the games fill the
screen as they do on a phone. Everything goes in `video/`, served at https://multiply.by/video/
and ignored by git.

| File | What it is | Settings |
|---|---|---|
| `video/promo-youtube.mp4` | The upload for YouTube | 1080 x 1920, 30 fps, H.264 High, CRF 16, closed GOP of 15 frames, BT.709, AAC-LC 384 kbps 48 kHz stereo, `+faststart` |
| `video/promo-youtube.srt` | Captions to upload beside it | One caption per Script line, timed to the voice |
| `video/promo-thumb.jpg` | The YouTube cover picture | 1080 x 1920, under 2 MB |
| `video/promo.mp4` | The website video | 720 x 1280, 30 fps, H.264 High, CRF 24, AAC 128 kbps, `+faststart`; aim for under 10 MB |
| `video/promo.webm` | A smaller copy for browsers that play it | 720 x 1280, VP9 CRF 34, Opus 96 kbps |
| `video/promo.vtt` | The website's captions | The same captions as the .srt |
| `video/promo.jpg` | The website's poster, shown before play | 720 x 1280, the first scene's best frame |

No captions are burned into the picture: YouTube and the website's `<track>` show them, so
viewers can turn them off. The sound is normalised to -14 LUFS with true peaks under -1 dB, as
YouTube plays it.

## The script

The script is the Google Doc [Multiply.by Promo Video](https://docs.google.com/document/d/1XueWchE58z6h-CWm4dTfk6W1VVeA-yfBtOpsTF5UHZ8/edit), a standard two-column AV
script: a table whose first column, **Video**, is what is seen and whose second, **Audio**, is
what is heard (the narration). Its first row holds the headings, then one scene per row, in
order. The build reads the Doc's first table with Video and Audio headings (the old names, Image
Source and Script, still work); text outside the table is for people. Anyone with the link can
view it; the owner edits it like any document. (Until 2026-12-11 the script was a Google Sheet;
a Sheet linked here still works.)

- **Reading it** needs no key: `bin/video-script.py --fetch` downloads the Doc's Markdown export
  (the first Google Docs or Sheets link in this section) and keeps its table as
  `docs/video-script.csv` (in git), rewriting it only when the script changed; without the
  network the last one is kept. That CSV is the one snapshot of the script: the Script table at
  the top of this file is made from it (`make`, or `bin/video-script.py`), and `make-video.py` brings
  both up to date, then builds from the same CSV. Commit the CSV and this file with a video worth
  keeping, so the script in git is the one the video was made from. Neither copy is edited.
- **Writing to it** (Claude proposing scenes or changing cells, when the owner asks): the Google
  Docs API as the service account `claude@functional-ai.iam.gserviceaccount.com`, an editor of
  this one Doc, with the key in `~/.google-sheets-key.json` on the server (never printed, copied
  or committed); Python's `google-auth` (`service_account.Credentials`, scope
  `https://www.googleapis.com/auth/documents`, an `AuthorizedSession`). The Docs API must be
  turned on in that key's Google Cloud project (on for functional-ai since 2026-12-11). Read the Doc just before a change and send
  the change with its `revisionId`: the owner may be editing it.

A scene lasts as long as its voice plus 0.6 s, and at least 3 s; a time in brackets at the end of
the Video cell, like `(5 s)`, sets the length instead. Words in **bold** at the start of an
Audio cell (`**...**`) are shown on screen as a heading and not spoken.

What the Video column can hold:

| Video cell | What the screen shows |
|---|---|
| A page address, alone | The page on a phone, still, fresh (no saved progress) |
| A page address + `(played: ...)` | The game played as `store-assets.py` plays it: real answers, a mouse pointer, the game's sounds under the voice |
| A page address + `(scrolled ...)` | The page scrolling smoothly over the scene |
| A picture: a file in the repo, a served file or a picture's address | The picture, cropped to fill the upright frame around its middle, slowly zooming in (2% over the scene) |
| A video file | That clip, cut to the scene's length |
| A description of a picture, e.g. "Photorealistic images of typical classrooms in ..." | Pictures made by an image model in stage 1, one per thing named, shown one after another over the scene with the slow zoom |
| `title:` + words | A card in the site's colours: white, blue #2563eb text, the dark red #991b1b "x" |
| Empty | Stage 1 fails the row: every scene needs an image |

Phone pages are recorded upright at 405 x 720 with 8/3 pixels per point, as for the store
screenshots: exactly 1080 x 1920, so a page fills the whole frame. The bold heading, if any,
stands in a white band over the top 240 px (where the site's title band is), in blue #2563eb.
Keep anything important out of the bottom 320 px: YouTube's buttons and the caption cover it.

## How to make it

The video is made in two stages. Stage 1 creates every row's image, each in its own task with its
own model call. Stage 2 makes the narration from the Audio column and combines it with the
images. `python3 bin/make-video.py` runs both; `--stage 1` or `--stage 2` runs one, `--row NN`
remakes one row's image, `--youtube-only` makes only the YouTube files (to watch a draft
before the website copies are made), `--web-only` only the website's (the light version:
promo.mp4, .webm and poster), `--no-webm` skips the WebM (the slowest encode; the site's
pages play promo.mp4), and `--site URL` records another copy of the site.

Here stage 1 takes about 15 minutes and costs about $0.20 in model calls (13 rows); stage 2
takes about half an hour, most of it the slow zoom over still pictures. Run them in the background.

### Stage 1: the images

Each row's Video cell becomes one image: `build/video/NN/image.png`, or `image.mp4` for a page
that is played or scrolled. The rows are separate tasks, so they can run side by side and one can
be remade alone.

1. **Check the row.** The address loads, or the picture or clip exists; if not, the row fails.
2. **One model call for the row.** The model named in `video/model` (like a game's `model` file;
   opus when there is none) gets that row's Video cell, the previous row's for context (a row
   like "play a couple of wrong answers" goes on from it), the frame size (1080 x 1920 upright,
   30 fps), the layout rules under "The script" and the documentation of `bin/video_lib.py`. It
   answers with a short Python program that uses `video_lib`: `record()` plays a page on a phone
   (Chrome's screencast, the mouse pointer and the in-page sound recorder of
   `android/store-assets.py`), `render_html()` draws a title card or a picture layout, and
   `generate_picture()` asks Gemini's image model (`~/.google-key`) for a picture from a
   description (it always asks for the picture alone: image models sometimes draw it as a post
   in an app, with made-up text, or with black bars, which are cut off). The model calls run side by side; the programs one at a time, so recordings are
   smooth. A row whose Video cell has not changed keeps its image; generated photos (like
   row 1's classrooms) are never remade unless their row's Video cell changes or `--row`
   names that row, not even by `--force`.
3. **Run the answer as it is.** It is never sent back to the model to fix, as with the games. A
   row whose image fails is fixed by rewording its Video cell, then remade alone.
4. **Keep the row's files** in `build/video/NN/`: the image, the game's sound if it was recorded,
   the model's answer, a `build.txt` (model, tokens, cost, time) and one frame from the middle
   for the contact sheet.

**All the game plays record in one browser session.** Every recorded row uses the same browser
storage (one Chrome profile, `build/video/browser/`), as one player going from game to game
would: each game saves its best score and progress there, and a game board recorded after the
games shows them on its tiles. Each recording leaves a
copy of the session as it ended (`build/video/NN/browser-after/`). When a recorded row is made
again, it and every recorded row after it are, in order (their programs are kept, so no model
calls), starting from the copy the recording before it left, so what each game remembers always
matches the clips before it, and a change near the end records only the end. A recording is played at
real speed, so this is most of a build's time (about 10 minutes for all of them).
Without those copies (the first build), all of them are recorded, from an empty profile.

### Stage 2: narration and assembly

Stage 2 calls no model for pictures. It starts only when every row has its image, and lists any
that are missing.

1. **The voice.** Each Audio line, without its bold heading, becomes
   `build/video/NN/voice.wav`, by Gemini's text-to-speech (`~/.google-key`), one voice for every
   line, the silence before and after trimmed. The model is sent the words alone: anything else
   in the text ("say warmly: ...") is read out too. Multiply.by is spoken "multiply dot by", like "ibm dot com", and "/" "slash" (multiply.by/video). A recording of
   the owner's own voice, `video/voice/NN.mp3`, replaces the generated one. With no key and no
   recording, the video has captions and no voice. Never print a key.
2. **The scene lengths.** ffprobe gives each voice file's length; the scene lasts that plus
   0.6 s, at least 3 s, unless the row gives its own time. A still image gets the slow zoom. A
   longer clip is sped up to fit (at most 8x; if still too long its start is cut, so a clip that
   ends on a finish screen keeps it); a shorter one holds its last frame. **A hold is always
   honored:** "hold for N seconds" in a Video cell becomes a `("hold", N)` step of
   `record()`, and those N seconds play at normal speed while the rest of the clip is sped up;
   when the holds leave too little time, the scene grows longer than its line (the game's sounds
   carry on after the voice). A slow scroll is honored the same way: "scroll slowly" becomes a
   scroll step marked `"slow"` (e.g. `("scroll", 8, "slow")`), which is never sped up.
3. **Put it together** with ffmpeg: 0.4 s cross-fades between scenes, the voice at full level,
   the game's sounds raised so their loudest peaks at -1 dB, then 6 dB lower under the voice
   (18 dB lower could not be heard) and at full level between lines. Music goes in only if the
   owner adds `video/music.mp3`, a track they have the right to use, 20 dB under the voice. Then the loudness goes to -14 LUFS.
4. **Encode** the two versions, the captions, the thumbnail and the poster, with the settings in
   the first table.

A change to an Audio line remakes only its voice and stage 2; a change to a Video cell remakes
only that row's image, then stage 2.

End with the full path and size of every file made, the video's length, the cost of the model
calls, and any row whose image failed.

## Checks and publishing

The agent checks the files; the owner watches the video and does the publishing by hand.

- ffprobe shows each file's size, frame rate, codecs and length as in the first table.
- One frame from the middle of each scene, in one contact sheet: no blank screen, no game caught
  mid-animation, no cut-off text. A bad scene is made again.
- Loudness measures -14 LUFS (ffmpeg's `ebur128`), and every caption falls inside its scene.
- The owner watches it with sound, then with sound off and captions on.
- **YouTube:** upload `promo-youtube.mp4`; upright and under 3 minutes, it becomes a Short
  (check YouTube's current rule). Add `promo-youtube.srt` as English captions and, where YouTube
  offers it, `promo-thumb.jpg` as the cover. Description: one line, https://multiply.by and the
  Google Play link. Ads off. The owner decides
  "made for kids" (a video for parents is not; one children will watch likely is) and answers the
  altered-content question by YouTube's current rule.
- **Website:** the page that shows it (the owner's choice; About or Build It) gets it through its
  spec, never by hand: `<video controls playsinline preload="none" poster="/video/promo.jpg">`
  with `promo.webm` and `promo.mp4` as sources and `promo.vtt` as a default English `<track>`.
  No autoplay.
- **Google Play:** the YouTube link can replace the store listing's current video,
  `android/assets/multiply.mp4`.

Remake the video after a game shown in it is rebuilt.
