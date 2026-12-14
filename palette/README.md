This folder holds the color palette I use across my projects. It has five categorical colors (lavender, forest, marigold, raspberry, midnight), each checked for distinguishability in grayscale and for people with color-vision deficiencies. The palette was checked with simulated deuteranopia, protanopia and tritanopia using the [`coloraide`](https://facelessuser.github.io/coloraide/) package, with help from Claude Opus 5.5.

# Colors

In `palette.py`, look colors up by name with `COLORS['forest']`, or use the ordered list `COLOR_LIST` (hex strings). Use these for bars and other categorical marks.

| name | hex | L* | contrast vs white |
|---|---|---|---|
| lavender | `#a27bbb` | 57.5 | 3.45 |
| forest | `#33562a` | 33.0 | 8.38 |
| marigold | `#f79747` | 71.1 | 2.22 |
| raspberry | `#b74275` | 46.0 | 5.19 |
| midnight | `#052349` | 13.9 | 15.64 |

![colors views](figures/colors_views.png)

## Notes

- **The palette is designed for white backgrounds.** All the contrast values above are against white, and the dark colors (midnight, forest) would nearly disappear on a dark background.
- **Marigold has low contrast against white (2.22:1).** That is below the 3:1 commonly recommended for graphical marks (WCAG 1.4.11). Filled areas such as bars are still easy to see, but thin lines, small markers and bar edges are faint. Use thicker lines, or a darker outline on bars. Lavender (3.45:1) is just above the threshold.
- **Forest and midnight are the closest pair under tritanopia** (CIEDE2000 14.0; every other pair is at least 17.9). They become two dark teals that differ mainly in lightness. If you need both in the same plot, add direct labels or different markers / line styles.

# Tones for layered plots

`TONES` in `palette.py` gives each category, looked up by name (`TONES['forest']['line']`), four colors:

- `line`: lines, boxes, whiskers. The same as the `COLORS` entry.
- `points`: a lighter tone for raw data points.
- `band`: for CI bands, meant to be **drawn at `alpha=BAND_ALPHA` (0.4)**. Over a white background it looks exactly like `band_fill`, but where two bands overlap they blend instead of one hiding the other.
- `band_fill`: the same pale tone as an opaque color (`alpha=1`). Use it when nothing overlaps or when you don't want transparency (e.g. raincloud/violin bodies, vector exports).

```python
ax.fill_between(x, lo, hi, color=TONES['forest']['band'], alpha=BAND_ALPHA)  # transparent
ax.fill_between(x, lo, hi, color=TONES['forest']['band_fill'])                # opaque
```

The bands are all very pale, so they are not meant to be told apart on their own; read each band by the line drawn on top of it.

![tones](figures/tones.png)

The same plots under color-vision-deficiency simulations and in grayscale:

![tones views](figures/tones_views.png)

# Scripts

Requirements: `pip install coloraide matplotlib numpy`. Run them from this folder. `palette_check.py` also imports `raincloud.py` from the sibling `raincloud/` folder.

- `palette_check.py` prints lightness, contrast against white, pairwise CIEDE2000 distances under normal vision and each CVD simulation (weakest pair first), and the most distinguishable subsets of 2–4 colors. It also renders all three figures above into `figures/`. The current report is saved in `palette_check.out` (`python palette_check.py > palette_check.out`).
- `generate_tones.py` derives `TONES` from `COLORS` and prints it so it can be pasted into `palette.py`. Run it only when a color changes.
