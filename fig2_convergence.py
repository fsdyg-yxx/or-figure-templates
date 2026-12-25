"""Figure 2: convergence of several methods over repeated runs.

CSV: method, run, x, objective   (optional: method_zh)
x is the iteration or the CPU time. Log a row whenever the best objective
improves; the runs do not need to share the same x values.
"""
from matplotlib.patches import ConnectionPatch
import numpy as np

import orfig

# ---- Edit here -------------------------------------------------------------
TEXT = {
    "en": dict(x="Iteration", y="Best objective value", gap="Gap to reference (%)",
               key="Line: median of {n} runs. Band: interquartile range."),
    "zh": dict(x="迭代次数", y="当前最优目标值", gap="与参考值的差距 (%)",
               key="实线/虚线：{n} 次运行的中位数；阴影：四分位距"),
}
ZOOM_LAST = 0.4  # the inset magnifies this last share of the x axis; None = no inset
INSET = (0.42, 0.45, 0.56, 0.53)  # left, bottom, width, height as shares of the plot
HEIGHT_MM = 72
# -----------------------------------------------------------------------------


def on_grid(df, grid):
    """Best value so far of each run at each grid point (runs x grid)."""
    rows = []
    for _, run in df.sort_values("x").groupby("run"):
        best = np.minimum.accumulate(run["objective"].to_numpy(float))
        pos = np.searchsorted(run["x"].to_numpy(float), grid, side="right") - 1
        rows.append(np.where(pos >= 0, best[np.clip(pos, 0, None)], np.nan))
    return np.array(rows)


def draw(ax, df, text, lang, reference=None):
    name = orfig.label_column(df, "method", lang)
    start = df.groupby(["method", "run"])["x"].min().max()  # every run has a value from here on
    grid = np.linspace(start, df["x"].max(), 400)
    curves = []
    for label, part in df.groupby(name, sort=False):
        y = on_grid(part, grid)
        if reference is not None:
            y = 100 * (y - reference) / abs(reference)
        curves.append((label, *np.percentile(y, [25, 50, 75], axis=0)))

    def plot(target, every):
        for i, (label, lo, mid, hi) in enumerate(curves):
            c, style = orfig.line_look(i)
            target.fill_between(grid, lo, hi, color=c, alpha=0.18, lw=0)
            target.plot(grid, mid, color=c, ls=style,
                        marker=orfig.MARKERS[i % len(orfig.MARKERS)], ms=3.2,
                        markevery=(5 + 9 * i, every), label=label)

    plot(ax, 60)
    ax.set(xlabel=text["x"], ylabel=text["y"] if reference is None else text["gap"])
    ax.margins(x=0.02)
    ax.get_xlim(), ax.get_ylim()  # apply the axis limits before measuring positions
    to_axes = ax.transData + ax.transAxes.inverted()
    under = any((p[:, 1][p[:, 0] > INSET[0] - 0.1] > INSET[1] - 0.1).any()
                for p in (to_axes.transform(np.c_[grid, c[3]]) for c in curves))
    if ZOOM_LAST and under:
        print("Note: no inset, because it would cover the curves. Move it with INSET.")
    elif ZOOM_LAST:
        tail = grid >= grid[-1] - ZOOM_LAST * (grid[-1] - grid[0])
        lo = min(c[1][tail].min() for c in curves)
        hi = max(c[3][tail].max() for c in curves)
        pad = 0.08 * (hi - lo or 1)
        inset = ax.inset_axes(INSET)
        plot(inset, 40)
        inset.set(xlim=(grid[tail][0], grid[-1]), ylim=(lo - pad, hi + pad))
        inset.spines[["top", "right"]].set_visible(True)
        inset.locator_params(nbins=4)
        (x0, x1), (y0, y1) = inset.get_xlim(), inset.get_ylim()
        ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color=orfig.GREY, lw=0.6, label="_zoomed area")
        for x, corner in ((x0, 0), (x1, 1)):  # join the top of the area to the bottom of the inset
            ax.add_artist(ConnectionPatch((x, y1), (corner, 0), ax.transData, inset.transAxes,
                                          color=orfig.GREY, lw=0.6))
    runs = sorted(set(df.groupby("method")["run"].nunique()))
    return text["key"].format(n="/".join(map(str, runs))) if runs != [1] else None


def main():
    p = orfig.options(__doc__.splitlines()[0], "output/fig2_convergence", "single", data="convergence.csv")
    p.add_argument("--reference", type=float,
                   help="best known value or lower bound; plots the gap in %% instead of the objective")
    a = p.parse_args()
    orfig.use_style(a.lang, a.font)
    df = orfig.read_table(a.data, ["method", "run", "x", "objective"])
    fig, ax = orfig.new_figure(a.width, HEIGHT_MM)
    key = draw(ax, df, TEXT[a.lang], a.lang, a.reference)
    fig.legend(*ax.get_legend_handles_labels(), title=key, title_fontsize=7,
               loc="outside lower center", ncols=3)
    orfig.save(fig, a.out, a.formats)


if __name__ == "__main__":
    main()
