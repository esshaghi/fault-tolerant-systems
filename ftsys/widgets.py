"""ipywidgets front-ends used in the course notebooks.

    from ftsys.widgets import explore, compare_strategies, custom_ctmc
    explore("ex4")
"""
from __future__ import annotations

import ipywidgets as W
import matplotlib.pyplot as plt
import numpy as np
from IPython.display import Markdown, display

from .ctmc import CTMC
from .diagram import SERIES_COLORS, draw_state_diagram
from .models import get_models

MODELS = get_models()


def _slider(p):
    desc = f"{p.key} [{p.unit}]" if p.unit else p.key
    style = {"description_width": "90px"}
    layout = W.Layout(width="420px")
    if p.log:
        return W.FloatLogSlider(value=p.default, base=10, min=np.log10(p.lo), max=np.log10(p.hi),
                                step=0.02, description=desc, readout_format=".2e",
                                style=style, layout=layout, continuous_update=False)
    return W.FloatSlider(value=p.default, min=p.lo, max=p.hi, step=(p.hi - p.lo) / 200,
                         description=desc, readout_format=".4g", style=style, layout=layout,
                         continuous_update=False)


def _metrics_md(model, chain):
    rows = ["| Measure | Value |", "|---|---:|", f"| MTTF | {chain.mttf():,.2f} h |"]
    if model.repairable:
        A = chain.steady_state_availability()
        mut, mdt = chain.mut_mdt()
        rows += [f"| Steady-state availability | {A:.8f} |",
                 f"| MUT / MDT | {mut:,.1f} h / {mdt:,.2f} h |",
                 f"| Downtime per year | {(1 - A) * 8760:,.3f} h |"]
    return "\n".join(rows)


def explore(key: str):
    """Interactive panel for one course example: sliders -> diagram, Q, curves, metrics."""
    m = MODELS[key]
    sliders = {p.key: _slider(p) for p in m.params}
    default_tmax = 3000.0 if m.measure == "reliability" else 100.0
    tmax = W.FloatText(value=default_tmax, description="t_max [h]",
                       style={"description_width": "90px"}, layout=W.Layout(width="220px"))

    def update(t_max, **vals):
        chain = m.ctmc(**vals)
        display(Markdown(f"**{m.title}** — {m.summary}"))
        fig = plt.figure(figsize=(12, 6.4))
        gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.15])
        draw_state_diagram(m, ax=fig.add_subplot(gs[0, :]))
        tt = np.linspace(0, max(t_max, 1e-9), 400)
        ax1 = fig.add_subplot(gs[1, 0])
        if m.measure == "reliability":
            ax1.plot(tt, chain.reliability(tt), lw=2, color=SERIES_COLORS[0], label="system R(t)")
            ax1.plot(tt, np.exp(-vals["lam"] * tt), "--", color="#888888", label="single unit")
            ax1.set_ylabel("R(t)")
        else:
            ax1.plot(tt, chain.availability(tt), lw=2, color=SERIES_COLORS[0], label="A(t)")
            ax1.axhline(chain.steady_state_availability(), ls="--", color="#888888", label="A_ss")
            ax1.set_ylabel("A(t)")
        ax1.set_xlabel("t (hours)"); ax1.grid(alpha=0.3); ax1.legend(frameon=False)
        ax2 = fig.add_subplot(gs[1, 1])
        P = chain.transient(tt)
        for k, s in enumerate(m.states):
            ax2.plot(tt, P[:, k], lw=1.6, ls="-" if s.up else "--",
                     color=SERIES_COLORS[k % len(SERIES_COLORS)], label=f"p_{s.name}(t)")
        ax2.set_xlabel("t (hours)"); ax2.set_ylabel("probability"); ax2.grid(alpha=0.3)
        ax2.legend(frameon=False, fontsize=8, ncol=2)
        fig.tight_layout()
        plt.show()
        print("Numerical generator matrix Q (rows/cols in state order):")
        print(chain.Q_table(digits=4))
        display(Markdown(_metrics_md(m, chain)))

    out = W.interactive_output(update, {"t_max": tmax, **sliders})
    display(W.VBox([W.HBox([W.VBox(list(sliders.values())), tmax]), out]))


def compare_strategies():
    """Reliability of the non-repairable strategies under one set of parameters."""
    lam_w = W.FloatLogSlider(value=1e-3, base=10, min=-4, max=-2, step=0.02, description="lam [1/h]",
                             readout_format=".2e", continuous_update=False)
    c_w = W.FloatSlider(value=0.95, min=0.5, max=1.0, step=0.005, description="c",
                        continuous_update=False)
    r_w = W.FloatSlider(value=0.2, min=0.0, max=1.0, step=0.01, description="lam_s / lam",
                        continuous_update=False)

    def update(lam, c, ratio):
        ls = ratio * lam
        tt = np.linspace(0, 3 / lam, 400)
        cases = [
            ("Simplex", None),
            ("TMR, 3 units", MODELS["ex3"].ctmc(lam=lam)),
            ("Hot parallel, 2 units", MODELS["ex2"].ctmc(lam=lam)),
            ("Warm standby, 2 units", MODELS["ex6"].ctmc(lam=lam, lam_s=ls)),
            ("Cold standby, 2 units", MODELS["ex5"].ctmc(lam=lam, c=c)),
            ("2 active + warm spare", MODELS["ex8"].ctmc(lam=lam, lam_s=ls, c=c)),
        ]
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={"width_ratios": [1.5, 1]})
        names, mttfs = [], []
        for k, (name, ch) in enumerate(cases):
            if ch is None:
                y, mt, col, ls_ = np.exp(-lam * tt), 1 / lam, "#888888", "--"
            else:
                y, mt, col, ls_ = ch.reliability(tt), ch.mttf(), SERIES_COLORS[k], "-"
            a1.plot(tt, y, lw=2, color=col, ls=ls_, label=name)
            names.append(name); mttfs.append(mt)
        a1.set_xlabel("t (hours)"); a1.set_ylabel("R(t)"); a1.grid(alpha=0.3)
        a1.legend(frameon=False, fontsize=8)
        cols = ["#888888"] + SERIES_COLORS[1:len(cases)]
        a2.barh(names[::-1], mttfs[::-1], color=cols[::-1], height=0.6)
        for i, v in enumerate(mttfs[::-1]):
            a2.text(v, i, f" {v:,.0f} h", va="center", fontsize=8)
        a2.set_xlabel("MTTF (hours)"); a2.set_xlim(0, max(mttfs) * 1.3); a2.set_axisbelow(True)
        a2.grid(axis="x", alpha=0.3)
        fig.tight_layout()
        plt.show()

    out = W.interactive_output(update, {"lam": lam_w, "c": c_w, "ratio": r_w})
    display(W.VBox([W.HBox([lam_w, c_w, r_w]), out]))


def custom_ctmc():
    """Type any generator matrix and get R(t)/A(t), steady state and MTTF."""
    q_w = W.Textarea(value="-0.002, 0.002, 0\n0.1, -0.101, 0.001\n0, 0.1, -0.1",
                     description="Q rows", layout=W.Layout(width="420px", height="110px"))
    up_w = W.Text(value="0, 1", description="up states")
    t_w = W.FloatText(value=200.0, description="t_max [h]")
    btn = W.Button(description="Solve", button_style="primary")
    out = W.Output()

    def solve(_=None):
        out.clear_output()
        with out:
            try:
                Q = np.array([[float(x) for x in row.replace(";", ",").split(",")]
                              for row in q_w.value.strip().splitlines() if row.strip()])
                n = Q.shape[0]
                names = [str(k) for k in range(n)]
                up = [s.strip() for s in up_w.value.split(",") if s.strip()]
                ch = CTMC(names, Q, up=up, name="custom")
            except Exception as err:  # noqa: BLE001
                print("Error:", err)
                return
            print(ch.summary())
            tt = np.linspace(0, t_w.value, 400)
            fig, ax = plt.subplots(figsize=(7, 3.4))
            P = ch.transient(tt)
            for k in range(n):
                ax.plot(tt, P[:, k], color=SERIES_COLORS[k % len(SERIES_COLORS)], label=f"p_{k}(t)")
            ax.plot(tt, ch.prob_up(tt), "k--", lw=1.5, label="P(up)")
            ax.set_xlabel("t (hours)"); ax.grid(alpha=0.3); ax.legend(frameon=False, fontsize=8)
            plt.show()

    btn.on_click(solve)
    display(W.VBox([q_w, W.HBox([up_w, t_w, btn]), out]))
    solve()
