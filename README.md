# Umbriel Remote v0.1 — unbuilt source patch

GPL-3.0 derivative patch for the Moonlight Enhanced MultiTouch fork. Upstream source and its license are retained by cloning. This bundle is not an APK and has not been compiled against Android SDK or tested on a phone. It uses the fork's native touch code and original Moonlight pairing/streaming. No extra Linux service. It does not remove the existing gaming code, and does not implement automatic native-to-mouse fallback or three/four-finger workspace gestures. The upstream settings allow switching trackpad versus direct touch; change before reconnecting. Actual touchscreen mapping on a multi-monitor Umbriel system needs testing.

## Build
Install Android Studio SDK platform 34, NDK 27.0.12077973 and JDK 17; configure ANDROID_HOME or local.properties. From this directory run `bash build.sh`. It clones the upstream branch (not pinned to a commit; the script prints the commit and stops on changed anchors), applies the patch, and builds the non-root debug APK. For a previously cloned matching source run `python3 patch.py /path/to/repo` and then `./gradlew assembleNonRootDebug` inside that repo. Inspect git diff first. The APK is under app/build/outputs/apk. The new application ID permits side-by-side install. Do not uninstall the original client.

## Configure
Sunshine config: `native_pen_touch = enabled`, then restart Sunshine from its host UI/service when disconnected. Pair the new client separately. Set 720p, 30 FPS, 6 Mbps, video codec Auto or HEVC, HDR off, on-screen gamepad off, trackpad off for direct native touch. Defaults are changed where possible; check actual values in Settings. If native touch does not work, turn trackpad on and reconnect. The fork may use native touch as a touchscreen, not as a physical multi-finger touchpad.

Merge the two lines from umbriel-keybinds.toml into the existing [keybinds] table only if the key chords are unused. Existing default Umbriel bindings used by the toolbar are Super+O, Super, Super+Q, Super+F. If customized, change the Java overlay key codes or the host bindings. The Keys button invokes the Android IME; the fork's multi-finger keyboard gesture remains as backup. No background processes added. No RAM/VRAM or APK size measurements yet.

## Smoke test
1. Pair and start Desktop, confirm 720p30 in stream stats.
2. Tap, drag and two-finger zoom in a touch-aware app, then test trackpad mode if necessary.
3. Check toolbar buttons, hide/show, keyboard, and verify modifier keys do not stay stuck.
4. Compare app PSS and host VRAM before/after connection. Check selected monitor and coordinate mapping.

Upstream: https://github.com/TrueZhuangJia/moonlight-android-Enhanced-MultiTouch
Umbriel: https://github.com/noctalia-dev/umbriel/blob/main/docs/user/keybinds.md

## Cloud build (configuration prepared; not yet verified)

The GitHub Actions workflow builds the `nonRootRelease` variant for ARM64 only on an Ubuntu x86_64 runner. It runs on pushes to `main` and via **Actions → Android ARM64 → Run workflow**, cancels older runs on the same ref, caches Gradle dependencies and build outputs, checks the APK signature and ABI, and publishes the APK as a release asset after successful verification. Android tooling is required only on the runner.

Before the workflow can run, configure repository Secrets `ANDROID_KEYSTORE_BASE64` (base64-encoded persistent keystore), `ANDROID_STORE_PASSWORD`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEY_PASSWORD`. Keep an offline backup of the keystore and passwords: future releases must use the same key and application ID to update an installation. A newly generated key cannot update an APK signed by a different key. The release application ID is `org.umbrielremote.client.unofficial`; it cannot update the debug variant or an upstream Moonlight installation.

After a successful run, download `Umbriel-Remote.apk` from the repository's Releases page, transfer it to an ARM64 Android device, allow installation from the selected source if prompted, and open it. Pair with the Sunshine host and configure touch as described above. To download on a machine with GitHub CLI, use `gh release download --repo OWNER/Umbriel-Remote --pattern Umbriel-Remote.apk --dir ~/Downloads --clobber`.

The Android source retains its [upstream GPL-3.0 license](umbriel-remote-android/LICENSE.txt) and credits [Moonlight Enhanced MultiTouch](https://github.com/TrueZhuangJia/moonlight-android-Enhanced-MultiTouch) and the original Moonlight contributors. See the upstream README and individual source notices for further attribution.
