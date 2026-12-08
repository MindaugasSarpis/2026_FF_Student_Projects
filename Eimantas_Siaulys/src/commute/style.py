"""Shared plot style so every figure looks the same."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
DAY_COLORS = {  # fixed order, one colour per weekday
    "monday": "#257de0", "tuesday": "#f47230", "wednesday": "#00b894",
    "thursday": "#f2a600", "friday": "#ee7fac",
}


def apply():
    plt.rcParams.update({
        "figure.dpi": 150, "savefig.dpi": 150, "savefig.bbox": "tight",
        "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold",
        "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "text.color": INK,
        "legend.frameon": False,
    })
