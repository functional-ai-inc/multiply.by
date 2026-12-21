# multiply.by on F-Droid

Notes for putting the multiply.by Android app on F-Droid (https://f-droid.org), the app store of
free and open-source Android apps. Status on 2026-12-18: submitted and closed the same day
([merge request 62913](https://gitlab.com/fdroid/fdroiddata/-/merge_requests/62913); all its
checks, `fdroid build` included, had passed). F-Droid takes an app only after **6 months of
public development**, and the repo went public on 2026-11-12: resubmit from **2027-05-12**, with
F-Droid's merge request template (see "Submitting").

The app itself, its build and its Google Play release are in
[the Android app notes](https://multiply.by/android/) (`docs/ANDROID.md`); this page is only
what F-Droid adds.

## Why F-Droid

- **The app fits it:** MIT license, only AndroidX libraries (no Google Play Services, Firebase,
  ads or tracking), works offline, collects no data. F-Droid shows such an app with no
  "anti-features" warnings.
- **The site's promise:** open source, build it yourself. F-Droid builds the app from the public
  code, so anyone can check that what they install is what the repo holds.
- **More people:** phones and tablets without Google Play (de-Googled phones, some schools'
  devices) can install it.

## How F-Droid builds the app

F-Droid builds every app on its own servers from a **tagged commit** of the app's public repo,
with **no network** beyond fetching the code, and signs it with **its own key**.

- **The pages:** the app carries the site's pages (the games, About, How It's Made, their pictures),
  which `android/gather-assets.py` copies from the web server's folder or downloads from
  https://multiply.by. F-Droid can do neither, and the built pages stay out of the main repo
  (only sources are tracked). So each release's pages go into a separate public repo,
  https://github.com/functional-ai-inc/multiply.by-app-pages (its `site/` folder is the app's
  `app/src/main/assets/site/`; generated, never edited by hand). The main repo has it as a git
  submodule at `android/pages`, so each tagged release records exactly which snapshot it was
  built with. A plain `git clone` does not fetch it (the website build does not need it);
  F-Droid's `submodules: true` does.
- **The build:** when `app/src/main/assets/site/` is empty, Gradle copies `android/pages/site/`
  in (`app/build.gradle.kts`, the `preBuild` step). Anyone can build the same way:
  `git clone --recurse-submodules https://github.com/functional-ai-inc/multiply.by.git`, then in
  `android/` `./gradlew assembleDebug` (no `gather-assets.py`).
- **Signing:** a release build normally stops without the Play upload key. `-Punsigned` (a
  Gradle property) lets it run unsigned, and F-Droid then signs it with its key.
- **Updates:** F-Droid's bot checks the repo for new tags (`v1.0-12` style) and builds each one,
  so nothing is sent to F-Droid for a new release.

## How It's Made the F-Droid way

Anyone can run the same build F-Droid runs: from the code on GitHub alone, with the pages of the
last release from the pages repo. What an AI agent does when asked to "build the app the F-Droid way using https://multiply.by/f-droid":

1. **Tools:** Java 17 or newer, the Android SDK (API 36) and git, installed in the user's own folders if
   missing, with no root, exactly as in "Build the app yourself" in
   [the Android app notes](https://multiply.by/android/) (about 2 GB of disk, 8 GB of RAM;
   Linux, Mac or Windows). Python is not needed.
2. **The code with the pages:**
   `git clone --recurse-submodules https://github.com/functional-ai-inc/multiply.by.git`, then
   `cd multiply.by/android`. In an existing clone: `git pull` and `git submodule update --init`.
   To build a released version as F-Droid did, check out its tag first (`git checkout v1.0-12`,
   then `git submodule update --init`).
3. **Build:** `./gradlew assembleRelease -Punsigned` (Windows: `gradlew.bat`). Gradle copies the
   pages from `pages/site/` into the app (the build says "Games copied from the pages
   submodule") and makes `app/build/outputs/apk/release/app-release-unsigned.apk`: what F-Droid
   builds before signing it with its own key.
4. **Sign it to install it** (a phone refuses an unsigned APK): make a key once with
   `keytool -genkeypair -keystore my-key.jks -storetype PKCS12 -alias me -keyalg RSA -keysize
   4096 -validity 10000`, then with the SDK's build tools
   `apksigner sign --ks my-key.jks --out multiply-by.apk app-release-unsigned.apk`
   (`apksigner` is in the SDK's `build-tools/36.0.0/`). Keep the key: updates must be signed
   with it. Like any build of your own, it cannot be installed over the Play or F-Droid version:
   uninstall that first.
5. When the build is done, print the full path of the signed APK, so the person who asked for it
   can find it. If a step fails, say which step and show the error.

## Every release

Done as steps 6 and 7 of "Play release, step by step" in
[the Android app notes](https://multiply.by/android/), so the Play and F-Droid versions are the
same build of the same pages:

6. **Pages snapshot:** the pages that release was built with are copied into the pages repo,
   committed ("Pages snapshot for versionCode N") and pushed.
7. **Version and tag:** `app/build.gradle.kts` and the submodule pointer are committed together
   ("Android: versionCode N"), the commit is tagged `v{versionName}-{versionCode}` (e.g.
   `v1.0-12`), and both are pushed. The commit also carries the F-Droid listing's
   `changelogs/N.txt` (see "Store listing"), and the listing's texts and pictures when they
   changed.

F-Droid then builds the tag within a few days. A new or rebuilt game reaches F-Droid users only
with a new release, as with Play.

## Installing from F-Droid and from Play

F-Droid's signing key differs from the one Google Play uses, so a phone with the Play version
cannot update it from F-Droid, or the other way round: uninstall one to install the other. Both
use the same package name, `multiply.by.app`, and the games' progress is kept in the app's own
storage, so it is lost on uninstalling.

## Store listing

F-Droid reads the listing from the repo, in the fastlane layout:
`android/fastlane/metadata/android/en-US/` with `title.txt`, `short_description.txt`,
`full_description.txt`, `changelogs/{versionCode}.txt`, `images/icon.png` (512 x 512) and
`images/phoneScreenshots/` (F-Droid looks for a `fastlane/` folder anywhere in the repo), plus
`images/featureGraphic.png`. Made on 2026-12-18 from the Play listing: the texts are
`android/assets/listing.txt`'s app name, short and full description, word for word (limits 50,
80 and 4000 characters; a change to one is made to the other); the pictures are copies of
`android/assets/icon-512.png`, `feature-graphic.png` and `phone/` (made by `store-assets.py`),
tracked here because F-Droid reads them from the repo. F-Droid shows the listing of the tag it
builds, so a change reaches it with the next release. Each release adds
`changelogs/{versionCode}.txt`: what changed for the user, plain text, at most 500 characters.

## Submitting (once)

1. **A release built the new way:** done; `v1.0-12` to `v1.0-17` were all made with steps 6 and
   7, and `v1.0-17` builds the F-Droid way (checked on 2026-12-18).
2. **The store listing** (above): committed after `v1.0-17`, so the first tag that has it is
   `v1.0-18`, the one submitted.
3. **Six months in public:** F-Droid's
   [inclusion policy](https://f-droid.org/docs/Inclusion_Policy/) wants an app developed in public
   for at least 6 months, unless it has proven users, its author already maintains apps on
   F-Droid, or it is made for one event. The repo went public on 2026-11-12, so from 2027-05-12
   (or sooner once the Play release has users, said in the merge request with the numbers).
4. **The metadata file:** a merge request to https://gitlab.com/fdroid/fdroiddata adding
   `metadata/multiply.by.app.yml` (needs a GitLab account: the owner's). Or a request at
   https://gitlab.com/fdroid/rfp ("Request For Packaging") for F-Droid's volunteers to do it.
   First sent on 2026-12-18 from the owner's fork (`john.roseman/fdroiddata`, branch
   `multiply.by.app`, kept for the next try) as
   [merge request 62913](https://gitlab.com/fdroid/fdroiddata/-/merge_requests/62913), closed
   for the 6 months and for not following the template. What was sent (on resubmitting, the
   newest tag's numbers and full commit hash):

   ```yaml
   Categories:
     - Educational Game
     - Science & Education
   License: MIT
   AuthorName: Functional AI Inc.
   WebSite: https://multiply.by/
   SourceCode: https://github.com/functional-ai-inc/multiply.by
   IssueTracker: https://github.com/functional-ai-inc/multiply.by/issues

   AutoName: Multiply.by

   RepoType: git
   Repo: https://github.com/functional-ai-inc/multiply.by.git

   Builds:
     - versionName: '1.0'
       versionCode: 18
       commit: 30f4a73443df739189e381157ad894e64755d37d
       subdir: android/app
       submodules: true
       gradle:
         - yes
       gradleprops:
         - unsigned

   AutoUpdateMode: Version
   UpdateCheckMode: Tags
   CurrentVersion: '1.0'
   CurrentVersionCode: 18
   ```

   The categories must be names from F-Droid's list, `config/categories.yml` in fdroiddata
   ("Education" and "Games" are not; checked 2026-12-18). `commit` is the tag's full commit hash,
   which reviewers ask for instead of the tag name; F-Droid's bot fills in later ones itself.

5. **The merge request:** F-Droid's own template,
   [Default.md](https://gitlab.com/fdroid/fdroiddata/-/blob/master/.gitlab/merge_request_templates/Default.md),
   filled in exactly: its two questions answered (what the app does, with screenshots; why it
   was written and what it has that similar F-Droid apps lack), every checklist item ticked or
   explained (reproducible builds: say the app is signed with F-Droid's key), title
   "New app: Multiply.by". The first try replaced the template with its own text and was closed
   for it. Also say:
   - The pages in the submodule are the app's code: readable HTML and JavaScript, MIT, generated
     by AI models from the prompts in the main repo (each page's SOURCE button shows its prompt).
   - The links to the website open in the browser behind a parental gate; some website pages
     carry ads, the app has none and collects nothing.

A reviewer test-builds the app and may ask questions; expect a few weeks; a merge request that
breaks a rule is closed at once, with the reason. GitLab emails the
owner each comment; answers go on the merge request page. After the merge F-Droid builds and
signs the app, and it shows at https://f-droid.org/packages/multiply.by.app/ within a few days
(nothing tells the owner: check the page). Then a short post in the F-Droid forum's app
announcements (https://forum.f-droid.org) helps people find it: what the app does, no ads or
tracking, and the F-Droid link.

## Not chosen, and why

- **The built pages in the main repo:** it tracks only sources; the pages are generated.
- **An F-Droid "srclib"** (the pages repo named in F-Droid's metadata instead of a submodule):
  every release would need a hand edit in fdroiddata to name the new snapshot; with the
  submodule F-Droid's bot updates by itself.
