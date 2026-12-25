"""Figure 1: vehicle route map (CVRP, VRPTW and similar problems).

nodes CSV : id, x, y, demand, type       (type is 'depot' or 'customer')
routes CSV: route, sequence              (for example R1, 0-5-12-3-0)
"""
from matplotlib.lines import Line2D
import numpy as np

import orfig

# ---- Edit here -------------------------------------------------------------
TEXT = {
    "en": dict(x="x coordinate (km)", y="y coordinate (km)", depot="Depot",
               customer="Customer (area = demand)", load="{r} (load {q:g}{cap})"),
    "zh": dict(x="横坐标 (km)", y="纵坐标 (km)", depot="配送中心",
               customer="客户（面积表示需求量）", load="{r}（载重 {q:g}{cap}）"),
}
FADE_DEPOT_LEGS = True  # draw the first and last leg thin, so the clusters stand out
HEIGHT_MM = None  # None = fit the map and the legend
# -----------------------------------------------------------------------------


def draw(ax, nodes, routes, text, capacity=None):
    nodes = nodes.assign(id=nodes["id"].astype(str)).set_index("id")
    if nodes.index.has_duplicates:
        raise SystemExit("nodes: the id column has duplicates.")
    is_depot = nodes["type"].str.lower() == "depot"
    if not is_depot.any():
        raise SystemExit("nodes: one row needs type 'depot'.")
    customers, depots = nodes[~is_depot], nodes[is_depot]
    centre = depots[["x", "y"]].to_numpy(float).mean(axis=0)
    span = max(np.ptp(nodes["x"]), np.ptp(nodes["y"]))

    visits, handles, named = [], [], []
    for i, (name, seq) in enumerate(zip(routes["route"], routes["sequence"])):
        stops = [s.strip() for s in str(seq).split("-")]
        unknown = [s for s in stops if s not in nodes.index]
        if unknown:
            raise SystemExit(f"routes: {name} visits unknown node(s) {unknown}.")
        colour, style = orfig.line_look(i)
        xy = nodes.loc[stops, ["x", "y"]].to_numpy(float)
        for k, (a, b) in enumerate(zip(xy[:-1], xy[1:])):
            depot_leg = is_depot[stops[k]] or is_depot[stops[k + 1]]
            faint = depot_leg and FADE_DEPOT_LEGS
            ax.plot(*zip(a, b), color=colour, ls=style, lw=0.6 if faint else 1.3,
                    alpha=0.6 if faint else 1, zorder=1)
            if np.hypot(*(b - a)) > 0.05 * span:  # direction arrow at the middle of the leg
                mid, step = (a + b) / 2, (b - a) * 0.01
                ax.annotate("", mid + step, mid - step, zorder=2, arrowprops=dict(
                    arrowstyle="-|>", color=colour, lw=0, mutation_scale=6 if faint else 9, shrinkA=0, shrinkB=0))
        served = [s for s in stops if not is_depot[s]]
        visits += served
        load = nodes.loc[served, "demand"].sum()
        if capacity and load > capacity:
            orfig.warn(f"{name}: load {load:g} exceeds capacity {capacity:g}")
        # name the route beside its farthest customer that has room for a label
        if served:
            pts = nodes.loc[served, ["x", "y"]].to_numpy(float)
            pts = pts[np.argsort(-np.hypot(*(pts - centre).T))]
            far = next((p for p in pts if all(np.hypot(*(p - q)) > 0.1 * span for q in named)), pts[0])
            named.append(far)
            out = (far - centre) / (np.hypot(*(far - centre)) or 1)
            ax.annotate(str(name), far, xytext=out * 10, textcoords="offset points",
                        color=orfig.text_shade(colour),
                        weight="bold", ha="center", va="center", zorder=5)
        cap = f"/{capacity:g}" if capacity else ""
        handles.append(Line2D([], [], color=colour, ls=style, lw=1.3,
                              label=text["load"].format(r=name, q=load, cap=cap)))

    counts = {c: visits.count(c) for c in customers.index}
    wrong = {c: n for c, n in counts.items() if n != 1}
    if wrong:
        orfig.warn(f"customers not visited exactly once (id: visits): {wrong}")

    size = (40 * customers["demand"] / max(customers["demand"].max(), 1e-9)).clip(lower=3)
    ax.scatter(customers["x"], customers["y"], s=size, fc="white", ec="black", lw=0.7, zorder=3)
    ax.scatter(depots["x"], depots["y"], s=60, marker="s", fc="black", ec="white", lw=0.8, zorder=4)
    handles += [Line2D([], [], marker="s", color="black", ls="", ms=5.5, label=text["depot"]),
                Line2D([], [], marker="o", mfc="white", mec="black", mew=0.7, ls="", ms=5, label=text["customer"])]
    ax.set(xlabel=text["x"], ylabel=text["y"], aspect="equal")
    ax.margins(0.09)
    return handles


def main():
    p = orfig.options(__doc__.splitlines()[0], "output/fig1_route_map", "single",
                      nodes="nodes.csv", routes="routes.csv")
    p.add_argument("--capacity", type=float, help="vehicle capacity, shown in the legend")
    a = p.parse_args()
    orfig.use_style(a.lang, a.font)
    nodes = orfig.read_table(a.nodes, ["id", "x", "y", "demand", "type"])
    routes = orfig.read_table(a.routes, ["route", "sequence"])
    width = float(orfig.WIDTHS_MM.get(a.width, a.width))
    map_mm = (width - 14) * np.ptp(nodes["y"]) / (np.ptp(nodes["x"]) or 1)
    height = HEIGHT_MM or min(map_mm, 1.4 * width) + 13 + 3.7 * ((len(routes) + 3) // 2)
    fig, ax = orfig.new_figure(width, height)
    handles = draw(ax, nodes, routes, TEXT[a.lang], a.capacity)
    fig.legend(handles=handles, loc="outside lower center", ncols=2)
    orfig.save(fig, a.out, a.formats)


if __name__ == "__main__":
    main()
