"""Report figures, saved to results/figures/*.png (used by step 4)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

COLORS = {
    "euler": "#d1495b", "leapfrog": "#edae49", "rk4": "#00798c", "yoshida4": "#30638e",
    "Mercury": "#9e9e9e", "Venus": "#e3b96d", "Earth": "#4f86f7", "Mars": "#d1603d",
    "Jupiter": "#c99b6d", "Saturn": "#e6c87a", "Uranus": "#7fd1d8", "Neptune": "#7b61ff",
}


def _style(ax, title, xlabel, ylabel):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, which="major", alpha=0.3)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def make_figures(results_dir: Path, trajectory=None) -> list[Path]:
    a = json.loads((results_dir / "analysis.json").read_text(encoding="utf-8"))
    out = results_dir / "figures"
    out.mkdir(parents=True, exist_ok=True)
    paths = []

    fig, ax = plt.subplots(figsize=(7, 4.2))
    for name, s in a["conservation"]["series"].items():
        ax.semilogy(s["t_years"][1:], s["rel_energy_error"][1:], label=name, color=COLORS.get(name), lw=1.4)
    dt = a["conservation"]["summary"][0]["dt_days"]
    _style(ax, f"Energy error over time (dt = {dt:g} days)", "years", "|ΔE / E₀|")
    ax.legend(loc="center right", framealpha=0.92)
    paths.append(out / "energy_conservation.png")
    fig.tight_layout(); fig.savefig(paths[-1], dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    orders = {o["integrator"]: o["measured_order"] for o in a["convergence"]["orders"]}
    for name in orders:
        rows = [r for r in a["convergence"]["rows"] if r["integrator"] == name]
        ax.loglog([r["dt_days"] for r in rows], [r["max_position_error_km"] for r in rows], "o-",
                  color=COLORS.get(name), label=f"{name} (slope ≈ {orders[name]})")
    _style(ax, "Error after 1 year vs time step", "time step (days)", "worst position error (km)")
    ax.legend(frameon=False)
    paths.append(out / "convergence.png")
    fig.tight_layout(); fig.savefig(paths[-1], dpi=150); plt.close(fig)

    k = a["kepler"]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    aa = np.array([r["a_au"] for r in k["rows"]])
    pp = np.array([r["period_sim_days"] for r in k["rows"]]) / 365.25
    xs = np.logspace(np.log10(aa.min() * 0.8), np.log10(aa.max() * 1.2), 50)
    ax.loglog(xs, 10 ** k["fit"]["intercept"] * xs ** k["fit"]["slope"], color="#888", lw=1,
              label=f"fit: P ∝ a^{k['fit']['slope']:.4f}  (R² = {k['fit']['r2']:.6f})")
    for r, x, y in zip(k["rows"], aa, pp):
        ax.loglog(x, y, "o", color=COLORS.get(r["body"]), ms=8)
        ax.annotate(r["body"], (x, y), textcoords="offset points", xytext=(6, -10), fontsize=9)
    _style(ax, "Kepler's third law from the simulation", "semi-major axis a (AU)", "period P (years)")
    ax.legend(frameon=False, loc="upper left")
    paths.append(out / "kepler_third_law.png")
    fig.tight_layout(); fig.savefig(paths[-1], dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    for body, s in a["validation"]["series"].items():
        t = np.array(s["t_years"])
        y = np.array(s["angle_arcsec"])
        ax.semilogy(t[1:], np.maximum(y[1:], 1e-3), label=body, color=COLORS.get(body), lw=1.3)
    _style(ax, f"Simulation vs {a['meta']['source']} data", "years after epoch",
           "direction error (arcsec)")
    ax.axhline(60, color="#888", ls=":", lw=1)
    ax.text(0.5, 66, "1 arcminute", fontsize=8, color="#666")
    ax.legend(frameon=False, ncol=4, fontsize=8)
    paths.append(out / "validation_error.png")
    fig.tight_layout(); fig.savefig(paths[-1], dpi=150); plt.close(fig)

    if trajectory is not None:
        hpos, _ = trajectory.heliocentric()
        fig, axes = plt.subplots(1, 2, figsize=(10, 5))
        for ax, (names, lim, title) in zip(axes, [
            (trajectory.names[1:5], 1.8, "Inner planets"),
            (trajectory.names[5:], 32, "Outer planets"),
        ]):
            ax.plot(0, 0, "o", color="#f4c542", ms=10)
            for name in names:
                k = trajectory.names.index(name)
                ax.plot(hpos[:, k, 0], hpos[:, k, 1], lw=0.6, color=COLORS.get(name), label=name)
            ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal")
            _style(ax, title, "x (AU)", "y (AU)")
            ax.legend(frameon=False, fontsize=8, loc="upper right")
        paths.append(out / "orbits_top_view.png")
        fig.tight_layout(); fig.savefig(paths[-1], dpi=150); plt.close(fig)

    paths.append(report_figure(a, out))
    return paths


REPORT_STYLE = {
    "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
    "axes.spines.right": False, "xtick.direction": "out", "ytick.direction": "out",
    "axes.titlelocation": "left", "axes.titleweight": "normal", "savefig.dpi": 300,
    "mathtext.default": "regular",
}
REPORT_METHODS = [
    ("yoshida4", "Yoshida 4", "#1f5fbf", "-", 2.0),
    ("rk4", "RK4", "#4f7a8f", "-.", 1.2),
    ("leapfrog", "Leapfrog", "#8a8a8a", ":", 1.4),
    ("euler", "Euler", "#5c5c5c", "--", 1.2),
]


def _upper_envelope(t, y, windows=100):
    t, y = np.asarray(t, float), np.asarray(y, float)
    keep = [chunk[np.nanargmax(y[chunk])] for chunk in np.array_split(np.arange(1, len(t)), windows) if chunk.size]
    return t[keep], y[keep]


def report_figure(a: dict, out: Path, width_in: float = 7.9, height_in: float = 2.2):
    with plt.rc_context(REPORT_STYLE):
        fig, (ax_e, ax_k) = plt.subplots(1, 2, figsize=(width_in, height_in),
                                         gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.55})

        ends = []
        for key, name, color, dash, lw in REPORT_METHODS:
            s = a["conservation"]["series"][key]
            t, y = _upper_envelope(s["t_years"], s["rel_energy_error"])
            ax_e.plot(t, y, color=color, ls=dash, lw=lw)
            ends.append([np.log10(y[-1]), name, color])
        ax_e.set_yscale("log")
        ax_e.set_ylim(1e-9, 3)
        ax_e.set_xlim(0, 100)
        ax_e.set_yticks([1e-8, 1e-6, 1e-4, 1e-2, 1])
        ax_e.set_xlabel("years simulated")
        ax_e.set_ylabel("energy error |ΔE/E₀|")
        ax_e.set_title("Energy stays bounded only for symplectic methods")
        fig.canvas.draw()
        decades = np.log10(3) - np.log10(1e-9)
        gap = (10 / 72) * fig.dpi / ax_e.get_window_extent().height * decades
        ends.sort(key=lambda e: e[0])
        for i in range(1, len(ends)):
            ends[i][0] = max(ends[i][0], ends[i - 1][0] + gap)
        for level, name, color in ends:
            ax_e.annotate(name, xy=(100, 10 ** level), xytext=(4, 0), textcoords="offset points",
                          va="center", fontsize=8, color=color, annotation_clip=False)

        k = a["kepler"]
        rows = k["rows"]
        a_au = np.array([r["a_au"] for r in rows])
        p_yr = np.array([r["period_sim_days"] for r in rows]) / 365.25
        xs = np.logspace(np.log10(0.3), np.log10(40), 50)
        ax_k.plot(xs, 10 ** k["fit"]["intercept"] * xs ** k["fit"]["slope"], color="#8a8a8a", lw=1)
        ax_k.plot(a_au, p_yr, "o", color="#1f5fbf", ms=4.5)
        for i, (r, x, y) in enumerate(zip(rows, a_au, p_yr)):
            left = r["body"] in ("Venus", "Neptune")
            ax_k.annotate(r["body"], (x, y), xytext=(-6, 0) if left else (6, -1), textcoords="offset points",
                          ha="right" if left else "left", va="center", fontsize=7)
        ax_k.set_xscale("log")
        ax_k.set_yscale("log")
        ax_k.set_xlim(0.3, 40)
        ax_k.set_ylim(0.15, 300)
        ax_k.set_xticks([1, 10])
        ax_k.set_xticklabels(["1", "10"])
        ax_k.set_yticks([1, 10, 100])
        ax_k.set_yticklabels(["1", "10", "100"])
        ax_k.set_xlabel("orbit size a (AU)")
        ax_k.set_ylabel("period P (years)")
        ax_k.set_title(rf"Kepler's third law: $P \propto a^{{{k['fit']['slope']:.4f}}}$")

        for ax, letter in ((ax_e, "a"), (ax_k, "b")):
            ax.text(-0.2, 1.06, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")
        path = out / "report_figure.png"
        fig.savefig(path, bbox_inches="tight", pad_inches=0.03)
        report_figure.last_figure = fig
        plt.close(fig)
    return path
