"""Write the summary shown on a GitHub Actions run page (Markdown)."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"
NAMES = {"euler": "Euler", "leapfrog": "Leapfrog", "rk4": "RK4", "yoshida4": "Yoshida 4"}


def table(name: str) -> list[dict]:
    with open(TABLES / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def website_line(outcome: str, url: str) -> str:
    if outcome == "success" and url:
        return f"**Website:** {url}  (it updates a minute after this run finishes)"
    if outcome in ("failure", "cancelled"):
        return ("**Website: not published yet.** GitHub Pages is switched off for this repository. "
                "Switch it on: **Settings → Pages → Build and deployment → Source: GitHub Actions**, "
                "then run this workflow again (Actions tab → *Run project and publish website* → *Run workflow*).")
    return "**Website:** only published from the main branch (not from pull requests or other branches)."


def main() -> int:
    outcome = sys.argv[1] if len(sys.argv) > 1 else ""
    url = sys.argv[2] if len(sys.argv) > 2 else ""
    print("## Planet Sim: this run\n")
    print(website_line(outcome, url) + "\n")

    if not (ROOT / "results" / "analysis.json").exists() or not TABLES.exists():
        print("The run stopped before the results were made. Open the step with the red cross above to see why.")
        return 0

    meta = json.loads((ROOT / "results" / "analysis.json").read_text(encoding="utf-8"))["meta"]
    fit = table("kepler_fit.csv")[0]
    periods = table("kepler_periods.csv")
    worst = max(periods, key=lambda r: abs(float(r["period_error_pct"])))
    inner = [r for r in periods if r["body"] in ("Mercury", "Venus", "Earth", "Mars")]
    inner_max = max(abs(float(r["period_error_pct"])) for r in inner) if inner else float("nan")
    energy = {r["integrator"]: float(r["max_rel_energy_error"]) for r in table("conservation_summary.csv")}
    orders = {r["integrator"]: r for r in table("convergence_orders.csv")}

    print("### Key results\n")
    print("| Finding | Value |\n|---|---|")
    print(f"| Data source, start date | {meta['source']}, {meta['epoch']} |")
    print(f"| Main run | {NAMES.get(meta['integrator'], meta['integrator'])}, {meta['dt_days']} day steps, {meta['years']:g} years |")
    print(f"| Kepler's third law: fitted slope (expected 1.5) | {float(fit['slope']):.4f} (R² = {float(fit['r2']):.8f}) |")
    print(f"| Orbital periods vs NASA, Mercury to Mars | within {inner_max:.3f} % |")
    print(f"| Largest period difference | {worst['body']}, {float(worst['period_error_pct']):+.2f} % |")
    shown = [k for k in ("yoshida4", "rk4", "leapfrog", "euler") if k in energy]
    print("| Energy error over 100 years | " + "; ".join(f"{NAMES[k]}: {energy[k]:.1e}" for k in shown) + " |")
    print("| Measured order of accuracy | " + ", ".join(
        f"{NAMES[k]}: {'saturated' if orders[k]['note'] else float(orders[k]['measured_order']):.2f}" if not orders[k]['note']
        else f"{NAMES[k]}: saturated" for k in shown if k in orders) + " |")
    print(f"| Settings fingerprint | `{meta['settings_hash']}` |")
    print("\n### Downloads\n")
    print("All tables and figures: the **results** file under *Artifacts* at the bottom of this page.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
