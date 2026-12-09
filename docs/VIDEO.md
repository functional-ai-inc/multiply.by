# The multiply.by promo video

Notes for making the promo video, in two versions: one for the website and one for YouTube. The
script is a Google Sheet (under "The script" below): edit it there and the next build uses it.
This page is also at https://multiply.by/video/.

An AI agent follows these notes, like the Android notes, on any machine with Python, Playwright's
Chromium and ffmpeg. It writes `bin/make-video.py` the first time and reruns it after that. If a
step fails, say which stage, row and step, and show the error.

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
Sheet1: column A is the Script, column B the Image Source, row 1 their headings, one scene per row
from row 2, in order. Anyone with the link can view it; the owner edits it like any sheet.
`make` copies it into the appendix at the end of this file (`bin/video-script.py`), so its
rows can be read here and on GitHub; the copy is never edited.

- **Reading it** needs no key: `make-video.py` downloads
  `https://docs.google.com/spreadsheets/d/1zoAzJbrtwC07F2Gb0EB5oKMCucDmBHTBSEE5nVV1FO8/export?format=csv&gid=0`
  and keeps the copy it built from in `build/video/script.csv`.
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
remakes one row's image, and `--site URL` records another copy of the site.

### Stage 1: the images

Each row's Image Source becomes one image: `build/video/NN/image.png`, or `image.mp4` for a page
that is played or scrolled. The rows are separate tasks, so they can run side by side and one can
be remade alone.

1. **Check the row.** The address loads, or the picture or clip exists; if not, the row fails.
2. **One model call for the row.** The model named in `video/model` (like a game's `model` file)
   gets only that row's Image Source, the frame size (1080 x 1920 upright, 30 fps) and the layout rules
   under "The script". It answers with what makes the image: an HTML page that Chromium renders
   for a title card or a picture layout, or a Playwright script that records the page with the
   screencast, mouse pointer and sound recorder of `android/store-assets.py`.
3. **Run the answer as it is.** It is never sent back to the model to fix, as with the games. A
   row whose image fails is fixed by rewording its Image Source, then remade alone.
4. **Keep the row's files** in `build/video/NN/`: the image, the game's sound if it was recorded,
   the model's answer, a `build.txt` (model, tokens, cost, time) and one frame from the middle
   for the contact sheet.

### Stage 2: narration and assembly

Stage 2 calls no model for pictures. It starts only when every row has its image, and lists any
that are missing.

1. **The voice.** Each Script line, without its bold heading, becomes
   `build/video/NN/voice.mp3`. It goes first to OpenAI's text-to-speech with `~/.openai-key`,
   then to Gemini's with `~/.google-key`: one calm, friendly voice for every line. A recording of
   the owner's own voice, `video/voice/NN.mp3`, replaces the generated one. With no key and no
   recording, the video has captions and no voice. Never print a key.
2. **The scene lengths.** ffprobe gives each voice file's length; the scene lasts that plus
   0.6 s, at least 3 s, unless the row gives its own time. A still image gets the slow zoom. A
   clip is cut to fit, or holds its last frame.
3. **Put it together** with ffmpeg: 0.4 s cross-fades between scenes, the voice at full level,
   the game's sounds 18 dB lower under the voice and at full level between lines. Music goes in
   only if the owner adds `video/music.mp3`, a track they have the right to use, 20 dB under the
   voice. Then the loudness goes to -14 LUFS.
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

## Appendix: the script

Made by `make` (`bin/video-script.py`) from the Google Sheet [Multiply.by Promo Video](https://docs.google.com/spreadsheets/d/1zoAzJbrtwC07F2Gb0EB5oKMCucDmBHTBSEE5nVV1FO8/edit?gid=0#gid=0), the script itself: edit the sheet, not this copy.

| # | Script | Image Source |
|---|---|---|
| 1 | The multiplication table is taught in classrooms around the world. It's the most universal academic requirement for young children. But it amounts to memorizing a lot of numbers, and children often lack the motivation to learn it. | Photorealistic images of typical classrooms in these countries: USA, China, Russia, Iran, Ethiopia, Germany. The image should show the teacher and some students in their usual school clothes. The blackboard shows a multiplication problem, other things on the wall represent what a typical 2nd grade classroom would have in that country. |
| 2 | That's where multiply.by comes in. | https://multiply.by/ (the game board, scrolled slowly from top to bottom) |
| 3 | Pick a game: trains, dinosaurs, robots, planets and more. | https://multiply.by/ (the game board, scrolled slowly from top to bottom) |
| 4 | Let's try the Robot Workshop first. | https://multiply.by/robot/ (played: 5 right answers, with the game's sounds) |
| 5 | Every answer moves something along. | https://multiply.by/trains/ (played: 5 right answers, with the game's sounds) |
| 6 | A wrong answer teaches the right one, and the question comes back later. | https://multiply.by/robot/ (played: 1 wrong answer, then 2 right) |
| 7 | Dot Array shows what multiplying means: rows times columns. | https://multiply.by/dots/ (played: 3 right answers) |
| 8 | Finish a set, and there's a reward. | https://multiply.by/dino/ (played to the finish screen, the rest fast) |
| 9 | Each game was built by an AI model from a short prompt. | https://multiply.by/build-it/ (scrolled to the first game's prompt) |
| 10 | The prompt is public. Paste it into any chatbot and build your own. | https://multiply.by/trains/prompt/ |
| 11 | Free on the website, and on Google Play with no ads. | android/assets/phone/phone-05-games.png beside the Google Play badge, google-play.png |
| 12 | **multiply.by** Play now. | title: the logo, https://multiply.by and the Google Play badge (4 s) |
