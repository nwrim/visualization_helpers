"""Draw a single raincloud (half-violin + box + jittered strip) on an Axes."""
import numpy as np


def raincloud(
    ax,
    values,
    position,
    color='#5179aa',
    orient='h',
    side=1,
    width=0.4,
    box_width=0.1,
    strip_offset=0.15,
    jitter=0.05,
    point_size=12,
    alpha_violin=0.6,
    alpha_points=0.7,
    random_state=0,
    violin_color=None,
    point_color=None,
    box_edgecolor='black',
    median_color='black',
):
    """Draw one raincloud at ``position`` along the category axis.

    ``orient='h'`` puts values on x; ``'v'`` puts values on y. ``side``
    is +1 (violin on the positive side of the category axis, strip on the
    negative) or -1 (flipped).

    ``color`` fills the box and, unless overridden by ``violin_color`` /
    ``point_color``, the violin and points too. ``box_edgecolor`` is used
    for the box outline, whiskers and caps.
    """
    if orient not in ('h', 'v'):
        raise ValueError("orient must be 'h' or 'v'")
    if side not in (1, -1):
        raise ValueError("side must be +1 or -1")
    values = np.asarray(values, dtype=float)
    vert = (orient == 'v')
    orientation = 'vertical' if vert else 'horizontal'
    axis = 0 if vert else 1  # index of the category axis in vertex coords

    # Half-violin: let matplotlib do the KDE, then clip to one side of `position`.
    vp = ax.violinplot([values], positions=[position], orientation=orientation,
                       widths=width * 2, showextrema=False, showmedians=False)
    body = vp['bodies'][0]
    verts = body.get_paths()[0].vertices
    if side == 1:
        verts[:, axis] = np.clip(verts[:, axis], position, np.inf)
    else:
        verts[:, axis] = np.clip(verts[:, axis], -np.inf, position)
    violin_color = color if violin_color is None else violin_color
    point_color = color if point_color is None else point_color
    body.set_facecolor(violin_color)
    body.set_edgecolor(violin_color)
    body.set_alpha(alpha_violin)

    # Box centered on `position`.
    ax.boxplot([values], positions=[position], widths=box_width, orientation=orientation,
               showfliers=False, patch_artist=True,
               boxprops=dict(facecolor=color, edgecolor=box_edgecolor),
               medianprops=dict(color=median_color),
               whiskerprops=dict(color=box_edgecolor),
               capprops=dict(color=box_edgecolor))

    # Jittered strip on the opposite side of the violin.
    rng = np.random.default_rng(random_state)
    noise = rng.uniform(-jitter, jitter, size=values.shape)
    strip_pos = position - side * strip_offset + noise
    if vert:
        ax.scatter(strip_pos, values, s=point_size, color=point_color,
                   alpha=alpha_points, edgecolor='none', zorder=3)
    else:
        ax.scatter(values, strip_pos, s=point_size, color=point_color,
                   alpha=alpha_points, edgecolor='none', zorder=3)

    return ax
