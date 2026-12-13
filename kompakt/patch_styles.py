#!/usr/bin/env python3
"""Apply the Kompakt Maps e-ink changes to Organic Maps' map styles.

Usage: kompakt/patch_styles.py data/styles
Edits the light variants of the default, outdoors and vehicle styles in place. In this fork the
changes are already applied and committed; this script documents them and lets them be re-applied
to a fresh upstream tree. It refuses to run twice on the same tree. After running it, rebuild the
compiled styles with tools/unix/generate_drules.sh.

What it changes:
  1. Map palette -> greyscale steps that stay distinct on a 16-grey e-ink panel (palette.py).
  2. Engine colours (route, position arrow, selection, scale text) -> black/white.
  3. Black outlines around roads (road_casings.mapcss, prepended), so roads don't rely on colour;
     plus road_overrides.mapcss (appended) for rules that must win over the stock ones.
  4. Labels: font size x FONT_SCALE, halos fully opaque.
  5. Road lines: semi-transparent lines made opaque (transparency washes out on e-ink).
The dark variants are left alone.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import palette  # noqa: E402

FONT_SCALE = 1.15          # label size multiplier
OPACITY_FLOOR = 0.5        # road line opacities at/above this become 1 (below: intentional, kept)

STYLES = ("default", "outdoors", "vehicle")


def die(msg):
    sys.exit(f"patch_styles: {msg}")


def set_vars(path, overrides):
    """Replace `@name: value;` definitions. Fails if a listed variable no longer exists upstream."""
    text = path.read_text()
    for name, value in overrides.items():
        pat = re.compile(rf"^(@{re.escape(name)}\s*:\s*)[^;]+;", re.M)
        text, n = pat.subn(rf"\g<1>{value};", text)
        if n == 0:
            die(f"{path}: variable @{name} not found (upstream palette changed?)")
    path.write_text(text)


def set_dynamic(path, overrides):
    """Replace `Key: value;` lines inside the `colors { }` block of a style.mapcss."""
    text = path.read_text()
    m = re.search(r"^colors\s*\{(.*?)^\}", text, re.M | re.S)
    if not m:
        die(f"{path}: no colors block")
    block = m.group(1)
    for key, value in overrides.items():
        pat = re.compile(rf"^(\s*{re.escape(key)}\s*:\s*)[^;]+;", re.M)
        block, n = pat.subn(rf"\g<1>{value};", block)
        if n == 0:  # not set in this style: add it
            block += f"  {key}: {value};\n"
    path.write_text(text[: m.start(1)] + block + text[m.end(1):])


def scale_fonts(text):
    def repl(m):
        size = float(m.group(2))
        return f"{m.group(1)}{max(round(size * FONT_SCALE), 1)}"
    # matches font-size but not shield-font-size (shield sizes are encoded differently)
    return re.sub(r"((?<![\w-])font-size:\s*)(\d+(?:\.\d+)?)", repl, text)


def solid_halos(text):
    text = re.sub(r"(text-halo-opacity:\s*)[0-9.]+", r"\g<1>1", text)
    # a radius of 0 means "no halo"; give every label a halo, as e-ink has no colour contrast to lean on
    text = re.sub(r"(text-halo-radius:\s*)0(?:\.0+)?(?=\s*[;}])", r"\g<1>1", text)
    return text


def opaque_lines(text):
    def repl(m):
        v = float(m.group(2))
        return f"{m.group(1)}1" if OPACITY_FLOOR <= v < 1 else m.group(0)
    return re.sub(r"((?<![\w-])(?:casing-)?opacity:\s*)([0-9.]+)", repl, text)


def main():
    if len(sys.argv) != 2:
        die(__doc__)
    styles = Path(sys.argv[1])
    if "E-INK: ROAD OUTLINES" in (styles / "default/include/Roads.mapcss").read_text():
        die("the e-ink changes are already applied to this tree")

    set_vars(styles / "default/light/colors.mapcss", palette.DEFAULT_LIGHT)
    set_vars(styles / "outdoors/light/colors.mapcss", palette.OUTDOORS_LIGHT)
    set_vars(styles / "vehicle/light/colors.mapcss", palette.VEHICLE_LIGHT)

    for s in STYLES:
        set_dynamic(styles / s / "light/style.mapcss", palette.DYNAMIC_LIGHT)

    roads = styles / "default/include/Roads.mapcss"
    roads.write_text((HERE / "road_casings.mapcss").read_text() + roads.read_text()
                     + "\n" + (HERE / "road_overrides.mapcss").read_text())

    # Shared include files: these are used by both light and dark variants. The dark variants
    # get the same bigger fonts / solid halos, which is harmless (they are not the target here).
    for s in STYLES:
        for f in sorted((styles / s / "include").glob("*.mapcss")):
            text = f.read_text()
            new = solid_halos(scale_fonts(text))
            if f.name == "Roads.mapcss":
                new = opaque_lines(new)
            if new != text:
                f.write_text(new)

    print("patch_styles: applied e-ink changes to", styles)


if __name__ == "__main__":
    main()
