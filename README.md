# OR paper figure templates

Five editable figures for operations research papers, with English and Chinese labels.
[中文说明](README.zh-CN.md) · **[Vote for what comes next](https://github.com/fsdyg-yxx/or-figure-templates/issues/1)**

![The five figures: route map, convergence curves, Gantt chart, sensitivity analysis and ALNS flowchart](gallery/overview_en.png)

| | Template | Shows | Default width |
|---|---|---|---|
| 1 | `fig1_route_map.py` | Vehicle routes, direction, demand and load | single column, 89 mm |
| 2 | `fig2_convergence.py` | Median and interquartile range over repeated runs, with a zoomed inset | single column, 89 mm |
| 3 | `fig3_gantt.py` | Machine, vehicle or crew schedule with setups and makespan | full page, 183 mm |
| 4 | `fig4_sensitivity.py` | Tornado chart and two-parameter heatmap | full page, 183 mm |
| 5 | `drawio/fig5_alns_flowchart.drawio` | ALNS flowchart, one tab per language | single column, 89 mm |

**The example data are synthetic.** They come from random numbers and toy formulas in
`data/make_synthetic_data.py`. They are not benchmark results, so do not cite them.

## Start

macOS or Linux, in a terminal opened in this folder:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python make_all.py
```

The figures appear in `output/` as PDF (for LaTeX) and PNG (600 dpi, for Word).
`gallery/` shows what to expect.

Run on Linux and on macOS (Python 3.9). Not tested on Windows yet: there, start with
`python -m venv .venv` and `.venv\Scripts\activate`, and open an issue if something breaks.

## Use your own data

Copy the example CSV, replace the rows, and pass your file:

```
python fig1_route_map.py --nodes my_nodes.csv --routes my_routes.csv --capacity 200
python fig2_convergence.py --data my_runs.csv --reference 1000
python fig3_gantt.py --data my_schedule.csv
python fig4_sensitivity.py --tornado my_tornado.csv --grid my_grid.csv --base 15230
```

| Figure | CSV columns |
|---|---|
| 1 | nodes: `id, x, y, demand, type` (`depot` or `customer`); routes: `route, sequence` (such as `0-5-12-0`, so ids cannot contain a hyphen) |
| 2 | `method, run, x, objective`. Assumes minimisation. One row per improvement is enough |
| 3 | `resource, job, start, end`, optional `kind` (`task` or `setup`) |
| 4 | tornado: `parameter, objective_low, objective_high`; grid: `x, y, objective` |

Text columns can have a Chinese twin, such as `method_zh`, which `--lang zh` uses.
The scripts warn about overloaded vehicles, customers missed or visited twice, and
overlapping tasks.

## Change the look

| To change | Do this |
|---|---|
| Axis titles and units | Edit `TEXT` at the top of the script |
| Language | `--lang en` or `--lang zh` |
| Width | `--width single`, `--width double`, or millimetres such as `--width 84` |
| Font | `--font serif` for Times New Roman with SimSun |
| File type | `--formats pdf svg tiff` |
| Colours and sizes for all figures | Edit `orfig.py` |

Figures are saved at their printed size, with 7 to 9 pt text. Insert them at 100 %,
and check the width your journal asks for:

```latex
\includegraphics{fig1_route_map.pdf}   % no width= needed
```

**Chinese fonts.** The scripts use the first one installed, such as Microsoft YaHei,
SimSun, Songti SC or Noto Sans CJK SC. If there is none, they tell you what to install.

**Flowchart.** Open the file at [app.diagrams.net](https://app.diagrams.net), pick a tab
at the bottom, then export as PDF with "Crop" ticked. The logic minimises *f*, with
simulated-annealing acceptance and weights updated once per segment. Edit it to match
your own algorithm.

## Caption starters

1. Vehicle routes for [instance]: [n] customers, [k] vehicles of capacity [Q]. Marker area grows with demand; thin lines are the first and last legs.
2. Convergence of [methods] on [instance]. Lines show the median of [n] runs and bands the interquartile range. The gap is relative to [reference and its source].
3. Schedule for [instance] with [n] jobs on [m] machines. Hatched bars are setups; the dashed line marks the makespan.
4. Sensitivity of total cost. (a) One parameter changed by ±20 %, the others held at the base case. (b) Vehicle capacity and demand changed together; the outlined cell is the base case.
5. ALNS procedure. Shaded steps form the adaptive operator selection. *s*: current solution; *s*′: candidate; *s*\*: best; *w*: operator weights; *T*: temperature; *c*: cooling rate.

## License

[MIT](LICENSE), © 2026 Xing. Free to use and change, including in published papers. If you share the
templates themselves, keep the license file.
