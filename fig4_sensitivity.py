"""Figure 4: sensitivity analysis: (a) tornado chart, (b) two-parameter heatmap.

tornado CSV: parameter, objective_low, objective_high   (optional: parameter_zh)
             the objective with each parameter at its low and at its high value
grid CSV   : x, y, objective    one row per combination of the two parameters
--base is the objective at the base case; both panels show the change from it.
"""
import numpy as np
from matplotlib.patches import Rectangle

import orfig

# ---- Edit here -------------------------------------------------------------
TEXT = {
    "en": dict(change="Change in total cost (%)", low="Parameter −20%", high="Parameter +20%",
               x="Change in vehicle capacity (%)", y="Change in demand (%)"),
    "zh": dict(change="总成本变化 (%)", low="参数 −20%", high="参数 +20%",
               x="车辆容量变化 (%)", y="需求变化 (%)"),
}
LOW, HIGH = "#56B4E9", "#D55E00"  # the low bars are also hatched, for greyscale print
BASE_XY = (0, 0)  # cell outlined as the base case in (b); None = no outline
HEIGHT_MM = 72
# -----------------------------------------------------------------------------


def signed(v, digits=1):
    v = round(float(v), digits)
    return "0" if v == 0 else f"{v:+.{digits}f}".replace("-", "−")


def tick(v):
    return f"{v:g}".replace("-", "−")


def draw_tornado(ax, df, base, text, lang):
    low = 100 * (df["objective_low"].to_numpy(float) / base - 1)
    high = 100 * (df["objective_high"].to_numpy(float) / base - 1)
    order = np.argsort(-np.maximum(abs(low), abs(high)))  # largest effect on top
    names = df[orfig.label_column(df, "parameter", lang)].to_numpy()[order]
    y = np.arange(len(order))
    ax.barh(y, low[order], 0.6, color=LOW, ec="black", lw=0.5, hatch="////", label=text["low"])
    ax.barh(y, high[order], 0.6, color=HIGH, ec="black", lw=0.5, label=text["high"])
    ax.axvline(0, color="black", lw=0.8)
    for yi, l, h in zip(y, low[order], high[order]):
        same_side = l * h > 0
        for v in ([max(l, h, key=abs)] if same_side else [l, h]):
            ax.annotate(signed(v), (v, yi), xytext=(3 if v > 0 else -3, 0), textcoords="offset points",
                        ha="left" if v > 0 else "right", va="center", fontsize=7)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.margins(x=0.2)
    ax.set_xlabel(text["change"])


def draw_heatmap(fig, ax, df, base, text):
    table = df.pivot(index="y", columns="x", values="objective")
    if table.isna().any().any():
        orfig.warn("grid: some parameter combinations are missing and stay blank")
    z = 100 * (table.to_numpy(float) / base - 1)
    limit = np.nanmax(abs(z)) or 1
    image = ax.imshow(z, cmap="RdBu_r", vmin=-limit, vmax=limit, origin="lower", aspect="auto")
    for (i, j), v in np.ndenumerate(z):
        if np.isfinite(v):
            ax.text(j, i, signed(v), ha="center", va="center", fontsize=7,
                    color=orfig.text_on(image.cmap(image.norm(v))[:3]))
    ax.set_xticks(range(table.shape[1]), [tick(v) for v in table.columns])
    ax.set_yticks(range(table.shape[0]), [tick(v) for v in table.index])
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    if BASE_XY and BASE_XY[0] in table.columns and BASE_XY[1] in table.index:
        j, i = table.columns.get_loc(BASE_XY[0]), table.index.get_loc(BASE_XY[1])
        ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec="black", lw=1.4))
    ax.set(xlabel=text["x"], ylabel=text["y"])
    bar = fig.colorbar(image, ax=ax, pad=0.02, aspect=25)
    bar.set_label(text["change"])
    bar.outline.set_visible(False)


def main():
    p = orfig.options(__doc__.splitlines()[0], "output/fig4_sensitivity", "double",
                      tornado="tornado.csv", grid="grid.csv")
    p.add_argument("--base", type=float, default=1000, help="objective value of the base case")
    p.add_argument("--panel", choices=["both", "a", "b"], default="both", help="draw one panel only")
    a = p.parse_args()
    orfig.use_style(a.lang, a.font)
    text = TEXT[a.lang]
    fig, axes = orfig.new_figure(a.width, HEIGHT_MM, ncols=2 if a.panel == "both" else 1, squeeze=False)
    axes = list(axes[0])
    if a.panel in ("both", "a"):
        ax = axes[0]
        draw_tornado(ax, orfig.read_table(a.tornado, ["parameter", "objective_low", "objective_high"]),
                     a.base, text, a.lang)
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncols=2, handlelength=1.4)
    if a.panel in ("both", "b"):
        draw_heatmap(fig, axes[-1], orfig.read_table(a.grid, ["x", "y", "objective"]), a.base, text)
    if a.panel == "both":
        for ax, letter in zip(axes, "ab"):
            ax.set_title(f"({letter})", loc="left", weight="bold", fontsize=9)
    orfig.save(fig, a.out, a.formats)


if __name__ == "__main__":
    main()
