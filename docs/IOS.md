# multiply.by as an iPhone and iPad app (App Store)

Notes for building the multiply.by games as an iOS app on GitHub's macOS runners, with no Mac of
our own. `ANDROID.md` (https://multiply.by/android/) describes the Android app, which this one
copies wherever it can. **Status (2026-11-29):** the project and the workflow are in the repo;
the app has not been uploaded to App Store Connect yet (the Apple developer account comes first).

If a step fails, say which step and show the error.

## Why GitHub Actions

An iOS app can only be built with Xcode, which runs only on macOS, which Apple licenses only on
Apple hardware. GitHub's hosted macOS runners are real Macs with Xcode installed, and they are
**free for public repositories** (functional-ai-inc/multiply.by is public). A workflow in the
repo builds the app, signs it and uploads it to App Store Connect; testing is on a real iPhone
through TestFlight. No step needs a Mac in our hands, and the workflow can be started from any
computer, the web server included (`gh workflow run`).

Other ways, not chosen: Xcode Cloud (25 hours a month with the developer membership, but set up
from Xcode on a Mac), Codemagic or Bitrise (free tiers, another account to keep), a rented Mac
(AWS EC2 Mac, Scaleway, MacinCloud: about $1 an hour, at least 24 hours per Mac on AWS and
Scaleway). A rented Mac for a day stays useful as a fallback, to look at a problem in Xcode or
the simulator by hand.

## Costs

- **Apple Developer Program:** $99 a year, as Functional AI Inc. (an organization account needs
  the D-U-N-S number, as Google Play did). Apple charges nothing per app or download for a free
  app.
- **Builds:** free (public repo). For a private repo, macOS minutes would count ten times
  against the plan's allowance.
- The app is free with no ads and no purchases, like the Android app (`ANDROID.md`, "Free, and
  no monetization needed").

## Build the app yourself

**With no Mac (a fork on GitHub):** fork https://github.com/functional-ai-inc/multiply.by, turn
on Actions in the fork, and push any change to `ios/` (or run the workflow by hand, job
"check"): the workflow's **check** job builds the app. It needs no account and no secrets; a
green run proves the app compiles, and its artifact holds an unsigned `.ipa` you can sideload on
your own iPhone ("Testing", way 1).

**On a Mac with Xcode** (the newest Xcode from the App Store; Python 3 comes with Xcode's
command-line tools):

1. Get the code: `git clone https://github.com/functional-ai-inc/multiply.by.git` and
   `cd multiply.by`.
2. Get the games: `python3 android/gather-assets.py --web ios/site` (about 5 MB from
   https://multiply.by; the built pages are not in the repo). Run it again to pick up new games.
3. Make the Xcode project: install XcodeGen (`brew install xcodegen`, or without Homebrew the
   `xcodegen.zip` from https://github.com/yonaskolb/XcodeGen/releases unpacked in your own
   folders), then `cd ios` and `xcodegen`. It writes `MultiplyBy.xcodeproj` and `Info.plist`.
4. Build: `open MultiplyBy.xcodeproj`, pick an iPhone simulator, press Run. Or on the command
   line: `xcodebuild build -project MultiplyBy.xcodeproj -scheme MultiplyBy -destination
   'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO`. On your own iPhone: choose your
   team under Signing & Capabilities (a free Apple ID works, but the app stops after 7 days) and
   a bundle ID of your own.
5. When the build is done, print where the app is (Xcode: Product > Show Build Folder; the
   command line prints the `.app` path), so the person who asked for it can find it.

## The project (`ios/`)

Everything is plain text, so nobody has to open Xcode:

- `project.yml`: the project for **XcodeGen**, which writes `MultiplyBy.xcodeproj` and
  `Info.plist` (generated, git-ignored). Bundle ID `by.multiply.app` (the Android app's is
  `multiply.by.app`; the stores are separate, and a bundle ID never changes after the first
  upload), display name "Multiply.by", iPhone (upright) and iPad (every way: iPad apps must
  allow all four for Split View, and the games fit landscape), iOS 16 or later, light
  appearance, `MARKETING_VERSION` (e.g. 1.0, what users see) set here, `CURRENT_PROJECT_VERSION`
  (the build number) set by the workflow, `ITSAppUsesNonExemptEncryption` NO (no
  export-compliance question at each upload).
- `Sources/`: Swift, no packages: `App.swift` (the app and its one window),
  `WebViewController.swift` (the full-screen `WKWebView`, address rules, share, the page script),
  `SiteFiles.swift` (serves the bundled files and the in-app 404 page), `ParentalGate.swift`.
- `Assets.xcassets`: `AppIcon` (one 1024 x 1024 PNG, the Android app's `android/icon.svg`
  rendered by `make ios-icon` with no transparency; iOS draws the rounded corners) and
  `LaunchBackground` (#fafaf9, the launch screen).
- `site/`: the bundled pages, filled by the Android script,
  `python3 android/gather-assets.py --web ios/site` (git-ignored). Same pages, same `files.txt`,
  nothing to maintain twice.
- `ExportOptions.plist`: how the archive is exported and uploaded (the team ID is filled in by
  the workflow).
- `.github/workflows/ios.yml` (at the top of the repo): the workflow (below).

## How the app works (as on Android)

- **Same pages, unchanged.** Never edit a generated page. The app serves `site/` itself and keeps
  the pages' addresses as close to `https://multiply.by/...` as WebKit allows:
  - WebKit does not let an app answer `https` requests (`WKURLSchemeHandler` refuses the
    built-in schemes), so the pages are served from a custom scheme,
    `multiplyby://multiply.by/...` (`SiteFiles`), with `index.html` added to a path ending in
    `/` and the MIME type from the extension, like `SiteFiles.kt`. A folder without its slash
    (`/trains`) is loaded as `/trains/`. localStorage works per origin as on the website (saved
    progress, `multiply_last_game`), as in other apps built on a custom scheme (Capacitor's
    `capacitor://localhost`).
  - Addresses written as `https://multiply.by/...` in `href`, `src`, `action` and `poster`
    attributes and in CSS `url(...)` are turned into the custom scheme as each HTML or CSS file is
    served (in memory, never on disk). Text inside a page (the prompt box SOURCE opens, the share
    text) is not touched, so a copied prompt keeps its real addresses.
  - Pictures and files the pages' scripts ask for (the finish screen's games grid's thumbnails, the
    game board's screenshots) are turned around by a document-start script (`pageScript`): the `src`
    setters, `setAttribute`, elements made from HTML text, `fetch` and `XMLHttpRequest`.
    `decidePolicyFor` does the same for any navigation that still asks for
    `https://multiply.by/...`.
  - Any other address (other sites, mailto:, ...): the parental gate, then Safari or the right
    app. The gate is asked ONCE PER ADDRESS (since 2026-12-13, as on Android): once the sum
    is answered, the link's full address is kept in `UserDefaults` (`parentalGateLinks`) and a
    later tap on it opens with no question (another address on the same site asks again); share
    and the rating sheet always ask. Every web request (`http`, `https`, `ws`) is blocked by a
    content rule list, so no page can load outside code: the safety net of "No ads", as on
    Android.
  - The promo video is not bundled (as on Android): Video, the video button and an address
    ending in #video post the `video` message (`pageScript`, 5), and the app asks the parental
    gate, then opens https://multiply.by/#video in Safari.
- **No ads:** the web view's user agent ends in `MultiplyByApp/VERSION`
  (`applicationNameForUserAgent`), so the website's rule in every spec with ads applies unchanged
  (`CLAUDE.md`, ADS).
- **Share:** the page script replaces `navigator.share` with a message to the app
  (`WKScriptMessageHandler`, name `share`), which asks the parental gate and opens the iOS share
  sheet (a popover in the middle on an iPad). A link built from the page's own address is turned
  back into https://multiply.by.
- **No way out past the gate:** no long-press menu or preview on links and pictures (it offers
  Open and Share). `target="_blank"` and `window.open` open in the same view.
- **alert(), confirm(), prompt():** shown as iOS alerts (WKWebView shows nothing for them on its
  own).
- **No division:** the same hiding style as `HIDE_SCRIPT`, and /divide addresses go to
  /games/ inside the app (now a page that sends it on to /, the game board).
- Service worker: none (/sw.js is not bundled; Build It's `pwa.js` sees `MultiplyByApp` and
  removes the "install the web app" line). Edge to edge with the page padded clear of the notch
  and home bar on a #fafaf9 background, no rubber-band scrolling, back by swiping from the left
  edge (web view history). Sounds start after the first tap and follow the ring/silent switch.
  If iOS ends the page's process (memory), the page is reloaded.

**To check on a phone with the first TestFlight build:** saved progress survives closing the
app; the finish screen's grid and the game board show their pictures (none loads from the web:
Safari's Web Inspector on a Mac, or a phone in airplane mode); share, SOURCE and its copy button;
RESET's question; the parental gate on the first tap on each link (and on every share).

## The workflow (`.github/workflows/ios.yml`)

Two jobs on `macos-latest` (pin a version, e.g. `macos-26`, once it works; pick the Xcode with
`sudo xcode-select -s` if the default is not the one App Store Connect requires: since April
2026 uploads must be built with the iOS 26 SDK or later):

1. **check** (every push to `main` and every pull request that touches `ios/`,
   `android/gather-assets.py` or the workflow, forks included; no secrets): gather the pages,
   `brew install xcodegen`, `xcodegen` in `ios/`, then build for the simulator with signing off.
   Proves the app compiles; anyone can see it pass. It then builds the app for iPhone, unsigned,
   and keeps two files as the run's artifact for 14 days: `MultiplyBy-unsigned.ipa` (to sideload,
   "Testing") and `MultiplyBy-simulator.zip` (the simulator app). Also started by hand:
   `gh workflow run ios.yml --ref main -f job=check`.
2. **release** (started by hand, on `main` only: Actions > iOS > Run workflow, or
   `gh workflow run ios.yml --ref main -f job=release`):
   - stops at once if a secret or the team ID is missing, naming it;
   - gathers the pages and generates the project, as above;
   - writes the App Store Connect API key from the secret to a file in `$RUNNER_TEMP`
     (`AuthKey_<id>.p8`), never in the repo or the log, and deletes it at the end;
   - `xcodebuild archive` for `generic/platform=iOS` with `CURRENT_PROJECT_VERSION` set to the
     run's number (every upload needs a higher build number; every run of the workflow, check or
     release, raises it), automatic signing and `-allowProvisioningUpdates` with the key: Xcode
     then makes and uses the certificate and profile itself in Apple's cloud, so no certificate
     file is kept anywhere;
   - `xcodebuild -exportArchive` with `ios/ExportOptions.plist` (`app-store-connect`,
     destination `upload`): signs and uploads the build to App Store Connect;
   - keeps the `.xcarchive` as a workflow artifact for 7 days.

About 10 minutes a run. The build appears in App Store Connect, then TestFlight, after Apple's
processing (minutes to an hour).

## Secrets (once)

In the repo's Settings > Secrets and variables > Actions; never in git:

| Name | Kind | What it is |
|---|---|---|
| `ASC_KEY_ID` | secret | The App Store Connect API key's ID (10 characters) |
| `ASC_ISSUER_ID` | secret | The issuer ID shown above the keys list (a UUID) |
| `ASC_KEY_P8` | secret | The whole text of the key file `AuthKey_<id>.p8` |
| `APPLE_TEAM_ID` | variable | The team ID (10 characters, Membership details at developer.apple.com) |

The key is made in App Store Connect, Users and Access, Integrations, App Store Connect API, with
the **Admin** role (cloud signing needs it). Apple lets you download it once: keep a copy where
the Android upload key's backup is. With `gh`, from a terminal of the owner's (the key file
stays out of every log): `gh secret set ASC_KEY_P8 < AuthKey_XXXXXXXXXX.p8`,
`gh secret set ASC_KEY_ID`, `gh secret set ASC_ISSUER_ID` (each asks for the value), and
`gh variable set APPLE_TEAM_ID --body XXXXXXXXXX`. GitHub never gives secrets to a workflow run
from a fork's pull request, so a fork can't use our key.

## Before the first upload (once, by hand)

1. Join the Apple Developer Program as Functional AI Inc. (D-U-N-S number).
2. Make the API key and set the secrets (above).
3. In App Store Connect, Apps, **+ New App**: iOS, name "Multiply.by – Times Tables", language
   English, bundle ID `by.multiply.app` (if it is not in the list yet, register it at
   developer.apple.com, Identifiers, or run the release workflow once: its archive step
   registers it, and the upload then fails until the app exists), SKU `multiply-by`. An upload
   needs the app's record to exist.
4. With the app's Apple ID (App Store Connect, App Information, "Apple ID", a number): make the
   rating card's tap open `https://apps.apple.com/app/id<APP_ID>?action=write-review` (after the
   parental gate, like the other outside links) instead of `AppStore.requestReview`, which Apple
   may not show (`WebViewController.swift`, the "review" message). The link always opens the
   App Store's Write a Review page.

## App Store release, step by step

What an AI agent does when the site owner asks it for "the App Store release using
https://multiply.by/ios". It can run on any computer with `git` and an authenticated `gh` (the
build itself is on GitHub's Macs), UNATTENDED: ask nothing, decide by these steps, and report
at the end.

1. **Code:** clone https://github.com/functional-ai-inc/multiply.by (or `git pull` an existing
   clone). The workflow gathers the current live games itself.
2. **Secrets:** `gh secret list --repo functional-ai-inc/multiply.by` shows `ASC_KEY_ID`,
   `ASC_ISSUER_ID` and `ASC_KEY_P8`, and `gh variable list` shows `APPLE_TEAM_ID` (never print or
   ask for their values). If one is missing, stop and point the owner to "Secrets (once)".
3. **Version:** leave `MARKETING_VERSION` in `ios/project.yml` as it is unless the owner's request
   names a new one (then change it, commit "iOS: version X.Y" and push first). The build number
   needs nothing: it is the run's number.
4. **Run:** `gh workflow run ios.yml --repo functional-ai-inc/multiply.by --ref main -f job=release`, then
   `gh run list --workflow ios.yml --limit 1` for its ID and `gh run watch ID --exit-status`
   (about 10 minutes). If it fails, `gh run view ID --log-failed | tail -n 80` and report the
   failing step and its error.
5. **TestFlight:** the build appears in App Store Connect (TestFlight tab) after Apple's
   processing; internal testers get it at once.

End with the run's address, the build number, and say which step, if any, was skipped or failed.
Submitting for review (App Store tab, the build, "Add for Review") stays with the owner.

## Testing

Four ways, from no account at all to the real thing:

1. **Sideload, free, no Mac (now):** run the check job (`gh workflow run ios.yml --ref main -f
   job=check`, or any push to `ios/`) and download its artifact
   (`gh run download RUN_ID -n MultiplyBy-N-unsigned`): `MultiplyBy-unsigned.ipa`. Install it
   with **Sideloadly** (https://sideloadly.io, Windows or Mac) or **AltStore**
   (https://altstore.io, with AltServer on Windows or Mac): plug the iPhone in with a cable, drop
   the `.ipa` in, sign in with **any Apple ID** (a free one is enough; a spare one is wiser, as the
   tool signs in to Apple with it). The tool signs the app for that phone. On the iPhone: Settings
   > General > VPN & Device Management, trust the Apple ID; and from iOS 16, Settings > Privacy &
   Security > **Developer Mode** on (the phone restarts). With a free Apple ID the app stops
   opening after **7 days** (sideload it again; AltStore can refresh it over Wi-Fi) and at most 3
   such apps can be on a phone. Sideloadly may change the bundle ID; that is fine for a test
   (saved progress lives with that copy only).
2. **In a browser, no phone:** the simulator app (`MultiplyBy-simulator.zip` from the same
   artifact) runs on https://appetize.io (upload it; the free plan gives a few minutes of
   streaming a month). Good for a quick look at layout and navigation; sound and touch feel need
   a phone.
3. **On a Mac:** Xcode's simulator (step 4 of "Build the app yourself"), with Safari's Develop
   menu for the page's console; or a cable to an iPhone and Run, with a free Apple ID as the
   team (the same 7-day limit).
4. **TestFlight (with the $99 account):** the release job's upload. Install TestFlight from the
   App Store and accept the invitation. Internal testers (people in our App Store Connect team,
   up to 100) get each build at once; external testers (up to 10,000, by email or a public link)
   after a short beta review of the first build. Builds last 90 days; no cable, no Developer Mode.

What to check, as for Android: play a game through to the finish screen with wrong answers (its
games grid shows its pictures), saved progress after closing the app, share, SOURCE and its copy
button, RESET's question, the sounds after the first tap, rotation on an iPad, and the parental
gate on the first tap on each link. The pages themselves can be tested in WebKit on Linux before
any app build: Playwright's `webkit` browser (`play-test.py`'s checks, in Safari's engine instead
of Chromium).

## App Store requirements

- **Kids category** (ages 6-8 and 9-11): no third-party ads or analytics (none), a parental
  gate before any link that leaves the app or any purchase (links and share), no data sent
  anywhere.
- **Privacy:** privacy policy URL https://multiply.by/privacy/mobile-app/ (`PRIVACY.md` names the Android
  app; it needs a line for the iOS app before submitting), App Privacy answers "Data Not
  Collected", age rating questionnaire (no objectionable content).
- **Guideline 4.2, minimum functionality:** Apple rejects apps that are a website in a frame.
  The case for this one: the games are bundled and work with no network, the app has no browser
  chrome, and it does not show the website. Say so in the review notes.
- **Guideline 2.3.10, other platforms:** Apple rejects apps whose metadata names other mobile
  platforms, and reviewers can apply it to what the app shows. So the app's page script
  (`WebViewController.swift`, `pageScript`) removes Google Play from every page: the footer's
  whole "Get the app" column (the text, badge, beta line and trademark line; the other two columns
  close up) and Build It's "Skip the build: get the
  ready-made app on Google Play." line; the Android card's trademark line becomes "Android is a
  trademark of Google LLC." The rating card (About, Build It) stays, as "Rate it on the App
  Store": after the parental gate it opens Apple's own rating sheet (`AppStore.requestReview`;
  guideline 5.6.1 allows no other review prompt). Apple shows that sheet at most three times a
  year and never in TestFlight builds, so a tap there may show nothing. The Android Build card itself
  stays: it builds an APK from open source, with no store. The website and the Android app are
  unchanged.
- **Review:** a person at Apple reviews every submission, updates included (usually a day or
  two).
- **Store listing (to do):** name "Multiply.by – Times Tables" (30 characters), subtitle,
  description, keywords, support URL, the 1024 x 1024 icon (from the app), screenshots for the
  6.9" iPhone (1320 x 2868) and the 13" iPad (2064 x 2752). `android/store-assets.py` can make
  them with these sizes added (an `ios/assets/` folder, like `android/assets/`). The answers to
  App Store Connect's forms go in `ios/assets/app-store-connect.txt`, like
  `android/assets/play-console.txt`.

## Your own version

From a fork, the check job works with no account. To put your own version on an iPhone you need
your own Apple developer account ($99 a year; for a test on your own phone a free Apple ID is
enough, with Sideloadly, AltStore or Xcode as in "Testing", but the app stops after 7 days): change the bundle ID (`PRODUCT_BUNDLE_IDENTIFIER`) and app name
(`CFBundleDisplayName`) in `ios/project.yml`, add your own key and team ID as your fork's secrets
and variable, make the app in App Store Connect, and run the release workflow. Keep the MIT
license's copyright notice.

## Not chosen, and why

- **Capacitor or another framework:** a few hundred lines of Swift do what is needed, with no
  packages to update.
- **A local web server in the app** (serving `http://localhost`): the same address problem as
  the custom scheme (the pages' links name https://multiply.by), and a server to keep alive.
- **Loading the live website:** shows the pages that will carry ads, needs the network, and is
  what guideline 4.2 rejects.
