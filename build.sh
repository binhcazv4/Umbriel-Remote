#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
repo=${1:-"$PWD/umbriel-remote-android"}
if [[ ! -d "$repo/.git" ]]; then
  git clone --branch Moonlight-TZJ-EnhancedTouch --recurse-submodules https://github.com/TrueZhuangJia/moonlight-android-Enhanced-MultiTouch.git "$repo"
fi
python3 "$here/patch.py" "$repo"
cd "$repo"
git submodule update --init --recursive
git rev-parse HEAD
if [[ ! -f local.properties && -z ${ANDROID_HOME:-} && -z ${ANDROID_SDK_ROOT:-} ]]; then
  echo 'Android SDK not configured; install via Android Studio and set ANDROID_HOME or local.properties.' >&2
  exit 2
fi
./gradlew assembleNonRootDebug
find app/build/outputs/apk -name '*.apk' -print
