# Android app

The multiply.by app on Google Play (`multiply.by.app`): a small Kotlin app that carries the site's games and plays them offline, with no ads.

- `app/`: the app (Gradle project).
- `gather-assets.py`: copies the site's pages into the app.
- `app-test.py`: plays every game in the app on an emulator (run by GitHub Actions).
- `store-assets.py`, `assets/`: the Play listing's pictures and texts.

How to build it: [docs/ANDROID.md](../docs/ANDROID.md) (also https://multiply.by/android/).
