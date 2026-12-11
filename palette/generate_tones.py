"""
Derive TONES (in palette.py) from COLORS: tones for
line + confidence band + scatter plots.

Each category gets three tones of the same hue (computed in CIELAB LCh):
    line      : the palette color itself
    points    : 25% of the way from the line's L* toward white, 90% of its chroma
    band_fill : 85% of the way toward white, 45% of its chroma (drawn opaque)

Points and bands keep each category's relative lightness, so the categories
stay apart in grayscale and under color vision deficiency.

band is the "alpha-matched" version of band_fill: a color that, drawn at
BAND_ALPHA, renders exactly as band_fill over a white background, while
overlapping bands still blend instead of hiding each other.

Run this after changing COLORS and paste the printed TONES into palette.py.

Requirements: pip install coloraide
"""

from coloraide import Color

from palette import COLORS, BAND_ALPHA


def _lch(L, C, h):
    return Color('lch-d65', [L, C, h]).fit('srgb', method='lch-chroma').convert('srgb').to_string(hex=True)


def derive(base, t_points=0.25, c_points=0.9, t_band=0.85, c_band=0.45, white_L=97):
    """Return dict of line / points / band_fill hex colors for one palette color."""
    lch = Color(base).convert('lch-d65')
    L, C, h = lch['l'], lch['c'], lch['h']
    return {
        'line': base,
        'points': _lch(L + t_points * (white_L - L), C * c_points, h),
        'band_fill': _lch(L + t_band * (white_L - L), C * c_band, h),
    }


def alpha_match(target, alpha=BAND_ALPHA):
    """Fill color that, drawn at `alpha` over white, looks exactly like `target`."""
    t = Color(target).convert('srgb').coords()
    f = [1 - (1 - v) / alpha for v in t]
    if not all(-1e-9 <= v <= 1 + 1e-9 for v in f):
        raise ValueError(f'alpha {alpha} is too low to reproduce {target}; increase it')
    return Color('srgb', [min(1, max(0, v)) for v in f]).to_string(hex=True)


def tone_table():
    """Return {name: {line, points, band, band_fill}} for every color in COLORS."""
    tones = {}
    for name, base in COLORS.items():
        t = derive(base)
        t['band'] = alpha_match(t['band_fill'])
        tones[name] = t
    return tones


def print_tones(tones, band_alpha=BAND_ALPHA):
    """Print the derived colors: a readable table and a copy-pasteable TONES."""
    print(f"{'category':10}  {'line':8}  {'points':8}  {'band_fill':9}  band (alpha {band_alpha})")
    for name, t in tones.items():
        print(f"{name:10}  {t['line']}   {t['points']}   {t['band_fill']}    {t['band']}")
    print('\nTONES = {')
    for name, t in tones.items():
        print(f"    {name!r}: dict(line={t['line']!r}, points={t['points']!r}, "
              f"band={t['band']!r}, band_fill={t['band_fill']!r}),")
    print('}')


if __name__ == '__main__':
    print_tones(tone_table())
