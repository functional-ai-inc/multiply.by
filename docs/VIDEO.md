# The multiply.by promo video

## Script

| Script | Image Source |
|---|---|
| Nearly every child in the world has to learn the times table. And they all say the same thing: it's boring. | Photorealistic images of typical third grade classrooms in these countries: China, USA, Russia, Iran, Ethiopia. The image shows the teacher and some students in their usual school clothes. A smartboard (or chalkboard in Ethiopia) shows a multiplication problem with single digit factors, on the wall is a national flag, or in Iran a portrait of Khomeini. (The flags and portraits reflect what is actually found in those classrooms.) |
| That's where multiply.by comes in. It turns the times table into games: the antidote to boredom. | https://multiply.by/ (the game board, scrolled slowly from top to bottom) |
| Let's try Robot Workshop first. Each right answer adds a part, until the robot is built. | https://multiply.by/robot/ (played: 16 right answers, with no sound from the game, played quickly and sped up) |
| A wrong answer teaches the right one, and the question comes back later. | play a couple of wrong answers on the robot game, with sound. |
| Dot Array uses a standard teaching tool, the dot array, to show what multiplying means: rows times columns. Watch each array split into easier facts, like five eights and two eights: two easy facts that add up to the hard one. | https://multiply.by/dots/ (played: 4 right answers, each after its array has split; hold for 2 seconds on one split before answering it) |
| The dinosaur game has animation showing how each animal actually moved. Each stage brings a new dinosaur, all the way to the T. rex. | https://multiply.by/dino/ (played 2 answers at normal speed, then accelerate to the question and answer it). |
| Feed the monster a cookie for each right answer, or get a surprised look for a wrong one. | https://multiply.by/monster Play 2 right answers and one wrong one. |
| Every game ends with something to explore: you can find all the end screens on the Catalog page. | https://multiply.by/catalog Scroll. |
| The Catalog also contains information for parents and educators. | https://multiply.by/catalog/#dots Scroll. |
| The game board keeps score: best results, and games still in progress. | https://multiply.by/ (the game board after the plays above, in the same browser session: each game's results on its tile, best scores of finished games and progress of games in progress. Hold on the top tiles (Robot Workshop, Dot Array, Dinosaurs) for 3 seconds, then scroll slowly down only as far as the last game's tile; never to the footer) |
| Each game was built by an AI model from a short prompt. | https://multiply.by/build-it/ (scrolled to the first game's prompt) |
| The prompt is public. Paste it into a chatbot and build your own. | https://multiply.by/trains/prompt/ |
| **multiply.by** Play now. | a screenshot of https://multiply.by/video/, the file this video is built from, showing its Script table: taken at a computer's width (1280 px wide), so the title and several rows of the table show, then fitted into the frame; a still picture, no scrolling (4 s) |

## About these notes

Notes for making the promo video, in two versions: one for the website and one for YouTube. The
script is a Google Sheet (under "The script" below; the Script table above is a copy): edit it
there and the next build uses it.
This page is also at https://multiply.by/video/.

Give this file to an AI agent and ask it to make the video.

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

No git, no copy of the site and no key for the script: it is read from its sheet, which anyone
with the link can view. On this server the keys are also read from `~/.anthropic_key` and
`~/.google-key`.

## Getting started

In an empty folder:

1. Save this file as `docs/VIDEO.md` (without it, the tools download it from
   https://multiply.by/docs/VIDEO.md). The sheet linked under "The script" is the script used:
   to make a video from another script, copy the sheet, share the copy as "anyone with the link
   can view", and put its link there instead.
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

The script is the Google Sheet
[Multiply.by Promo Video](https://docs.google.com/spreadsheets/d/1zoAzJbrtwC07F2Gb0EB5oKMCucDmBHTBSEE5nVV1FO8/edit?gid=0#gid=0),
Sheet1: column A is the Script, column B the Image Source, row 1 their headings, one scene per
row from row 2, in order. The build finds the two columns by their headings, so columns may be
added or moved; the Script table at the top numbers the scenes. Anyone with the link can view it; the owner edits it like
any sheet.

- **Reading it** needs no key: `bin/video-script.py --fetch` downloads the CSV export of the
  sheet linked above (the first Google Sheets link in this section; its `gid`, if any, names the
  tab) into `docs/video-script.csv` (in git), rewriting it only when the sheet changed; without the
  network the last one is kept. That CSV is the one snapshot of the script: the Script table at
  the top of this file is made from it (`make`, or `bin/video-script.py`), and `make-video.py` brings
  both up to date, then builds from the same CSV. Commit the CSV and this file with a video worth
  keeping, so the script in git is the one the video was made from. Neither copy is edited.
- **Writing to it** (Claude proposing rows or changing cells, when the owner asks): the Sheets API
  as the service account `claude@functional-ai.iam.gserviceaccount.com`, an editor of this one
  sheet, with the key in `~/.google-sheets-key.json` on the server (never printed, copied or
  committed). Python's `google-auth` (`service_account.Credentials`, scope
  `https://www.googleapis.com/auth/spreadsheets`, an `AuthorizedSession`) is enough: read with
  `GET .../values/Sheet1!A1:B200`, add rows with `POST .../values/Sheet1!A1:B1:append`
  (`valueInputOption=RAW`). Read the sheet just before a change: the owner may have edited it.

A scene lasts as long as its voice plus 0.6 s, and at least 3 s; a time in brackets at the end of
the Image Source, like `(5 s)`, sets the length instead. Words in **bold** at the start of a
Script cell (`**...**`) are shown on screen as a heading and not spoken.

What the Image Source column can hold:

| Image Source | What the screen shows |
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
own model call. Stage 2 makes the narration from the Script column and combines it with the
images. `python3 bin/make-video.py` runs both; `--stage 1` or `--stage 2` runs one, `--row NN`
remakes one row's image, `--youtube-only` makes only the YouTube files (to watch a draft
before the website copies are made), and `--site URL` records another copy of the site.

Here stage 1 takes about 15 minutes and costs about $0.20 in model calls (13 rows); stage 2
takes about half an hour, most of it the slow zoom over still pictures. Run them in the background.

### Stage 1: the images

Each row's Image Source becomes one image: `build/video/NN/image.png`, or `image.mp4` for a page
that is played or scrolled. The rows are separate tasks, so they can run side by side and one can
be remade alone.

1. **Check the row.** The address loads, or the picture or clip exists; if not, the row fails.
2. **One model call for the row.** The model named in `video/model` (like a game's `model` file;
   opus when there is none) gets that row's Image Source, the previous row's for context (a row
   like "play a couple of wrong answers" goes on from it), the frame size (1080 x 1920 upright,
   30 fps), the layout rules under "The script" and the documentation of `bin/video_lib.py`. It
   answers with a short Python program that uses `video_lib`: `record()` plays a page on a phone
   (Chrome's screencast, the mouse pointer and the in-page sound recorder of
   `android/store-assets.py`), `render_html()` draws a title card or a picture layout, and
   `generate_picture()` asks Gemini's image model (`~/.google-key`) for a picture from a
   description (it always asks for the picture alone: image models sometimes draw it as a post
   in an app, with made-up text, or with black bars, which are cut off). The model calls run side by side; the programs one at a time, so recordings are
   smooth. A row whose Image Source has not changed keeps its image; generated photos (like
   row 1's classrooms) are never remade unless their row's Image Source changes or `--row`
   names that row, not even by `--force`.
3. **Run the answer as it is.** It is never sent back to the model to fix, as with the games. A
   row whose image fails is fixed by rewording its Image Source, then remade alone.
4. **Keep the row's files** in `build/video/NN/`: the image, the game's sound if it was recorded,
   the model's answer, a `build.txt` (model, tokens, cost, time) and one frame from the middle
   for the contact sheet.

**All the game plays record in one browser session.** Every recorded row uses the same browser
storage (one Chrome profile, `build/video/browser/`), as one player going from game to game
would. Each game saves its best score and progress there, so a row near the end shows the game
board (https://multiply.by/) with every game's results on its tile (the score line under each
picture: best scores of finished games, progress of games in progress). When any recorded row is
made again, all of them are, in order, from an empty profile (their programs are kept, so no
model calls), so the board's results always match the clips before it.

### Stage 2: narration and assembly

Stage 2 calls no model for pictures. It starts only when every row has its image, and lists any
that are missing.

1. **The voice.** Each Script line, without its bold heading, becomes
   `build/video/NN/voice.wav`, by Gemini's text-to-speech (`~/.google-key`), one voice for every
   line, the silence before and after trimmed. The model is sent the words alone: anything else
   in the text ("say warmly: ...") is read out too. multiply.by is spoken "multiply by". A recording of
   the owner's own voice, `video/voice/NN.mp3`, replaces the generated one. With no key and no
   recording, the video has captions and no voice. Never print a key.
2. **The scene lengths.** ffprobe gives each voice file's length; the scene lasts that plus
   0.6 s, at least 3 s, unless the row gives its own time. A still image gets the slow zoom. A
   longer clip is sped up to fit (at most 8x; if still too long its start is cut, so a clip that
   ends on a finish screen keeps it); a shorter one holds its last frame. **A hold is always
   honored:** "hold for N seconds" in an Image Source becomes a `("hold", N)` step of
   `record()`, and those N seconds play at normal speed while the rest of the clip is sped up;
   when the holds leave too little time, the scene grows longer than its line (the game's sounds
   carry on after the voice).
3. **Put it together** with ffmpeg: 0.4 s cross-fades between scenes, the voice at full level,
   the game's sounds raised so their loudest peaks at -1 dB, then 6 dB lower under the voice
   (18 dB lower could not be heard) and at full level between lines. Music goes in only if the
   owner adds `video/music.mp3`, a track they have the right to use, 20 dB under the voice. Then the loudness goes to -14 LUFS.
4. **Encode** the two versions, the captions, the thumbnail and the poster, with the settings in
   the first table.

A change to a Script line remakes only its voice and stage 2; a change to an Image Source remakes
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

The Script table at the top is made by `make` (`bin/video-script.py`) from `docs/video-script.csv`, the snapshot of the Google Sheet [the script](https://docs.google.com/spreadsheets/d/1zoAzJbrtwC07F2Gb0EB5oKMCucDmBHTBSEE5nVV1FO8/edit?gid=0#gid=0) that the video is built from: edit the sheet, not this copy.
