# Video Build Instructions

Give this page to an AI agent to make the Multiply.by promo video.

## Script

[Google Doc](https://docs.google.com/document/d/1XueWchE58z6h-CWm4dTfk6W1VVeA-yfBtOpsTF5UHZ8)

## Make your own video using this method

[For the human reader of this file, not the AI who will implement it]

1. Make a copy of the [Google Doc](https://docs.google.com/document/d/1XueWchE58z6h-CWm4dTfk6W1VVeA-yfBtOpsTF5UHZ8),
   write your own scenes in it, and share it so anyone with the link can view it.
2. Download the original instructions as a text file:
   [VIDEO.txt](https://multiply.by/video/VIDEO.txt).
3. Replace the link to the Google Doc at the top of that file (under "Script") with your own link.
4. Start inside a fresh, isolated virtual machine or container using spend-capped API keys before
   launching an AI agent that can run programs, such as Claude Code or Codex. Then give the agent
   your copy of VIDEO.txt and ask it:

   `Make the promo video using VIDEO.txt`

## Security

[For the human reader of this file, not the AI who will implement it]

An AI agent that follows this page runs programs on your machine, with your two API keys in reach:

- the four tools under "Getting started", taken from the site's public repository at a fixed
  commit, so they cannot change after you have read these instructions;
- a short Python program for each scene, written by an AI model from your script and run as
  written;
- the script itself, read from its Google Doc on every run: use your own copy (step 1 above),
  because whoever can edit the Doc steers what the model writes.

That is why step 4 above says a fresh, isolated machine and spend-capped keys. We asked four AI
models to inspect this page and its tools: [their answers](https://multiply.by/video/security/).

## What you need

- Python 3.10 or newer with `anthropic`, `playwright` and `Pillow` (`pip install anthropic
  playwright pillow`), for the tools.
- Playwright's Chromium (`playwright install chromium`; on Linux also `playwright install-deps
  chromium`), for recording the games and drawing title cards.
- ffmpeg, with libx264, libvpx-vp9, libopus and aac (any usual build: apt, Homebrew, ffmpeg.org),
  for putting the video together.
- An Anthropic API key, in `ANTHROPIC_API_KEY`, for stage 1: one model call per scene (about $0.20
  for 12 scenes).
- A Google Gemini API key, in `GEMINI_API_KEY`, for pictures made from a description, and the
  voice.
- The network (multiply.by, docs.google.com, raw.githubusercontent.com, api.anthropic.com,
  generativelanguage.googleapis.com), for the games, the script, the tools and the two models.
- About 1 GB of disk, and time that depends on the machine's processors: about 20 minutes with 16
  CPUs, about an hour with 2 (stage 2's encoding is the part that speeds up; the game recordings
  play at real speed, about 10 minutes on any machine).

No git, no copy of the site and no key for the script: it is read from its Google Doc, which
anyone with the link can view. On this server the keys are also read from `~/.anthropic_key` and
`~/.google-key`.

## Getting started

In an empty folder:

1. Save this file as `docs/VIDEO.md` (without it, the tools download it from
   https://multiply.by/docs/VIDEO.md). The Google Doc linked under "Script" at the top is the
   script used: to make a video from another script, copy the Doc (File, Make a copy), share the copy
   as "anyone with the link can view", and put its link there instead.
2. Download the four tools into `bin/` (`curl -O --output-dir bin ADDRESS` for each, or `mkdir
   bin` and download them any other way). The addresses name one commit of the site's public
   repository on GitHub, so the files are the ones these instructions were written for:
   - https://raw.githubusercontent.com/functional-ai-inc/multiply.by/5cfb5ece6bb0a67cfbede1c50f0f00f48005455d/bin/make-video.py
   - https://raw.githubusercontent.com/functional-ai-inc/multiply.by/5cfb5ece6bb0a67cfbede1c50f0f00f48005455d/bin/video_lib.py
   - https://raw.githubusercontent.com/functional-ai-inc/multiply.by/5cfb5ece6bb0a67cfbede1c50f0f00f48005455d/bin/video-script.py
   - https://raw.githubusercontent.com/functional-ai-inc/multiply.by/5cfb5ece6bb0a67cfbede1c50f0f00f48005455d/bin/build_python.py
3. Run `python3 bin/make-video.py` (in the background: 20 minutes to an hour). It makes
   `video/`, `build/video/` and `docs/video-script.csv` as it goes.

## What it makes

The video is portrait (upright, 9:16), 1080 x 1920, like a phone held upright: the games fill the
screen as they do on a phone. Everything goes in `video/`, served at https://multiply.by/video/
and ignored by git.

- `video/promo-youtube.mp4`: The upload for YouTube (`--all` only). 1080 x 1920, 30 fps, H.264 High,
  CRF 16, closed GOP of 15 frames, BT.709, AAC-LC 384 kbps 48 kHz stereo, `+faststart`. It ends
  with its last frame held 5 s longer than in `promo.mp4` (Stage 2, step 4).
- `video/promo-youtube.srt`: Captions to upload beside it. One caption per Script line, timed to the
  voice.
- `video/promo-thumb.jpg`: The YouTube cover picture (`--all` only). 1080 x 1920, under 2 MB.
- `video/promo.mp4`: The website video. 720 x 1280, 30 fps, H.264 High, CRF 24, AAC 128 kbps,
  `+faststart`; aim for under 10 MB.
- `video/promo.webm`: A smaller copy for browsers that play it (`--all` only). 720 x 1280, VP9 CRF
  34, Opus 96 kbps.
- `video/promo.vtt`: The website's captions. The same captions as the .srt.
- `video/promo.jpg`: The website's poster, shown before play. 720 x 1280, the first scene's best
  frame.

No captions are burned into the picture: YouTube and the website's `<track>` show them, so
viewers can turn them off. The sound is normalised to -14 LUFS with true peaks under -1 dB, as
YouTube plays it.

## The script

The script is the Google Doc linked under "Script" at the top of this file, a standard two-column AV
script: a table whose first column, **Video**, is what is seen and whose second, **Audio**, is
what is heard (the narration). Its first row holds the headings, then one scene per row, in
order. The build reads the Doc's first table with Video and Audio headings (the old names, Image
Source and Script, still work); text outside the table is for people. Anyone with the link can
view it; the owner edits it like any document. (Until 2026-12-11 the script was a Google Sheet;
a Sheet linked there still works.)

- **Reading it** needs no key: `bin/video-script.py --fetch` downloads the Doc's Markdown export
  (the first Google Docs or Sheets link under "Script" at the top) and keeps its table as
  `docs/video-script.csv` (in git), rewriting it only when the script changed; without the
  network the last one is kept. The tools read the Doc each time they run, so edit the Doc, not
  a copy (to make your own video, see "Make your own video using this method" above). That CSV
  is the one snapshot of the script: the Script table at the top of https://multiply.by/video/
  is made from it (`make`), and `make-video.py` first remakes that page (`make
  video/index.html`, which brings the CSV up to date), then builds from the CSV. This
  file has no copy of the table. Commit the CSV and this file with a video worth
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

What a Video cell can hold, and what the screen shows:

- A page address alone shows the page on a phone, still, fresh (no saved progress).
- A page address + `(played: ...)` shows the game played as `store-assets.py` plays it: real
  answers, a mouse pointer, the game's sounds under the voice.
- A page address + `(scrolled ...)` shows the page scrolling smoothly over the scene: to the
  bottom, to or until an element or words on the page ("scroll to Optimus"), or by a number of
  lines ("scroll 3 lines in 2s"; a line is the body text's line height).
  A scroll can also go to one item of a game's facts by its number, on the game's finish screen or
  on the Catalog: "scroll slowly to robot 3" ends with the third robot at the top (on the Catalog
  its address is multiply.by/catalog/#robot-3). The items are numbered from 1 in page order.
- A picture (a file in the repo, a served file or a picture's address) is cropped to fill the
  upright frame around its middle, slowly zooming in (2% over the scene).
- A video file is cut to the scene's length.
- A description of a picture, e.g. "Photorealistic images of typical classrooms in ...", becomes
  pictures made by an image model in stage 1, one per thing named, shown one after another over
  the scene with the slow zoom.
- `title:` + words shows a card in the site's colours: white, blue #2563eb text, the dark red
  #991b1b "x".
- An empty cell fails the row in stage 1: every scene needs an image.

Phone pages are recorded upright at 405 x 720 with 8/3 pixels per point, as for the store
screenshots: exactly 1080 x 1920, so a page fills the whole frame. The bold heading, if any,
stands in a white band over the top 240 px (where the site's title band is), in blue #2563eb.
Keep anything important out of the bottom 320 px: YouTube's buttons and the caption cover it.

## How to make it

The video is made in two stages. Stage 1 creates every row's image, each in its own task with its
own model call. Stage 2 makes the narration from the Audio column and combines it with the
images. `python3 bin/make-video.py` runs both; `--stage 1` or `--stage 2` runs one, `--row NN`
remakes one row's image, and `--site URL` records another copy of the site. By default stage 2
makes only the website's video: `promo.mp4`, its poster and captions. `--all` also makes the
YouTube files and `promo.webm` (the slowest encodes): use it only when they are asked for, for a
release.

Stage 1 takes about 15 minutes and costs about $0.20 in model calls (13 rows). Stage 2 takes
about half an hour with 2 CPUs and about a minute with 16, most of it the slow zoom over still
pictures. Run them in the background.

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
   names that row, not even by `--force`. **The last row is always made again** (its program
   kept, so no model call), at every build: its last frame stays on screen after the video ends,
   so it must show the site as it is at the build, not as it was when the row was first made.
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
   scroll step marked `"slow"` (e.g. `("scroll", 8, "slow")`), which is never sped up. So are
   answers played "at normal speed": an answer step marked `"slow"` (`("answer", "wrong",
   "slow")`).
3. **Put it together** with ffmpeg: 0.4 s cross-fades between scenes, the voice at full level,
   the game's sounds raised so their loudest peaks at -1 dB, then 6 dB lower under the voice
   (18 dB lower could not be heard) and at full level between lines. Music goes in only if the
   owner adds `video/music.mp3`, a track they have the right to use, 20 dB under the voice. Then the loudness goes to -14 LUFS.
4. **Encode** the two versions, the captions, the thumbnail and the poster, with the settings in
   the first table. **Only the YouTube version gets an end hold:** its last frame stays on screen
   5 s longer, in silence (ffmpeg's `tpad=stop_mode=clone:stop_duration=5` and `apad=pad_dur=5`),
   because YouTube goes back to the cover picture when a video ends, while the website's player
   stays on the last frame. 5 s is also the shortest end screen YouTube allows. `promo.mp4`,
   `promo.webm` and the captions are unchanged: the last caption ends where it did.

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
- **Google Play:** the store listing's video is this one: its YouTube link (it replaced
  `android/assets/multiply.mp4`, the Robot game played through).

Remake the video after a game shown in it is rebuilt.
