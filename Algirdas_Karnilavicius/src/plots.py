"""Plots formatting, to save time"""
import numpy as np
import matplotlib.pyplot as plt
from config import FIGURES_DIR


# same scientific format for all figures
def save_figure(filename):
    """Ticks inwards on all sides, then save into results/figures."""
    plt.tick_params(direction="in", top=True, right=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(FIGURES_DIR / filename, dpi=150, bbox_inches="tight")
    plt.close()


def bar_with_errors(counts, xlabel, title, filename, labels=None):
    """Bar chart of crash counts with ±√n error bars, saved into results/figures."""
    errors = np.sqrt(counts.values)
    plt.bar(counts.index, counts.values, yerr=errors, capsize=2, color="0.75", edgecolor="black")
    if labels is not None:
        plt.xticks(counts.index, labels)     # replace 0, 1, 2 ... with names
    plt.xlabel(xlabel)
    plt.ylabel("Number of crashes, 2019–2025")
    save_figure(filename)


def histogram_with_fit(counts, edges, function, params, xlabel, title, filename):
    """Histogram with ±√n error bars and the fitted curve on top, saved into results/figures."""
    centres = (edges[:-1] + edges[1:]) / 2
    plt.errorbar(centres, counts, yerr=np.sqrt(counts), fmt="o", capsize=2, color="black", label="data")
    x = np.linspace(edges[0], edges[-1], 300)
    plt.plot(x, function(x, *params), color="tab:red", label="Gaussian fit")
    plt.xlabel(xlabel)
    plt.ylabel("Number of days")
    plt.legend(frameon=False)
    save_figure(filename)


def points_with_fit(x, y, y_errors, function, params, xlabel, ylabel, title, filename, labels=None):
    """Data points with error bars and the fitted curve on top, saved into results/figures."""
    plt.errorbar(x, y, yerr=y_errors, fmt="o", capsize=2, color="black", label="data")
    smooth_x = np.linspace(min(x), max(x), 300)
    plt.plot(smooth_x, function(smooth_x, *params), color="tab:red", label="fit")
    if labels is not None:
        plt.xticks(x, labels)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.legend(frameon=False)
    save_figure(filename)


def bars(names, values, errors, ylabel, title, filename):
    """Bar chart with given error bars (not √n), saved into results/figures."""
    plt.bar(names, values, yerr=errors, capsize=4, color="0.75", edgecolor="black")
    plt.ylabel(ylabel)
    save_figure(filename)