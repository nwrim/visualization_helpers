# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

Personal, loosely-maintained collection of visualization helpers — mostly for self-reference across the owner's projects. Per the README: "very non-well maintained."

## Structure

- `palette/palette.py` — the only Python module. Defines three palettes as plain module-level constants (hex, RGB, and CIELAB tuples for each): `MAIN_COLORS`, `PURPLES`, `BLUES`. There is no package (`__init__.py`), no installer, and no tests. Consumers `import` it directly by path.
- `palette/palplots/` — PNG previews referenced by `palette/README.md`.
- `local/colors/<character>/` — per-character color-extraction workspaces. Each contains source artwork (`.webp`), cropped feature swatches (`hair.png`, `eye.png`, etc.), and an `extract.ipynb` notebook that samples colors from those images. `local/colors/lab_conversions.ipynb` and `pallete_visualization.ipynb` are the top-level notebooks that consolidate sampled colors into LAB space and render the palette plots. `local/` is gitignored — treat it as scratch / not part of the published surface.

## Design constraint behind the palette

The palettes in `palette/palette.py` are sampled in CIELAB with deliberately spaced L (lightness) values so they remain distinguishable in grayscale and for color-vision deficiencies:

- `MAIN_COLORS`: L = 55, 50, 45, 40 (Purple, Blue, Red, Green)
- `PURPLES`: L = 85, 55, 35
- `BLUES`: L = 85, 75, 50

When adding or modifying colors, preserve the L-value spacing — the three parallel lists (`*`, `*_RGB`, `*_LAB`) must stay index-aligned and consistent.
