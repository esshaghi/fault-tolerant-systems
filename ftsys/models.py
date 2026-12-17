"""
Course examples for the CTMC chapter.

Every model is written once, symbolically (SymPy), and everything else is
derived from that single definition: the symbolic generator matrix, the
numerical CTMC, the closed-form MTTF / steady-state availability, the
state-transition diagram, and the JSON used by the interactive web lab.

Strategies covered
------------------
basic   : Ex1  single repairable component
active  : Ex2  two-unit parallel (hot) redundancy, no repair
          Ex3  TMR (2-out-of-3), no repair
          Ex4  two-unit parallel with repair (one repair crew)
standby : Ex5  cold standby with imperfect switching (coverage c)
          Ex6  warm standby (dormant failure rate lambda_s)
          Ex7  cold standby with repair
mixed   : Ex8  two active units + one warm spare with coverage
          Ex9  TMR + one cold spare with repair (hybrid redundancy)
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import sympy as sp

from .ctmc import CTMC

# --------------------------------------------------------------- symbols
lam = sp.Symbol("lambda", positive=True)
mu = sp.Symbol("mu", positive=True)
c = sp.Symbol("c", positive=True)
lam_s = sp.Symbol("lambda_s", nonnegative=True)
t = sp.Symbol("t", nonnegative=True)


@dataclass
class Param:
    symbol: sp.Symbol
    key: str            # plain identifier, used in code and JSON
    default: float
    lo: float
    hi: float
    log: bool = False
    unit: str = ""
    desc: str = ""


@dataclass
class State:
    name: str
    pos: tuple
    desc: str
    up: bool = True


@dataclass
class Edge:
    src: str
    dst: str
    rate: sp.Expr
    bend: float = 0.0   # >0 curves to the left of the travel direction
    tex: str | None = None   # optional hand-written LaTeX label

    @property
    def label(self):
        return self.tex if self.tex else sp.latex(self.rate)


P_LAM = Param(lam, "lam", 1e-3, 1e-4, 1e-2, True, "1/h", "failure rate of an active unit")
P_MU = Param(mu, "mu", 0.1, 0.005, 1.0, True, "1/h", "repair rate (1/MTTR)")
P_C = Param(c, "c", 0.95, 0.5, 1.0, False, "", "coverage: P(successful detection and switch-over)")
P_LS = Param(lam_s, "lam_s", 2e-4, 0.0, 1e-3, False, "1/h", "failure rate of a dormant (standby) unit")


@dataclass
class Model:
    key: str
    title: str
    strategy: str                 # basic | active | standby | mixed
    states: list
    edges: list
    params: list
    measure: str                  # "reliability" or "availability"
    summary: str                  # one-line English description
    R_closed: sp.Expr | None = None   # hand-derived closed form of R(t), if neat
    A_closed: sp.Expr | None = None   # hand-derived closed form of A(t), if neat
    notes: list = field(default_factory=list)

    # ---------------------------------------------------------- structure
    @property
    def names(self):
        return [s.name for s in self.states]

    @property
    def up(self):
        return [s.name for s in self.states if s.up]

    @property
    def repairable(self):
        down = {s.name for s in self.states if not s.up}
        return any(e.src in down for e in self.edges)

    def Q_sym(self) -> sp.Matrix:
        n = len(self.states)
        idx = {s: k for k, s in enumerate(self.names)}
        Q = sp.zeros(n, n)
        for e in self.edges:
            Q[idx[e.src], idx[e.dst]] += e.rate
        for i in range(n):
            Q[i, i] = -sum(Q[i, j] for j in range(n) if j != i)
        return Q.applyfunc(sp.factor)

    def defaults(self):
        return {p.key: p.default for p in self.params}

    def subs(self, **values):
        vals = self.defaults()
        vals.update(values)
        return {p.symbol: vals[p.key] for p in self.params}

    def ctmc(self, **values) -> CTMC:
        Q = np.array(self.Q_sym().subs(self.subs(**values)).evalf(), dtype=float)
        return CTMC(self.names, Q, up=self.up, name=self.title)

    # ------------------------------------------------------ closed forms
    def mttf_sym(self) -> sp.Expr:
        U = [k for k, s in enumerate(self.states) if s.up]
        Q = self.Q_sym()
        N = (-Q.extract(U, U)).inv()
        p0 = sp.Matrix([[1 if k == 0 else 0 for k in range(len(U))]])
        return sp.factor(sp.simplify((p0 * N * sp.ones(len(U), 1))[0]))

    def Ass_sym(self) -> sp.Expr | None:
        if not self.repairable:
            return None
        Q = self.Q_sym()
        n = Q.shape[0]
        pis = sp.symbols(f"pi0:{n}")
        eqs = list(sp.Matrix([pis]) * Q)[:-1] + [sum(pis) - 1]
        sol = sp.solve(eqs, pis, dict=True)[0]
        A = sum(sol[pis[k]] for k, s in enumerate(self.states) if s.up)
        return sp.factor(sp.simplify(A))

    def latex_Q(self) -> str:
        """Generator matrix in LaTeX, using the hand-written edge labels."""
        n = len(self.states)
        idx = {s: k for k, s in enumerate(self.names)}
        cells = [["0"] * n for _ in range(n)]
        out = [sp.Integer(0)] * n
        for e in self.edges:
            i, j = idx[e.src], idx[e.dst]
            cells[i][j] = e.label
            out[i] += e.rate
        for i in range(n):
            tot = sp.factor(out[i])
            if tot == 0:
                continue
            tex = sp.latex(tot)
            cells[i][i] = rf"-\left({tex}\right)" if isinstance(tot, sp.Add) else f"-{tex}"
        body = r" \\ ".join(" & ".join(r) for r in cells)
        return r"\begin{bmatrix} " + body + r" \end{bmatrix}"

    # ------------------------------------------------------------- export
    def to_json(self) -> dict:
        from sympy.printing.jscode import jscode

        def js(expr):
            code = jscode(expr)
            for p in sorted(self.params, key=lambda q: -len(str(q.symbol))):
                code = code.replace(str(p.symbol), p.key)
            return code

        mttf = self.mttf_sym()
        Ass = self.Ass_sym()
        return {
            "key": self.key,
            "title": self.title,
            "strategy": self.strategy,
            "measure": self.measure,
            "summary": self.summary,
            "repairable": self.repairable,
            "states": [{"name": s.name, "x": s.pos[0], "y": s.pos[1],
                        "desc": s.desc, "up": s.up} for s in self.states],
            "edges": [{"src": e.src, "dst": e.dst, "tex": e.label,
                       "js": js(e.rate), "bend": e.bend} for e in self.edges],
            "params": [{"key": p.key, "tex": sp.latex(p.symbol), "default": p.default,
                        "lo": p.lo, "hi": p.hi, "log": p.log, "unit": p.unit,
                        "desc": p.desc} for p in self.params],
            "Qtex": self.latex_Q(),
            "mttf_tex": sp.latex(mttf),
            "Ass_tex": sp.latex(Ass) if Ass is not None else None,
            "R_tex": sp.latex(self.R_closed) if self.R_closed is not None else None,
            "A_tex": sp.latex(self.A_closed) if self.A_closed is not None else None,
            "notes": self.notes,
        }


# ======================================================================
# Example models
# ======================================================================
E = sp.exp


def ex1_single_repairable():
    return Model(
        key="ex1", title="Ex1 - Single repairable component", strategy="basic",
        states=[State("1", (0, 0), "up"), State("0", (2, 0), "down", up=False)],
        edges=[Edge("1", "0", lam, 0.35), Edge("0", "1", mu, 0.35)],
        params=[P_LAM, P_MU], measure="availability",
        summary="One component that fails with rate lambda and is repaired with rate mu.",
        A_closed=mu / (lam + mu) + lam / (lam + mu) * E(-(lam + mu) * t),
        R_closed=E(-lam * t),
    )


def ex2_parallel_active():
    return Model(
        key="ex2", title="Ex2 - Two-unit active (hot) parallel, no repair", strategy="active",
        states=[State("2", (0, 0), "both up"), State("1", (2, 0), "one up"),
                State("0", (4, 0), "both failed", up=False)],
        edges=[Edge("2", "1", 2 * lam), Edge("1", "0", lam)],
        params=[P_LAM], measure="reliability",
        summary="Two identical units run together; the system works while at least one works.",
        R_closed=2 * E(-lam * t) - E(-2 * lam * t),
    )


def ex3_tmr():
    return Model(
        key="ex3", title="Ex3 - TMR (2-out-of-3 voting), no repair", strategy="active",
        states=[State("3", (0, 0), "all 3 up"), State("2", (2, 0), "2 up, voter masks fault"),
                State("F", (4, 0), "<=1 up: system failed", up=False)],
        edges=[Edge("3", "2", 3 * lam), Edge("2", "F", 2 * lam)],
        params=[P_LAM], measure="reliability",
        summary="Three active modules and a perfect majority voter; two good modules are needed.",
        R_closed=3 * E(-2 * lam * t) - 2 * E(-3 * lam * t),
        notes=["R_TMR > R_simplex only while t < ln(2)/lambda."],
    )


def _two_root_R(a, b):
    """R(t) for a 2-up-state chain whose survival polynomial is s^2 + a s + b."""
    d = sp.sqrt(a ** 2 - 4 * b)
    s1, s2 = (-a + d) / 2, (-a - d) / 2
    return (s1 * E(s2 * t) - s2 * E(s1 * t)) / (s1 - s2)


def ex4_parallel_repair():
    return Model(
        key="ex4", title="Ex4 - Two-unit active parallel with repair", strategy="active",
        states=[State("2", (0, 0), "both up"), State("1", (2, 0), "one up, one in repair"),
                State("0", (4, 0), "both failed", up=False)],
        edges=[Edge("2", "1", 2 * lam, 0.3), Edge("1", "0", lam, 0.3),
               Edge("1", "2", mu, 0.3), Edge("0", "1", mu, 0.3)],
        params=[P_LAM, P_MU], measure="availability",
        summary="Hot parallel pair with a single repair crew (one unit repaired at a time).",
        R_closed=_two_root_R(3 * lam + mu, 2 * lam ** 2),
    )


def ex5_cold_standby_coverage():
    return Model(
        key="ex5", title="Ex5 - Cold standby with imperfect switching", strategy="standby",
        states=[State("2", (0, 0), "primary on, spare cold"),
                State("1", (2, 0), "spare switched in"),
                State("F", (4, 0), "system failed", up=False)],
        edges=[Edge("2", "1", c * lam), Edge("1", "F", lam),
               Edge("2", "F", (1 - c) * lam, 0.45, r"(1-c)\lambda")],
        params=[P_LAM, P_C], measure="reliability",
        summary="Spare is unpowered (cannot fail); switch-over succeeds with probability c.",
        R_closed=E(-lam * t) * (1 + c * lam * t),
        notes=["c = 1 gives the ideal cold standby: R = e^{-lt}(1 + lt), MTTF = 2/l."],
    )


def ex6_warm_standby():
    return Model(
        key="ex6", title="Ex6 - Warm standby", strategy="standby",
        states=[State("2", (0, 0), "primary on, spare warm"),
                State("1", (2, 0), "one unit left"),
                State("0", (4, 0), "both failed", up=False)],
        edges=[Edge("2", "1", lam + lam_s), Edge("1", "0", lam)],
        params=[P_LAM, P_LS], measure="reliability",
        summary="The spare is partly powered and fails with a lower rate lambda_s while waiting.",
        R_closed=E(-lam * t) + lam / lam_s * (E(-lam * t) - E(-(lam + lam_s) * t)),
        notes=["lambda_s = 0 -> cold standby;  lambda_s = lambda -> hot (active) parallel."],
    )


def ex7_cold_standby_repair():
    return Model(
        key="ex7", title="Ex7 - Cold standby with repair", strategy="standby",
        states=[State("2", (0, 0), "one on, one cold spare"),
                State("1", (2, 0), "one on, one in repair"),
                State("0", (4, 0), "both failed", up=False)],
        edges=[Edge("2", "1", lam, 0.3), Edge("1", "0", lam, 0.3),
               Edge("1", "2", mu, 0.3), Edge("0", "1", mu, 0.3)],
        params=[P_LAM, P_MU], measure="availability",
        summary="Perfect-switch cold standby pair with a single repair crew.",
        R_closed=_two_root_R(2 * lam + mu, lam ** 2),
    )


def ex8_hybrid_warm_spare():
    return Model(
        key="ex8", title="Ex8 - Mixed: 2 active + 1 warm spare (coverage c)", strategy="mixed",
        states=[State("S3", (0, 0), "2 active + spare"),
                State("S2", (2, 0), "2 active, no spare"),
                State("S1", (4, 0), "1 active"),
                State("F", (6, 0), "system failed", up=False)],
        edges=[Edge("S3", "S2", 2 * c * lam + lam_s, 0.0, r"2c\lambda+\lambda_s"),
               Edge("S3", "S1", 2 * (1 - c) * lam, 0.45, r"2(1-c)\lambda"),
               Edge("S2", "S1", 2 * lam), Edge("S1", "F", lam)],
        params=[P_LAM, P_LS, P_C], measure="reliability",
        summary="Active parallel pair backed by a warm spare; an uncovered switch-over loses the spare.",
        notes=["With c = 1 and lambda_s = 0: MTTF = 1/(2l) + 1/(2l) + 1/l = 2/l."],
    )


def ex9_hybrid_tmr_repair():
    return Model(
        key="ex9", title="Ex9 - Mixed: TMR + 1 cold spare with repair", strategy="mixed",
        states=[State("S4", (0, 0), "3 active + cold spare"),
                State("S3", (2, 0), "3 active, no spare"),
                State("S2", (4, 0), "2 active (still voting)"),
                State("F", (6, 0), "fewer than 2: down", up=False)],
        edges=[Edge("S4", "S3", 3 * lam, 0.3), Edge("S3", "S2", 3 * lam, 0.3),
               Edge("S2", "F", 2 * lam, 0.3),
               Edge("S3", "S4", mu, 0.3), Edge("S2", "S3", mu, 0.3), Edge("F", "S2", mu, 0.3)],
        params=[P_LAM, P_MU], measure="availability",
        summary="Hybrid redundancy: a 2-of-3 voter whose failed modules are replaced by a cold spare, one repair crew.",
    )


ALL_MODELS = [ex1_single_repairable, ex2_parallel_active, ex3_tmr, ex4_parallel_repair,
              ex5_cold_standby_coverage, ex6_warm_standby, ex7_cold_standby_repair,
              ex8_hybrid_warm_spare, ex9_hybrid_tmr_repair]


def get_models():
    return {f().key: f() for f in ALL_MODELS}
