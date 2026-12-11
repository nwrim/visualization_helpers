"""
Check the palette and render its preview figures.

Prints, for COLORS (which are also the TONES line colors):
    per color : CIELAB L*, chroma, hue, WCAG contrast against white
    per pair  : CIEDE2000 distance under normal vision and simulated
                deuteranopia / protanopia / tritanopia, weakest pair first
    subsets   : for 2, 3 and 4 colors, the subsets whose weakest pair is largest

Saves to figures/:
    colors_views.png                COLOR_LIST under each view
    tones.png                       TONES swatches, line + CI + raw points,
                                    raincloud (half violin + box + raw points)
    tones_views.png                 the same three panels under every view

Views: normal vision, deuteranopia, protanopia, tritanopia, grayscale.
CVD simulation (coloraide, full severity, linear sRGB): Vienot, Brettel &
Mollon (1999) for protan/deutan; Brettel, Vienot & Mollon (1997) for tritan.
Grayscale keeps CIELAB L* and removes chroma.

Requirements: pip install coloraide matplotlib numpy
"""

import itertools
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from coloraide import Color

from palette import COLORS, COLOR_LIST, TONES, BAND_ALPHA
from generate_tones import alpha_match

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'raincloud'))
from raincloud import raincloud

OUT_DIR = Path(__file__).parent / 'figures'
CVD_TYPES = ('deutan', 'protan', 'tritan')
VIEWS = [('normal', 'Normal vision'), ('deutan', 'Deuteranopia'), ('protan', 'Protanopia'),
         ('tritan', 'Tritanopia'), ('grayscale', 'Grayscale')]


# ---------------------------------------------------------------- color math

def simulate(hex_color, kind, severity=1.0):
    """Simulate CVD. kind: 'protan', 'deutan', or 'tritan'.
    severity=1 is full dichromacy (worst case); e.g. 0.6 approximates
    a moderate anomalous trichromacy."""
    return Color(hex_color).filter(kind, severity).convert('srgb').fit().to_string(hex=True)


def lightness(hex_color):
    """CIELAB L* (0 = black, 100 = white)."""
    return Color(hex_color).convert('lab-d65')['l']


def grayscale(hex_color):
    """Grayscale by keeping CIELAB L* and removing chroma."""
    return Color('lab-d65', [lightness(hex_color), 0, 0]).convert('srgb').fit().to_string(hex=True)


def delta_e(a, b):
    """CIEDE2000 color difference."""
    return Color(a).delta_e(b, method='2000')


def make_view(mode):
    """Return a hex -> hex function for 'normal', 'grayscale', or a CVD type."""
    if mode == 'normal':
        return lambda h: h
    if mode == 'grayscale':
        return grayscale
    return lambda h: simulate(h, mode)


# ------------------------------------------------------------------- report

def report(colors, title):
    """colors: {name: hex}."""
    width = max(map(len, colors))
    print(f'===== {title}\nPer color')
    for name, h in colors.items():
        lch = Color(h).convert('lch-d65')
        print(f"  {name:{width}}  {h}  L*={lch['l']:5.1f}  C*={lch['c']:5.1f}  h={lch['h']:5.0f}"
              f"  contrast vs white={Color(h).contrast('white'):.2f}")

    print('\nPairs (CIEDE2000; weakest first)')
    rows = []
    for (na, a), (nb, b) in itertools.combinations(colors.items(), 2):
        normal = delta_e(a, b)
        cvd = {k: delta_e(simulate(a, k), simulate(b, k)) for k in CVD_TYPES}
        rows.append((min(normal, *cvd.values()), na, nb, normal, cvd, abs(lightness(a) - lightness(b))))
    for worst, a, b, normal, cvd, dl in sorted(rows):
        pair = f'{a} vs {b}'
        print(f"  {pair:{2 * width + 4}}  worst={worst:5.1f}  normal={normal:5.1f}  "
              + '  '.join(f"{k}={v:5.1f}" for k, v in cvd.items())
              + f"  dL*={dl:5.1f}")
    print()


def worst_pair(a, b):
    """Smallest CIEDE2000 distance between a and b across normal vision and every CVD type."""
    return min(delta_e(a, b), *(delta_e(simulate(a, k), simulate(b, k)) for k in CVD_TYPES))


def report_subsets(colors, top=3):
    """For each subset size, list the subsets whose weakest pair is largest."""
    names = list(colors)
    worst = {frozenset(p): worst_pair(colors[p[0]], colors[p[1]])
             for p in itertools.combinations(names, 2)}
    print('Best subsets (weakest pair across normal + CVD; larger is better)')
    for k in range(2, len(names)):
        scored = sorted(((min(worst[frozenset(p)] for p in itertools.combinations(sub, 2)), sub)
                         for sub in itertools.combinations(names, k)), reverse=True)
        print(f'  {k} colors:')
        for score, sub in scored[:top]:
            print(f"    {score:5.1f}  {', '.join(sub)}")
    print()


# ------------------------------------------------------------------ figures

def view_tones(tones, view):
    """Apply a view to every tone. The alpha band is re-derived from the simulated
    band_fill appearance, so the blended band shows what the reader actually sees."""
    out = []
    for t in tones:
        v = dict(t, line=view(t['line']), points=view(t['points']), band_fill=view(t['band_fill']))
        v['band'] = t['band'] if v['band_fill'] == t['band_fill'] else alpha_match(v['band_fill'])
        out.append(v)
    return out


def plot_swatches(ax, tones, labels=True):
    rows = ['line', 'points', 'band_fill']
    for i, t in enumerate(tones):
        for r, key in enumerate(rows):
            ax.add_patch(Rectangle((i, r), 0.92, 0.7, color=t[key]))
            if not labels:
                continue
            label = t[key] if key != 'band_fill' else f"{t['band_fill']}\nband {t['band']} @ {BAND_ALPHA}"
            ax.text(i + 0.46, r + 0.78, label, ha='center', va='top', fontsize=6.5, color='#333',
                    linespacing=1.1)
        ax.text(i + 0.46, -0.15, t['name'], ha='center', va='bottom', fontsize=8)
    for r, label in enumerate(rows):
        ax.text(-0.08, r + 0.35, label, ha='right', va='center', fontsize=8)
    ax.set_xlim(-0.6, len(tones))
    ax.set_ylim(3.05, -0.35)
    ax.axis('off')


def plot_line_ci_scatter(ax, x, mean, lo, hi, y_points, tone, lw=1.6, s=10, label=None):
    """Draw one category. Call it for all categories, then the z-order keeps
    bands at the back, points in the middle and lines on top."""
    ax.fill_between(x, lo, hi, color=tone['band'], alpha=BAND_ALPHA, lw=0, zorder=1)
    ax.scatter(x, y_points, s=s, color=tone['points'], lw=0, zorder=2)
    ax.plot(x, mean, color=tone['line'], lw=lw, zorder=3, label=label)


def plot_line_ci(ax, tones, rng):
    x = np.linspace(0, 10, 40)
    for i, t in enumerate(tones):
        mean = 1.2 * np.sin(x * 0.45 + i * 1.1) + i * 0.9
        sd = 0.25 + 0.05 * i
        y = mean + rng.normal(0, 0.45, x.size)
        plot_line_ci_scatter(ax, x, mean, mean - 2 * sd, mean + 2 * sd, y, t, label=t['name'])
    ax.legend(frameon=False, fontsize=7, ncol=5, loc='upper center', bbox_to_anchor=(0.5, -0.1))


def plot_raincloud(ax, tones, rng):
    params = [(3, 0.8), (4, 1.0), (3.5, 0.6), (5, 1.1), (4.2, 0.7)]
    data = [rng.normal(m, s, 60) for m, s in params[:len(tones)]]
    pos = np.arange(1, len(tones) + 1)
    for i, (p, d, t) in enumerate(zip(pos, data, tones)):
        raincloud(ax, d, p, color=t['line'], orient='v', violin_color=t['band_fill'],
                  point_color=t['points'], box_edgecolor=t['line'], median_color='white',
                  alpha_violin=1, alpha_points=1, point_size=8, random_state=i)
    ax.set_xticks(pos)
    ax.set_xticklabels([t['name'] for t in tones], fontsize=7)


def style(ax):
    ax.tick_params(labelsize=7)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)


def colors_figure(palette, path):
    """The categorical colors under each view."""
    n = len(palette)
    fig, ax = plt.subplots(figsize=(2.2 * len(VIEWS), 2.2), dpi=150)
    ax.set_xlim(0, (n + 0.5) * len(VIEWS))
    ax.set_ylim(1.1, -0.4)
    ax.axis('off')
    for j, (mode, title) in enumerate(VIEWS):
        view = make_view(mode)
        x0 = j * (n + 0.5)
        ax.text(x0 + n / 2, -0.15, title.lower(), ha='center', fontsize=9)
        for i, h in enumerate(palette):
            ax.add_patch(Rectangle((x0 + i, 0), 0.95, 1, color=view(h)))
    fig.savefig(OUT_DIR / f'{path}.png', bbox_inches='tight', facecolor='white')


def summary_figure(tones, path):
    rng = np.random.default_rng(3)
    fig = plt.figure(figsize=(11, 7.5), dpi=150)
    gs = fig.add_gridspec(2, 2, height_ratios=[0.8, 1], hspace=0.35, wspace=0.2)
    plot_swatches(fig.add_subplot(gs[0, :]), tones)
    ax_line, ax_rain = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
    plot_line_ci(ax_line, tones, rng)
    plot_raincloud(ax_rain, tones, rng)
    style(ax_line); style(ax_rain)
    fig.savefig(OUT_DIR / f'{path}.png', facecolor='white', bbox_inches='tight')


def views_figure(tones, path):
    fig, axs = plt.subplots(len(VIEWS), 3, figsize=(15, 3.4 * len(VIEWS)), dpi=150,
                            gridspec_kw=dict(width_ratios=[0.9, 1, 1], hspace=0.45, wspace=0.18))
    for row, (mode, title) in zip(axs, VIEWS):
        viewed = view_tones(tones, make_view(mode))
        rng = np.random.default_rng(3)          # same data in every row
        plot_swatches(row[0], viewed, labels=False)
        plot_line_ci(row[1], viewed, rng)
        plot_raincloud(row[2], viewed, rng)
        style(row[1]); style(row[2])
        row[0].set_title(title, fontsize=12, loc='left', fontweight='bold')
        if mode != 'normal':
            row[1].get_legend().remove()
    fig.savefig(OUT_DIR / f'{path}.png', facecolor='white', bbox_inches='tight')


if __name__ == '__main__':
    report(COLORS, 'COLORS (= TONES line colors)')
    report_subsets(COLORS)
    OUT_DIR.mkdir(exist_ok=True)
    tones = [dict(name=name, **t) for name, t in TONES.items()]
    colors_figure(COLOR_LIST, 'colors_views')
    summary_figure(tones, 'tones')
    views_figure(tones, 'tones_views')
    print(f'Saved figures to {OUT_DIR.name}/')
