# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

Personal, loosely-maintained collection of visualization helpers — mostly for self-reference across the owner's projects. Per the README: "very non-well maintained."

## Structure

- `palette/palette.py` — plain module-level constants, no dependencies: `COLORS` (name → hex for the 5 colors: lavender, forest, marigold, raspberry, midnight; the single source of truth), `COLOR_LIST` (ordered hex list computed from `COLORS`), `BAND_ALPHA`, and `TONES` (dict keyed by the `COLORS` names; each value has `line` (= the `COLORS` entry), `points`, `band` (drawn at `BAND_ALPHA`), `band_fill` (the same tone, opaque) for line + CI + raw-point plots). There is no package (`__init__.py`), no installer, and no tests. Consumers `import` it directly by path.
- `palette/palette_check.py`, `palette/generate_tones.py` — scripts (need `coloraide`, `matplotlib`, `numpy`; the `visualization_helpers` conda env has them). They import from `palette.py`, so run them from `palette/`. `generate_tones.py` generates `TONES` (paste its output into `palette.py`); `palette_check.py` reports CVD/grayscale distances and the best 2–4-color subsets for `COLORS`, and writes all figures (PNG only) to `palette/figures/`. Its report is saved in `palette/palette_check.out`.
- `palette/figures/` — generated figures referenced by `palette/README.md`.
- `local/colors/<character>/` — per-character color-extraction workspaces. Each contains source artwork (`.webp`), cropped feature swatches (`hair.png`, `eye.png`, etc.), and an `extract.ipynb` notebook that samples colors from those images. `local/colors/lab_conversions.ipynb` and `pallete_visualization.ipynb` are the top-level notebooks that consolidate sampled colors into LAB space and render the palette plots. `local/` is gitignored — treat it as scratch / not part of the published surface.

## Design constraint behind the palette

Each color in `COLORS` has a distinct CIELAB L* (about 57.5, 33, 71, 46, 14) so the colors stay distinguishable in grayscale and for color-vision deficiencies. Values are not rounded to a grid; instead the palette is validated with `palette_check.py`, which reports pairwise CIEDE2000 distances under normal vision and simulated deutan/protan/tritan vision.

When changing colors: edit `COLORS` only, rerun `palette_check.py` to confirm the weakest pair hasn't dropped, regenerate `TONES` with `generate_tones.py`, then rerun `palette_check.py` to refresh the previews.
