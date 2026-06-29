# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

Personal, loosely-maintained collection of visualization helpers — mostly for self-reference across the owner's projects. Per the README: "very non-well maintained."

## Structure

- `palette/palette.py` — the only Python module. Defines color sets as plain module-level constants. Most are palettes given as three parallel lists (hex, RGB, and CIELAB tuples for each): `MAIN_COLORS`, `PURPLE_PINKS`, `ORANGE_YELLOWS`, `RED_BROWNS`, `GRAYS`. `ONE_COLOR` is a single color given as scalars (`ONE_COLOR`, `ONE_COLOR_RGB`, `ONE_COLOR_LAB`) rather than lists. There is no package (`__init__.py`), no installer, and no tests. Consumers `import` it directly by path.
- `palette/palplots/` — PNG previews referenced by `palette/README.md`.
- `local/colors/<character>/` — per-character color-extraction workspaces. Each contains source artwork (`.webp`), cropped feature swatches (`hair.png`, `eye.png`, etc.), and an `extract.ipynb` notebook that samples colors from those images. `local/colors/lab_conversions.ipynb` and `pallete_visualization.ipynb` are the top-level notebooks that consolidate sampled colors into LAB space and render the palette plots. `local/` is gitignored — treat it as scratch / not part of the published surface.

## Design constraint behind the palette

The colors in `palette/palette.py` are sampled in CIELAB with values rounded to the nearest 5, and each color within a set is given a distinct L (lightness) value so they remain distinguishable in grayscale and for color-vision deficiencies:

- `ONE_COLOR`: L = 50
- `MAIN_COLORS`: L = 60, 50, 40, 75, 35, 85 (Purple, Red, Blue, Orange, Green, Light blue)
- `PURPLE_PINKS`: L = 50, 60, 75, 80
- `ORANGE_YELLOWS`: L = 65, 75, 85, 90, 95
- `RED_BROWNS`: L = 20, 50
- `GRAYS`: L = 45, 70

When adding or modifying colors, keep L values distinct within a set and round to the nearest 5 — the three parallel lists (`*`, `*_RGB`, `*_LAB`) must stay index-aligned and consistent.
