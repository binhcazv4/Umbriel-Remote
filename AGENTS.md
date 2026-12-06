# Project decisions

- The Android application is based on TrueZhuangJia/moonlight-android-Enhanced-MultiTouch at 46ee16b5b9a63b2a20f7b7671338ebad3808005a; preserve upstream attribution and GPL-3.0 notices. The checked-out moonlight-common-c commit is 8af4562af672dd6b9ed28553ead172984fd9a683 and its enet commit is d3a323fc8b9559786ee059205db74e8027c756f7.
- The source includes local Umbriel patches. Preserve these when preparing a public repository. Check all history and files for credentials before publishing; a working-tree-only scan is insufficient.
- Cloud builds use Ubuntu x86_64, Java 17, Android SDK/NDK on the runner, Gradle build caching, and only arm64-v8a. The workflow requires a persistent signing key stored in GitHub Secrets. Never regenerate it for an existing installation; changing keys prevents updates.
- The GitHub workflow is prepared but has not been run or verified. Release version codes use 1000 plus the GitHub run number. Verify monotonicity if migrating repositories.
