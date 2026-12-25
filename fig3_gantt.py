"""Figure 3: Gantt chart of a machine, vehicle or crew schedule.

CSV: resource, job, start, end   (optional: kind, resource_zh)
kind is 'task' or 'setup'; setups are hatched and carry no label.
"""
from matplotlib.patches import Patch
import pandas as pd

import orfig

# ---- Edit here -------------------------------------------------------------
TEXT = {
    "en": dict(x="Time (min)", y="", setup="Setup", makespan="Makespan = {v:g}"),
    "zh": dict(x="时间 (min)", y="", setup="换型准备", makespan="最大完工时间 = {v:g}"),
}
SHOW_MAKESPAN = True
ROW_MM = 8  # height of one row
# -----------------------------------------------------------------------------


def check(df):
    """Warn about impossible schedules before they reach a reviewer."""
    if (df["end"] < df["start"]).any():
        raise SystemExit("schedule: some tasks end before they start.")
    for what in ("resource", "job"):
        rows = df if what == "resource" else df[df["kind"] == "task"]
        for name, part in rows.sort_values("start").groupby(what):
            late = part["end"].cummax().shift() > part["start"] + 1e-9
            if late.any():
                orfig.warn(f"{what} {name}: overlapping tasks at start time(s) {part.loc[late, 'start'].tolist()}")


def draw(ax, df, text, lang):
    df = df.copy()
    df["kind"] = df["kind"].fillna("task").str.lower() if "kind" in df else "task"
    df["job"] = df["job"].astype(str)
    check(df)
    rows = list(pd.unique(df["resource"]))
    names = df.drop_duplicates("resource").set_index("resource")[orfig.label_column(df, "resource", lang)] \
        if orfig.label_column(df, "resource", lang) != "resource" else pd.Series(rows, index=rows)
    tasks = df[df["kind"] != "setup"]
    jobs = sorted(pd.unique(tasks["job"]), key=orfig.natural)
    look = {j: orfig.PALETTE[i % 8] if i % 16 < 8 else orfig.lighter(orfig.PALETTE[i % 8]) for i, j in enumerate(jobs)}

    labels = []
    for r in df.itertuples():
        y, w = rows.index(r.resource), r.end - r.start
        if r.kind == "setup":
            ax.barh(y, w, left=r.start, height=0.62, fc="white", ec=orfig.GREY, hatch="//////", lw=0.4, zorder=1.5)
            continue
        colour = look[r.job]
        ax.barh(y, w, left=r.start, height=0.62, fc=colour, ec="white", lw=0.6)
        labels.append((ax.text(r.start + w / 2, y, r.job, ha="center", va="center", fontsize=7,
                               color=orfig.text_on(colour)), w))
    ax.set_yticks(range(len(rows)), [names[r] for r in rows])
    ax.set_ylim(len(rows) - 0.45, -0.55)  # first resource on top
    end = df["end"].max()
    ax.set_xlim(min(0, df["start"].min()), end * 1.02)
    ax.set(xlabel=text["x"], ylabel=text["y"])
    ax.tick_params(axis="y", length=0)
    if SHOW_MAKESPAN:
        ax.axvline(end, color="black", lw=0.8, ls=(0, (4, 2)), zorder=3)
        ax.annotate(text["makespan"].format(v=end), (end, 1), xycoords=("data", "axes fraction"),
                    xytext=(0, 2), textcoords="offset points", ha="right", va="bottom", fontsize=7)

    # remove labels that are wider than their bar
    ax.figure.canvas.draw()
    hidden = []
    for label, w in labels:
        bar = abs(ax.transData.transform((w, 0))[0] - ax.transData.transform((0, 0))[0])
        if label.get_window_extent().width > 0.95 * bar:
            hidden.append(label.get_text())
            label.remove()
    if hidden:
        print(f"Note: bars too short for a label: {hidden}. Try a larger --width.")
    # colours repeat after 16 jobs, so a longer legend would mislead
    handles = [Patch(fc=c, ec="white", label=j) for j, c in look.items()] if len(jobs) <= 16 else []
    if (df["kind"] == "setup").any():
        handles.append(Patch(fc="white", ec=orfig.GREY, hatch="//////", lw=0.4, label=text["setup"]))
    return handles


def main():
    p = orfig.options(__doc__.splitlines()[0], "output/fig3_gantt", "double", data="schedule.csv")
    a = p.parse_args()
    orfig.use_style(a.lang, a.font)
    df = orfig.read_table(a.data, ["resource", "job", "start", "end"])
    fig, ax = orfig.new_figure(a.width, 24 + ROW_MM * df["resource"].nunique())
    handles = draw(ax, df, TEXT[a.lang], a.lang)
    fig.legend(handles=handles, loc="outside lower center", ncols=min(len(handles), 9),
               handlelength=1.4)
    orfig.save(fig, a.out, a.formats)


if __name__ == "__main__":
    main()
