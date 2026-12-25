"""Create the example CSV files. All values are SYNTHETIC: they come from the
random numbers and toy formulas below, not from a solver, a benchmark or a study.
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(7)


def save(df, name):
    df.to_csv(HERE / name, index=False, encoding="utf-8-sig")  # opens correctly in Excel


def tour(points):
    """Nearest neighbour plus 2-opt, starting and ending at point 0."""
    d = np.hypot(*(points[:, None] - points[None]).transpose(2, 0, 1))
    left, path = set(range(1, len(points))), [0]
    while left:
        path.append(min(left, key=lambda j: d[path[-1], j]))
        left.remove(path[-1])
    path.append(0)
    better = True
    while better:
        better = False
        for i in range(1, len(path) - 2):
            for j in range(i + 1, len(path) - 1):
                a, b, c, e = path[i - 1], path[i], path[j], path[j + 1]
                if d[a, c] + d[b, e] < d[a, b] + d[c, e] - 1e-9:
                    path[i:j + 1] = path[i:j + 1][::-1]
                    better = True
    return path


def routes():
    depot = np.array([50.0, 50.0])
    pts = []
    while len(pts) < 36:
        p = rng.uniform(3, 97, 2)
        if np.hypot(*(p - depot)) > 14 and all(np.hypot(*(p - q)) > 7.5 for q in pts):
            pts.append(p)
    pts = np.array(pts)
    pts = pts[np.argsort(np.arctan2(*(pts - depot).T[::-1]))]  # sweep around the depot
    demand = rng.integers(4, 25, len(pts))
    xy = np.vstack([depot, pts]).round(1)
    save(pd.DataFrame({"id": range(len(xy)), "x": xy[:, 0], "y": xy[:, 1],
                       "demand": [0, *demand], "type": ["depot"] + ["customer"] * len(pts)}), "nodes.csv")
    groups, load = [[]], 0
    for i, q in enumerate(demand, 1):
        if load + q > 100:
            groups.append([])
            load = 0
        groups[-1].append(i)
        load += q
    rows = []
    for k, g in enumerate(groups, 1):
        ids = [0, *g]
        rows.append((f"R{k}", "-".join(str(ids[i]) for i in tour(xy[ids]))))
    save(pd.DataFrame(rows, columns=["route", "sequence"]), "routes.csv")


def convergence():
    rows = []
    for m, (final, speed) in {"A": (1012, 260), "B": (1030, 420), "C": (1055, 180)}.items():
        for run in range(1, 11):
            end = final + rng.normal(0, 6)
            scale = speed * rng.uniform(0.8, 1.25)
            best = np.inf
            for x in np.unique(np.r_[0, rng.integers(1, 5001, 160)]):
                value = end + (1400 - end) * np.exp(-(x / scale) ** 0.7) + rng.exponential(4)
                if value < best:
                    best = value
                    rows.append((f"Method {m}", f"方法 {m}", run, x, round(value, 1)))
    save(pd.DataFrame(rows, columns=["method", "method_zh", "run", "x", "objective"]), "convergence.csv")


def schedule(jobs=6, machines=5, setup=2):
    """Greedy job-shop schedule: always start the operation that can start first."""
    order = [rng.permutation(machines) for _ in range(jobs)]
    time = rng.integers(6, 19, (jobs, machines))
    step, job_free, machine_free = [0] * jobs, [0] * jobs, [0] * machines
    last, rows = [None] * machines, []
    while any(s < machines for s in step):
        options = []
        for j in range(jobs):
            if step[j] < machines:
                m = order[j][step[j]]
                change = setup if last[m] is not None else 0
                options.append((max(job_free[j], machine_free[m] + change), time[j, m], j, m, change))
        start, length, j, m, change = min(options)
        name = (f"Machine {m + 1}", f"机器 {m + 1}")
        if change:
            rows.append((*name, f"J{j + 1}", "setup", start - change, start))
        rows.append((*name, f"J{j + 1}", "task", start, start + length))
        job_free[j] = machine_free[m] = start + length
        step[j] += 1
        last[m] = j
    df = pd.DataFrame(rows, columns=["resource", "resource_zh", "job", "kind", "start", "end"])
    save(df.sort_values(["resource", "start"]), "schedule.csv")


def sensitivity():
    names = {"demand": ("Customer demand", "客户需求"), "capacity": ("Vehicle capacity", "车辆容量"),
             "fuel": ("Fuel price", "燃油价格"), "wage": ("Driver wage", "司机工资"),
             "window": ("Time-window width", "时间窗宽度"), "service": ("Service time", "服务时间")}

    def cost(**change):
        f = {k: 1 + change.get(k, 0) / 100 for k in names}
        trips = (f["demand"] / f["capacity"]) ** 0.8
        return (330 * trips + 260 * f["fuel"] * trips ** 0.6
                + 410 * f["wage"] * (0.7 * trips ** 0.5 + 0.2 * f["service"] + 0.1 * f["window"] ** -1.5))

    save(pd.DataFrame([(*names[k], round(cost(**{k: -20}), 1), round(cost(**{k: 20}), 1)) for k in names],
                      columns=["parameter", "parameter_zh", "objective_low", "objective_high"]), "tornado.csv")
    save(pd.DataFrame([(x, y, round(cost(capacity=x, demand=y), 1))
                       for y in range(-20, 21, 10) for x in range(-20, 21, 10)],
                      columns=["x", "y", "objective"]), "grid.csv")


if __name__ == "__main__":
    routes()
    convergence()
    schedule()
    sensitivity()
