# multiply.by on the Amazon Appstore

Notes for putting the multiply.by Android app on the Amazon Appstore, the app store of Amazon's
Fire tablets, which have no Google Play. Status on 2026-12-21: not submitted yet; the app's
Amazon edition (`-Pamazon`, below) is written but not yet built or tried on a Fire tablet.

The app itself, its build and its Google Play release are in
[the Android app notes](https://multiply.by/android/) (`docs/ANDROID.md`); this page is only
what the Amazon Appstore adds.

## Why the Amazon Appstore

- **Fire tablets are kids' tablets:** cheap, with Kids editions (a rugged case, parental controls,
  Amazon Kids profiles), and many are in children's hands. They run Fire OS, which is Android
  underneath but has no Google Play: there, the Appstore is where parents look for apps.
- **It will matter less over time:** from 2025 Amazon's new tablets ("Alexa Tablets") run full
  Android with Google Play, and in August 2025 Amazon closed its Appstore on ordinary Android
  phones. The Appstore stays on Fire tablets and Fire TV: it is for the Fire tablets already in
  use.
- **Easy to get into:** the developer account is free, and there is no closed test with 12
  testers first (Google Play's rule for a new personal account). Review takes a few days.

## The Amazon edition of the app

The same app, same app id (`multiply.by.app`) and same pages, built with `-Pamazon`:

    ./gradlew assembleRelease -Pamazon

(after `python3 gather-assets.py`, as for Play). It differs in one thing: **it never sends
anyone to Google Play.** The Appstore rejects apps that link to another store, and a Fire tablet
has no Google Play anyway. So, on every page (`setUpAmazon` in `MainActivity.kt`, a script the
app adds; the generated pages are not edited):

- the trademark lines that name Google Play and any line that links to the Play listing are
  hidden (the footer's badge and the lines under it are hidden in every Android build);
- "Rate it on Google Play" becomes "Rate it on the Amazon Appstore", linking to the app's
  Amazon page (https://www.amazon.com/gp/mas/dl/android?p=multiply.by.app, which a Fire tablet
  opens in the Appstore);
- a Play listing link the script missed opens that Amazon page instead (after the parental gate,
  like every link that leaves the app).

Builds without `-Pamazon` (Play, F-Droid, debug) are unchanged.

- **Upload an APK** (`app/build/outputs/apk/release/app-release.apk`). The Appstore also takes an
  App Bundle, but an APK is simpler to check.
- **Signing:** signed with the upload key, like the Play build. It is a separate app from the
  Play one for Android anyway: a phone never has both stores' copies.
- **Version:** `versionCode` as in `app/build.gradle.kts`; the Appstore keeps its own list, so
  the Amazon build of each Play release can use the same number.
- **minSdk 24** (Android 7) covers Fire OS 6 and newer (Fire tablets from 2017 on). Older Fire
  tablets (Fire OS 5) will not be offered the app.

## Before submitting: test on a Fire tablet

The Appstore asks for a test on a real device (its presubmission checklist). On a Fire tablet:

1. Settings > Security & Privacy > **Apps from Unknown Sources**: on for the file manager or
   browser that opens the APK (in the parent's profile, not an Amazon Kids profile).
2. Copy the Amazon APK over (USB, or a download link) and install it.
3. Check: every game opens and plays to the finish screen; the footer shows no Google Play badge;
   About's "Rate it on the Amazon Appstore" opens the Appstore after the parental gate; Back
   works; the app survives being sent to the background and brought back.
4. In the parent's profile, add the app to a child's **Amazon Kids** profile (Parent Dashboard,
   or Settings > Amazon Kids > Add content > Apps) and open it there: that is how most children
   will use it.
5. Turn Unknown Sources off again.

Amazon's free **Live App Testing** can send a test build to testers' Fire tablets through the
Appstore itself, if no tablet is at hand.

## Submitting (the owner, in the Amazon Developer Console)

Only the owner can do this: it needs the owner's Amazon account.

1. **Account:** https://developer.amazon.com, sign in, create the developer account (free) as
   Functional AI Inc. Tax and payment details are asked only for paid apps; this one is free.
2. **Add a New App** > Android. **App title:** "Multiply.by – Times Tables" (as on Play).
   **Category:** Education (or Kids > Educational).
3. **Upload the APK** (the Amazon edition). Device support: Fire tablets; untick Fire TV (the
   games need touch). Leave Amazon DRM off (the app is open source and free).
4. **Store listing:** short and long descriptions from `android/assets/listing.txt` (the Play
   texts; check that nothing in them names Google Play). Pictures from
   https://multiply.by/android/assets/:
   - **Icons:** `icon-512.png` (512 x 512) and `amazon-icon-114.png` (114 x 114; made by
     `python3 bin/render-svg.py android/icon.svg android/assets/amazon-icon-114.png 114`).
   - **Screenshots:** 3 to 10, from `phone/` or `tablet-7/` (both 1080 x 1920, one of the
     Appstore's sizes; `tablet-10/` is 1440 x 2560, which is not). Take the games and About,
     not Build It's AI-chat pictures first.
   - **Promotional image** (optional): `feature-graphic.png` (1024 x 500).
5. **Content rating and target audience:** the same answers as Play's
   (`android/assets/play-console.txt`): for children (6-8 and 9-12), no ads, no in-app
   purchases, no data collected, no account, links out of the app behind a parental gate. That
   puts the app under Amazon's **Child-Directed App (COPPA) Policy**, which it meets as it is.
   **Privacy policy URL:** https://multiply.by/privacy/mobile-app/.
6. **Submit.** Review takes a few days; a rejection says why. Fix the cause in the app or the
   listing, never by hiding it.

## Each release

After a Play release (ANDROID.md, "Release build"), build the same commit with `-Pamazon` and
upload that APK as a new version in the Developer Console. No automatic updates from the repo,
as F-Droid has.
