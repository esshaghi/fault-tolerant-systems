"""State-transition diagrams and standard plots for the CTMC examples."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
from matplotlib.patches import Circle, FancyArrowPatch

UP_FACE, UP_EDGE = "#e8f1ea", "#2f6b3a"
DOWN_FACE, DOWN_EDGE = "#f6e3e1", "#9b2d23"
ARROW = "#333333"
REPAIR = "#2b5d8a"
SERIES_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def draw_state_diagram(model, ax=None, radius=0.42, show_desc=True):
    """Draw the state-transition diagram of a `Model` (see ftsys.models)."""
    pos = {s.name: np.array(s.pos, float) for s in model.states}
    down = {s.name for s in model.states if not s.up}
    xs = [p[0] for p in pos.values()]

    if ax is None:
        width = 1.9 * (max(xs) - min(xs)) / 2 + 2.4
        _, ax = plt.subplots(figsize=(width, 2.7))

    circles = {}
    for s in model.states:
        face, edge = (UP_FACE, UP_EDGE) if s.up else (DOWN_FACE, DOWN_EDGE)
        circ = Circle(pos[s.name], radius, facecolor=face, edgecolor=edge, lw=1.6, zorder=3)
        ax.add_patch(circ)
        circles[s.name] = circ
        ax.text(*pos[s.name], s.name, ha="center", va="center", fontsize=14,
                fontweight="bold", color=edge, zorder=4)
        if show_desc:
            ax.text(pos[s.name][0], pos[s.name][1] - radius - 0.16, s.desc,
                    ha="center", va="top", fontsize=8.5, color="#555555", wrap=True)

    for e in model.edges:
        p1, p2 = pos[e.src], pos[e.dst]
        is_repair = e.src in down or (p2[0] < p1[0])
        color = REPAIR if is_repair else ARROW
        arr = FancyArrowPatch(p1, p2, patchA=circles[e.src], patchB=circles[e.dst],
                              connectionstyle=f"arc3,rad={-e.bend}",
                              arrowstyle="-|>,head_length=7,head_width=3.5",
                              color=color, lw=1.3, zorder=2)
        ax.add_patch(arr)
        # label at the apex of the quadratic curve, nudged outward
        d = p2 - p1
        normal = np.array([-d[1], d[0]])               # left normal (unnormalized)
        dist = np.linalg.norm(d)
        apex = (p1 + p2) / 2 + 0.5 * e.bend * normal
        nudge = normal / dist * (0.17 if e.bend >= 0 else -0.17) if e.bend else np.array([0, 0.17])
        ax.text(*(apex + nudge), f"${e.label}$", ha="center", va="center",
                fontsize=11.5, color=color, zorder=5,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))

    ax.set_aspect("equal")
    ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - 0.8, max(xs) + 0.8)
    ax.set_ylim(min(ys) - 1.35, max(ys) + 1.1)
    ax.axis("off")
    return ax


def plot_measure(model, t_max=None, values=None, ax=None, label=None, **plot_kw):
    """Plot R(t) (non-repairable) or A(t) (repairable) for a model."""
    values = values or {}
    chain = model.ctmc(**values)
    lam_v = model.subs(**values)[model.params[0].symbol]
    if t_max is None:
        t_max = 3.0 / lam_v if model.measure == "reliability" else 60.0
    tt = np.linspace(0, t_max, 400)
    y = chain.reliability(tt) if model.measure == "reliability" else chain.availability(tt)
    if ax is None:
        _, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(tt, y, lw=2, label=label or model.title.split(" - ")[0], **plot_kw)
    ax.set_xlabel("t (hours)")
    ax.set_ylabel("R(t)" if model.measure == "reliability" else "A(t)")
    ax.grid(alpha=0.3)
    return ax, tt, y


def plot_state_probs(model, t_max=None, values=None, ax=None):
    """Plot every state probability p_i(t)."""
    values = values or {}
    chain = model.ctmc(**values)
    lam_v = model.subs(**values)[model.params[0].symbol]
    if t_max is None:
        t_max = 3.0 / lam_v if model.measure == "reliability" else 60.0
    tt = np.linspace(0, t_max, 400)
    P = chain.transient(tt)
    if ax is None:
        _, ax = plt.subplots(figsize=(6.4, 3.6))
    for k, s in enumerate(model.states):
        ax.plot(tt, P[:, k], lw=1.8, ls="-" if s.up else "--", color=SERIES_COLORS[k % 8],
                label=f"$p_{{{s.name}}}(t)$")
    ax.set_xlabel("t (hours)")
    ax.set_ylabel("probability")
    ax.legend(fontsize=9, ncol=2)
    ax.grid(alpha=0.3)
    return ax
