"""Regenerate every figure in 01-CTMC/figures.

    python scripts/generate_figures.py
"""
import pathlib
import sys

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ftsys.diagram import draw_state_diagram, plot_state_probs  # noqa: E402
from ftsys.models import get_models  # noqa: E402

OUT = ROOT / "01-CTMC" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#888888", "axes.labelcolor": "#333333",
    "xtick.color": "#555555", "ytick.color": "#555555",
    "grid.color": "#dddddd", "axes.prop_cycle": matplotlib.cycler(color=SERIES),
})
DPI = 150


def save(fig, name):
    fig.savefig(OUT / name, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


models = get_models()

for key, m in models.items():
    # 1) state-transition diagram
    ax = draw_state_diagram(m)
    save(ax.figure, f"{key}_diagram.png")

    chain = m.ctmc()
    lam_v = m.defaults()["lam"]

    if m.measure == "reliability":
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6))
        tt = np.linspace(0, 3 / lam_v, 400)
        a1.plot(tt, chain.reliability(tt), lw=2, color=SERIES[0], label="system")
        a1.plot(tt, np.exp(-lam_v * tt), lw=1.5, ls="--", color="#888888", label="single unit")
        a1.set_xlabel("t (hours)"); a1.set_ylabel("R(t)"); a1.grid(alpha=0.6)
        a1.axhline(0, lw=0)
        a1.legend(frameon=False)
        a1.set_title(f"Reliability  (MTTF = {chain.mttf():,.0f} h)", fontsize=10, loc="left")
        plot_state_probs(m, ax=a2)
        a2.set_title("State probabilities", fontsize=10, loc="left")
    else:
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6))
        tt = np.linspace(0, 100, 400)
        a1.plot(tt, chain.availability(tt), lw=2, color=SERIES[0], label="A(t)")
        A_ss = chain.steady_state_availability()
        a1.axhline(A_ss, ls="--", lw=1.2, color="#888888", label=f"A_ss = {A_ss:.6f}")
        a1.set_xlabel("t (hours)"); a1.set_ylabel("A(t)"); a1.grid(alpha=0.6)
        a1.legend(frameon=False)
        a1.set_title("Point availability", fontsize=10, loc="left")
        tr = np.linspace(0, 3 * chain.mttf(), 400)
        a2.plot(tr, chain.reliability(tr), lw=2, color=SERIES[1])
        a2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x/1000:g}k"))
        a2.set_xlabel("t (hours)"); a2.set_ylabel("R(t)"); a2.grid(alpha=0.6)
        a2.set_title(f"Reliability, time to first failure (MTTF = {chain.mttf():,.0f} h)",
                     fontsize=10, loc="left")
    fig.tight_layout()
    save(fig, f"{key}_curves.png")

# 2) strategy comparison at the same unit failure rate
lam_v = 1e-3
tt = np.linspace(0, 3000, 500)
curves = [
    ("Simplex (1 unit)", np.exp(-lam_v * tt), 1 / lam_v),
]
for key, label, vals in [
    ("ex3", "TMR, 3 units", {}),
    ("ex2", "Hot parallel, 2 units", {}),
    ("ex6", "Warm standby, 2 units, λs = 0.2λ", {"lam_s": 2e-4}),
    ("ex5", "Cold standby, 2 units, c = 0.95", {"c": 0.95}),
    ("ex5", "Cold standby, 2 units, c = 1", {"c": 1.0}),
    ("ex8", "2 active + warm spare, 3 units", {"lam_s": 2e-4, "c": 0.95}),
]:
    ch = models[key].ctmc(lam=lam_v, **vals)
    curves.append((label, ch.reliability(tt), ch.mttf()))

fig, ax = plt.subplots(figsize=(7.6, 4.4))
for k, (label, y, _) in enumerate(curves):
    ax.plot(tt, y, lw=2, color=SERIES[k] if k else "#888888", ls="-" if k else "--", label=label)
ax.set_xlabel("t (hours)"); ax.set_ylabel("R(t)"); ax.grid(alpha=0.6)
ax.set_ylim(0, 1.02); ax.set_xlim(0, 3000)
ax.legend(frameon=False, fontsize=9)
ax.set_title("λ = 10⁻³ per hour for every active unit", fontsize=10, loc="left")
fig.tight_layout()
save(fig, "compare_reliability.png")

fig, ax = plt.subplots(figsize=(7.6, 3.8))
labels = [c[0] for c in curves][::-1]
vals = [c[2] for c in curves][::-1]
bars = ax.barh(labels, vals, color=["#888888" if l.startswith("Simplex") else SERIES[len(curves) - 1 - i]
                                    for i, l in enumerate(labels)], height=0.6)
for b, v in zip(bars, vals):
    ax.text(v + 25, b.get_y() + b.get_height() / 2, f"{v:,.0f} h", va="center", fontsize=9, color="#333333")
ax.set_xlabel("MTTF (hours)"); ax.set_xlim(0, max(vals) * 1.15); ax.set_axisbelow(True)
ax.grid(axis="x", alpha=0.6)
fig.tight_layout()
save(fig, "compare_mttf.png")
