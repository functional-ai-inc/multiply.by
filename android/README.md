# Android app

The multiply.by app on Google Play (`multiply.by.app`): a small Kotlin app that carries the site's games and plays them offline, with no ads.

- `app/`: the app (Gradle project).
- `gather-assets.py`: copies the site's pages into the app.
- `pages/`: a git submodule, the separate repo [multiply.by-app-pages](https://github.com/functional-ai-inc/multiply.by-app-pages) with the pages of the last release, for building without the network (F-Droid).
- `app-test.py`: plays every game in the app on an emulator (run by GitHub Actions).
- `store-assets.py`, `assets/`: the Play listing's pictures and texts.
- `fastlane/`: the F-Droid listing (the same texts and pictures, in the layout F-Droid reads), see [docs/F-DROID.md](../docs/F-DROID.md).
- `-Pamazon`: the Amazon Appstore edition for Fire tablets (no Google Play links), see [docs/AMAZON.md](../docs/AMAZON.md).

How to build it: [docs/ANDROID.md](../docs/ANDROID.md) (also https://multiply.by/android/).
