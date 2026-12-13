# Kompakt Maps

**Offline maps made for e-ink.** Kompakt Maps is an unofficial e-ink build of
[Organic Maps](https://organicmaps.app), tuned for the **Mudita Kompakt** (4.3" 480×800 grayscale
E Ink). It also works on other e-ink Android phones and readers.

It has all the Organic Maps features: offline maps, search, turn-by-turn navigation for car, walking,
cycling and public transport, bookmarks, tracks and hiking maps. The look and feel are redesigned for
an e-ink screen.

> Kompakt Maps is **not affiliated with or endorsed by the Organic Maps project**. It is based on
> Organic Maps, and all credit for the app goes to the [Organic Maps Project](https://organicmaps.app)
> and its contributors. Please don't report Kompakt Maps problems to Organic Maps; use this
> repository's [issues](https://github.com/TECH4NEWBS-STORE/kompakt-maps/issues) instead.

![Street level](kompakt/screenshots/compare-z17.png)
![Neighbourhood](kompakt/screenshots/compare-z14.png)
![City overview](kompakt/screenshots/compare-z11.png)
![Map buttons, route planning and About screen](kompakt/screenshots/app.png)

*Top three: stock Organic Maps (left) and Kompakt Maps (right). Bottom: Kompakt Maps map
buttons, route planning and About screen. The screenshots come from an emulator at the
Kompakt's resolution, converted to 16 gray levels the way an e-ink screen shows them.*

## What's different from Organic Maps

**The map**
- Grayscale palette with clearly separate shades. In color maps, parks, roads and towns turn into
  similar grays on e-ink.
- Every road has a black outline. A darker road fill means a more important road.
- Labels are black, 15% larger and have solid white outlines.
- Map icons are dark circles with white symbols, where Organic Maps has pale color circles.
- The route line and the position arrow are black.

**Less ghosting**
- No momentum scrolling. The map stops where you lift your finger.
- Zoom, move and rotate animations are about 3× shorter, so there are fewer in-between frames to
  leave ghosts behind.

**The app**
- High-contrast light theme. Buttons and highlights are black where Organic Maps uses blue and
  green, text is darker, and menus are solid instead of see-through.
- The route-type selector (car, walking, public transport, bike, ruler) shows the chosen mode as
  a white icon on black.
- Search, bookmarks, zoom and the other on-map buttons are solid light gray with black icons.
- The Start and Download buttons are black with white text.
- Own name, map-pin icon and app id. Kompakt Maps installs **next to** Organic Maps and never
  replaces it.

The night (dark) theme and the dark map style are unchanged from Organic Maps. Use the light
theme on e-ink.

## Install

Download the latest `KompaktMaps-*.apk` from
[Releases](https://github.com/TECH4NEWBS-STORE/kompakt-maps/releases) and install it the way you
sideload apps on your device:
- **Mudita Kompakt:** with Mudita Center on your computer, or with `adb install KompaktMaps-*.apk`
  when USB debugging is on.
- **Other Android devices:** open the APK on the device and allow installing from that source.

Then open the app, download the world map and your region, and in **Menu → Settings**:
- **Appearance: Light**. The default, "Follow the system", can switch to the dark style, which
  isn't tuned for e-ink.
- **3D buildings: off**, and in navigation settings **Perspective view: off**.
- Optional: **Increase size for map labels** for even bigger text.

Already using Organic Maps? Export your bookmarks there (Bookmarks and Tracks → ⋮ → Export) and
import the file into Kompakt Maps. Both apps can stay installed.

## Building

Kompakt Maps builds exactly like Organic Maps; see [docs/INSTALL.md](docs/INSTALL.md). In short,
with the Android SDK, NDK and a JDK 17+ installed:

```sh
git clone --recurse-submodules --shallow-submodules -b kompakt https://github.com/TECH4NEWBS-STORE/kompakt-maps.git
cd kompakt-maps
./tools/android/set_up_android.py --sdk "$HOME/Android/Sdk"
cd android && ./gradlew :app:assembleFdroidRelease -Parm64   # needs your own signing key, see docs/INSTALL.md
```

### Changing the e-ink style
- Colors: `data/styles/*/light/colors.mapcss`. These were generated from `kompakt/palette.py`.
- Road outlines: the top and bottom of `data/styles/default/include/Roads.mapcss`
- After editing styles, run `tools/unix/generate_drules.sh` and commit the regenerated `data/drules_*`.
- `kompakt/` holds the scripts that made the e-ink changes, so they can be re-applied to a fresh
  Organic Maps tree. See `kompakt/CHANGES.md` for every changed file.

### Updating to a new Organic Maps release
```sh
git fetch upstream --tags
git merge <new-organicmaps-android-tag>   # resolve any conflicts, mostly in data/styles and colors.xml
tools/unix/generate_drules.sh             # recompile the styles
```
If upstream regenerated the icon sprites (`data/symbols/*/light/symbols.png`), take theirs and
run `python3 kompakt/process_symbols.py data/symbols data/symbols` once.

## License and credits

- Organic Maps: Copyright © 2020 My.com B.V. (Mail.Ru Group) and © 2020–2026 Organic Maps
  Contributors. Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE).
- Kompakt Maps changes: Copyright © 2026 TECH4NEWBS, Apache License 2.0. Every changed file is
  listed in [kompakt/CHANGES.md](kompakt/CHANGES.md).
- Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL.
- Third-party libraries keep their own licenses; see `LICENSES/`, `3party/` and the NOTICE.
- "Organic Maps" and its logo belong to the Organic Maps project. Kompakt Maps uses its own name
  and logo and mentions Organic Maps only to give credit.

The original Organic Maps readme is in [docs/README-OrganicMaps.md](docs/README-OrganicMaps.md).
