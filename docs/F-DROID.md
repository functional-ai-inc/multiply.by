# multiply.by on F-Droid

Notes for putting the multiply.by Android app on F-Droid (https://f-droid.org), the app store of
free and open-source Android apps. Status on 2026-12-07: prepared, not submitted yet.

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

- **The pages:** the app carries the site's pages (the games, About, Build It, their pictures),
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

## Every release

Done as steps 6 and 7 of "Play release, step by step" in
[the Android app notes](https://multiply.by/android/), so the Play and F-Droid versions are the
same build of the same pages:

6. **Pages snapshot:** the pages that release was built with are copied into the pages repo,
   committed ("Pages snapshot for versionCode N") and pushed.
7. **Version and tag:** `app/build.gradle.kts` and the submodule pointer are committed together
   ("Android: versionCode N"), the commit is tagged `v{versionName}-{versionCode}` (e.g.
   `v1.0-12`), and both are pushed.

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
`images/phoneScreenshots/` (F-Droid looks for a `fastlane/` folder anywhere in the repo). Not
made yet: it comes from the Play listing, `android/assets/listing.txt`, `android/assets/icon-512.png`
and the phone screenshots in `android/assets/phone/` (made by `store-assets.py`).

## Submitting (once)

1. **A release built the new way:** the next Play release with steps 6 and 7 makes the first
   tag F-Droid can build.
2. **The store listing** (above), committed.
3. **The metadata file:** a merge request to https://gitlab.com/fdroid/fdroiddata adding
   `metadata/multiply.by.app.yml` (needs a GitLab account: the owner's). Or a request at
   https://gitlab.com/fdroid/rfp ("Request For Packaging") for F-Droid's volunteers to do it.
   A first draft:

   ```yaml
   Categories:
     - Education
     - Games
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
       versionCode: 12
       commit: v1.0-12
       subdir: android/app
       submodules: true
       gradle:
         - yes
       gradleprops:
         - unsigned

   AutoUpdateMode: Version
   UpdateCheckMode: Tags
   CurrentVersion: '1.0'
   CurrentVersionCode: 12
   ```

4. **Say in the merge request:**
   - The pages in the submodule are the app's code: readable HTML and JavaScript, MIT, generated
     by AI models from the prompts in the main repo (each page's SOURCE button shows its prompt).
   - The links to the website open in the browser behind a parental gate; some website pages
     carry ads, the app has none and collects nothing.

A reviewer test-builds the app and may ask questions; expect a few weeks.

## Not chosen, and why

- **The built pages in the main repo:** it tracks only sources; the pages are generated.
- **An F-Droid "srclib"** (the pages repo named in F-Droid's metadata instead of a submodule):
  every release would need a hand edit in fdroiddata to name the new snapshot; with the
  submodule F-Droid's bot updates by itself.
- **IzzyOnDroid** (an F-Droid-compatible repository that takes a signed APK from GitHub
  Releases): quicker to get into, but less visible, and it would need an APK release on GitHub
  for every version. Possible later, alongside.
