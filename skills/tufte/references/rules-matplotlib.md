# matplotlib: Tufte Configuration

Library-specific matplotlib and seaborn adapter. Follow
[visual-rules.md](visual-rules.md) for shared principles and palette tokens,
and [typography-hierarchy.md](typography-hierarchy.md) for typography.

## Base `rcParams`

Apply `TUFTE_RC` once via `plt.rcParams.update(TUFTE_RC)`, then override
surface and ink keys with `plt.rc_context(...)` for dark surfaces (`#121212`
background, `#EDEDED` text, `#3A3D42` edgecolor, `#8A8A8A` ticks and labels) or
pure white surfaces (`#FFFFFF` background, `#1A1A1A` text, `#E6E4E1` edgecolor,
`#5E6268` ticks and labels):

```python
TUFTE_RC = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 12,
    "figure.facecolor": "#FFFFF8", "axes.facecolor": "#FFFFF8", "savefig.facecolor": "#FFFFF8",
    "figure.figsize": (9, 6), "figure.dpi": 150,
    "axes.edgecolor": "#CCCCCC", "axes.linewidth": 0.5,
    "axes.labelcolor": "#5E6268", "axes.labelsize": 12,
    "axes.titlesize": 18, "axes.titleweight": "normal", "axes.titlepad": 16,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.color": "#999999", "ytick.color": "#999999",
    "xtick.labelsize": 11, "ytick.labelsize": 11,
    "xtick.direction": "in", "ytick.direction": "in",
    "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "lines.linewidth": 1.5, "lines.markersize": 3,
    "legend.frameon": False, "legend.fontsize": 11,
    "grid.color": "#EEEEEE", "grid.linewidth": 0.5, "grid.alpha": 0.5,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.2,
}
```

## Core Helpers

```python
def tufte_axes(ax, x_data, y_data):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_bounds(min(x_data), max(x_data))
    ax.spines["left"].set_bounds(min(y_data), max(y_data))
    ax.tick_params(direction="in", length=3, width=0.5)
    return ax

def direct_label(ax, x, y, label, color="#1A1A1A", offset=(8, 0)):
    ax.annotate(label, xy=(x[-1], y[-1]), xytext=offset,
                textcoords="offset points", fontsize=12, color=color,
                fontfamily="sans-serif", va="center")

def annotate_point(ax, x, y, text, color="#5E6268"):
    ax.annotate(text, xy=(x, y), xytext=(0, 24), textcoords="offset points",
                fontsize=11, fontstyle="italic", color=color, ha="center",
                arrowprops=dict(arrowstyle="-", color="#CCCCCC", lw=0.5))

def sparkline(ax, data, color="#5E6268"):
    ax.plot(data, color=color, linewidth=1)
    ax.set_xlim(0, len(data) - 1)
    ax.plot(data.index(min(data)), min(data), "o", color="#F1A49E", markersize=2)
    ax.plot(data.index(max(data)), max(data), "o", color="#E8483F", markersize=2)
    ax.plot(len(data) - 1, data[-1], "o", color=color, markersize=2)
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

def rug_marks(ax, x_data, y_data, color="#999999", size=3):
    ax.plot(x_data, [ax.get_ylim()[0]] * len(x_data), "|", color=color, markersize=size, alpha=0.5)
    ax.plot([ax.get_xlim()[0]] * len(y_data), y_data, "_", color=color, markersize=size, alpha=0.5)

def estimate_bars(ax, labels, values, color="#E8483F"):
    for i, (label, val) in enumerate(zip(labels, values)):
        ax.bar(i, val, color=color, alpha=0.45 if str(label).endswith("E") else 0.75)
```

## Library-Specific Patterns and Gotchas

- **Horizontal bars:** sort descending, plot `ax.barh(..., height=0.6)`, hide all four spines plus `ax.set_xticks([])` and `ax.tick_params(left=False)`, and place values via `ax.text(bar.get_width() + pad, bar.get_y() + bar.get_height()/2, ...)`.
- **Left-flush titles and subtitles:** use `fig.text(0.12, 0.95, title, ...)` and `fig.text(0.12, 0.91, subtitle, ...)` paired with `plt.subplots_adjust(top=0.88)` when exporting standalone figures (HTML outputs still place titles in HTML above the image).
- **Seaborn:** initialise with `sns.set_theme(style="ticks", rc=TUFTE_RC)`. Always call `sns.despine()`, strip auto-added legends (`leg = ax.get_legend(); leg.remove()` if present), and apply `tufte_axes(ax, x_data, y_data)`.
- **Small multiples:** create grids with `plt.subplots(rows, cols, sharex=True, sharey=True)`, enforce one `set_ylim(global_min * 0.95, global_max * 1.05)` across panels, set `loc="left"` on panel titles, and suppress inner tick labels (`axes[0, :]` `labelbottom=False`, `axes[:, 1:]` `labelleft=False`).
