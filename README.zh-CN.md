# 运筹学论文绘图模板

五个可直接修改的运筹学论文插图模板，支持中英文标签切换。[English](README.md) · **[投票：下一个做什么](https://github.com/fsdyg-yxx/or-figure-templates/issues/1)**

![五个模板：车辆路径图、收敛曲线、甘特图、灵敏度分析和 ALNS 流程图](gallery/overview_zh.png)

| | 模板 | 内容 | 默认宽度 |
|---|---|---|---|
| 1 | `fig1_route_map.py` | 车辆路径图：行驶方向、需求量、载重 | 单栏 89 mm |
| 2 | `fig2_convergence.py` | 收敛曲线：多次运行的中位数与四分位距，带局部放大图 | 单栏 89 mm |
| 3 | `fig3_gantt.py` | 甘特图：机器、车辆或人员排程，含准备时间与最大完工时间 | 通栏 183 mm |
| 4 | `fig4_sensitivity.py` | 灵敏度分析：龙卷风图与双参数热力图 | 通栏 183 mm |
| 5 | `drawio/fig5_alns_flowchart.drawio` | ALNS 流程图，中英文各一页 | 单栏 89 mm |

**示例数据均为虚构数据**，由 `data/make_synthetic_data.py` 中的随机数和简单公式生成，
不是算例测试结果，请勿引用。

## 快速开始

macOS 或 Linux：在本文件夹中打开终端，依次运行

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python make_all.py
```

图片保存在 `output/` 文件夹：PDF 用于 LaTeX，PNG（600 dpi）用于 Word。预期效果见 `gallery/`。

已在 Linux 和 macOS（Python 3.9）上运行过，Windows 尚未测试。Windows 用户请先运行
`python -m venv .venv` 和 `.venv\Scripts\activate`，遇到问题欢迎提 issue。

## 使用自己的数据

复制示例 CSV，替换其中的数据，再指定文件：

```
python fig1_route_map.py --nodes my_nodes.csv --routes my_routes.csv --capacity 200 --lang zh
python fig2_convergence.py --data my_runs.csv --reference 1000 --lang zh
python fig3_gantt.py --data my_schedule.csv --lang zh
python fig4_sensitivity.py --tornado my_tornado.csv --grid my_grid.csv --base 15230 --lang zh
```

| 图 | CSV 列名 |
|---|---|
| 1 | 节点：`id, x, y, demand, type`（`depot` 或 `customer`）；路径：`route, sequence`（如 `0-5-12-0`，因此 id 中不能含连字符） |
| 2 | `method, run, x, objective`，默认目标为最小化，只需记录每次改进 |
| 3 | `resource, job, start, end`，可选 `kind`（`task` 或 `setup`） |
| 4 | 龙卷风图：`parameter, objective_low, objective_high`；热力图：`x, y, objective` |

文字列可以增加对应的中文列，例如 `method_zh`，使用 `--lang zh` 时会自动读取。
CSV 支持 UTF-8 和 GBK 编码。如果车辆超载、客户漏访或重复访问、任务时间重叠，脚本会给出警告。

## 调整样式

| 要修改的内容 | 方法 |
|---|---|
| 坐标轴标题和单位 | 修改脚本开头的 `TEXT` |
| 语言 | `--lang zh` 或 `--lang en` |
| 宽度 | `--width single`、`--width double`，或毫米数，如 `--width 84` |
| 字体 | `--font serif`：中文宋体，西文 Times New Roman |
| 文件格式 | `--formats pdf svg tiff` |
| 所有图的颜色和字号 | 修改 `orfig.py` |

图片按实际印刷尺寸保存，字号为 7 至 9 pt，插入论文时保持 100 % 比例即可。
投稿前请核对目标期刊要求的图片宽度。

**中文字体：** 脚本会自动选用已安装的中文字体，如微软雅黑、宋体、Songti SC 或 Noto Sans CJK SC。
如果没有找到，会提示需要安装的字体。

**流程图：** 用 [app.diagrams.net](https://app.diagrams.net) 打开文件，在底部选择语言页面，
导出 PDF 时勾选“裁剪”。图中以最小化 *f* 为目标，采用模拟退火接受准则，每个阶段更新一次权重。
请按自己的算法修改。

## 图注参考

1. [算例] 的车辆路径：[n] 个客户，[k] 辆容量为 [Q] 的车辆。圆圈面积随需求量增大，细线为首末路段。
2. [方法] 在 [算例] 上的收敛曲线。曲线为 [n] 次运行的中位数，阴影为四分位距，差距相对于 [参考值及其来源] 计算。
3. [算例] 的调度方案：[n] 个工件，[m] 台机器。斜线条块为换型准备，虚线为最大完工时间。
4. 总成本的灵敏度分析。(a) 单个参数变化 ±20 %，其余参数保持基准值；(b) 车辆容量与需求同时变化，黑框为基准情形。
5. ALNS 算法流程。蓝色步骤为自适应算子选择。*s*：当前解；*s*′：候选解；*s*\*：历史最优解；*w*：算子权重；*T*：温度；*c*：降温系数。

## 许可证

[MIT](LICENSE)，© 2026 Xing。可自由使用和修改，包括用于发表论文。转发模板本身时，请保留许可证文件。
