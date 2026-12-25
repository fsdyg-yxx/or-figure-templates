"""Shared style for the OR figure templates: page widths, fonts, colours, saving.

Every template imports this file, so a change here changes all of them.
"""
import argparse
import logging
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files without opening a window
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import to_rgb

HERE = Path(__file__).resolve().parent

# Printed widths in mm. Check your journal's author guide and edit if needed.
WIDTHS_MM = {"single": 89, "double": 183}

# Okabe-Ito colours, reordered; chosen to stay apart under colour blindness.
PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#7A5195", "#5C5C5C"]
LINESTYLES = ["-", (0, (5, 1.6)), (0, (1.2, 1.2)), (0, (6, 1.5, 1.2, 1.5))]
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "h"]
GREY = "#5F5F5F"

# The first installed font of each list is used. Latin letters and digits come
# from the first list, Chinese characters from the second.
LATIN = {
    "sans": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "serif": ["Times New Roman", "Times", "Liberation Serif", "DejaVu Serif"],
}
CHINESE = {
    "sans": ["Microsoft YaHei", "SimHei", "PingFang SC", "Hiragino Sans GB", "Heiti SC", "Heiti TC",
             "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "WenQuanYi Zen Hei",
             "WenQuanYi Micro Hei", "Arial Unicode MS", "Noto Sans CJK JP"],
    "serif": ["SimSun", "Songti SC", "STSong", "Noto Serif CJK SC", "Noto Serif SC",
              "Source Han Serif SC", "Noto Serif CJK JP"],
}


def _first_installed(names):
    installed = {f.name for f in font_manager.fontManager.ttflist}
    return next((n for n in names if n in installed), None)


def use_style(lang="en", font="sans"):
    """Set fonts, sizes and line weights. Call before creating a figure."""
    latin = _first_installed(LATIN[font])
    chinese = _first_installed(CHINESE[font]) or _first_installed(CHINESE["sans"] + CHINESE["serif"])
    if lang == "zh" and chinese is None:
        sys.exit("No Chinese font found. Install Noto Sans SC (free, https://fonts.google.com/noto), "
                 "then delete matplotlib's font cache folder:\n  " + matplotlib.get_cachedir())
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)  # Chinese fonts often lack bold
    plt.rcParams.update({
        "font.family": [f for f in (latin, chinese) if f],
        "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
        "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "lines.linewidth": 1.2, "hatch.linewidth": 0.5,
        "legend.frameon": False, "legend.handlelength": 2.2, "legend.columnspacing": 1.2,
        "axes.unicode_minus": True, "mathtext.fontset": "stix" if font == "serif" else "stixsans",
        "pdf.fonttype": 42, "ps.fonttype": 42,  # embed editable TrueType fonts
        "savefig.dpi": 600, "figure.dpi": 150,
    })


def new_figure(width, height_mm, **kwargs):
    """Create a figure at its printed size. width: 'single', 'double' or mm."""
    mm = WIDTHS_MM[width] if width in WIDTHS_MM else float(width)
    return plt.subplots(figsize=(mm / 25.4, height_mm / 25.4), layout="constrained", **kwargs)


def save(fig, stem, formats):
    """Save at exactly the size asked for (no cropping), one file per format."""
    Path(stem).parent.mkdir(parents=True, exist_ok=True)
    for ext in formats:
        path = f"{stem}.{ext}"
        fig.savefig(path)
        print("saved", path)
    plt.close(fig)


def read_table(path, required):
    """Read a CSV (UTF-8, or GBK as Chinese Excel saves it) and check its columns."""
    try:
        df = pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="gb18030")
    missing = [c for c in required if c not in df.columns]
    if missing:
        sys.exit(f"{path}: missing column(s) {missing}. Found {list(df.columns)}.")
    empty = [c for c in required if df[c].isna().any()]
    if empty:
        sys.exit(f"{path}: empty cells in column(s) {empty}.")
    return df


def label_column(df, column, lang):
    """Use the '<column>_zh' column for Chinese figures when the file has one."""
    return f"{column}_zh" if lang == "zh" and f"{column}_zh" in df.columns else column


def _luminance(colour):
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in to_rgb(colour)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def text_on(colour):
    """Black or white, whichever is easier to read on this fill colour."""
    return "black" if _luminance(colour) > 0.179 else "white"


def text_shade(colour):
    """A darker shade of this colour that is readable as text on white paper."""
    rgb = to_rgb(colour)
    while 1.05 / (_luminance(rgb) + 0.05) < 4.5:
        rgb = tuple(0.95 * c for c in rgb)
    return rgb


def natural(name):
    """Sort key that puts J2 before J10."""
    return [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.split(r"(\d+)", str(name)) if p]


def line_look(i):
    """Colour and dash pattern of series i; no pair repeats within 32 series."""
    n = len(PALETTE)
    return PALETTE[i % n], LINESTYLES[(i + i // n) % len(LINESTYLES)]


def lighter(colour, share=0.5):
    return tuple(1 - share * (1 - c) for c in to_rgb(colour))


def warn(message):
    print("Warning:", message, file=sys.stderr)


def options(description, stem, width, **data_files):
    """Command-line options shared by all templates."""
    p = argparse.ArgumentParser(description=description, formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument("--lang", choices=["en", "zh"], default="en", help="label language")
    p.add_argument("--font", choices=["sans", "serif"], default="sans",
                   help="serif = Times New Roman with SimSun")
    p.add_argument("--width", default=width, help="single, double, or a width in mm")
    p.add_argument("--formats", nargs="+", default=["pdf", "png"], help="pdf png svg tiff")
    p.add_argument("--out", default=stem, help="output path without extension")
    for name, default in data_files.items():
        p.add_argument(f"--{name}", default=str(HERE / "data" / default), help="CSV file")
    return p
