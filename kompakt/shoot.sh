#!/bin/bash
# Screenshot the app at fixed map spots (dev helper for comparing styles in the emulator).
# Usage: shoot.sh <package> <out_prefix>
# Writes <out_prefix>-<name>.png (colour as rendered) and <out_prefix>-<name>-grey.png
# (16-level greyscale, roughly what an e-ink panel can show).
set -euo pipefail
PKG=$1
OUT=$2
mkdir -p "$(dirname "$OUT")"

# name  lat  lon  zoom
SPOTS=(
  "city-z17 52.2297 21.0122 17"
  "city-z15 52.2318 21.0060 15"
  "park-river-z14 52.2150 21.0350 14"
  "region-z11 52.2300 21.0100 11"
)

for s in "${SPOTS[@]}"; do
  read -r name lat lon z <<<"$s"
  adb shell am start -a android.intent.action.VIEW -d "geo:$lat,$lon?z=$z" "$PKG" >/dev/null
  sleep 7
  # close the place panel the geo link opens (only if it is open: Back would otherwise exit the app)
  adb shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1
  if adb shell cat /sdcard/ui.xml | grep -q "id/placepage\""; then
    adb shell input keyevent KEYCODE_BACK
  fi
  sleep 4
  adb exec-out screencap -p > "$OUT-$name.png"
  magick "$OUT-$name.png" -colorspace Gray -posterize 16 "$OUT-$name-grey.png"
  echo "shot $name"
done
