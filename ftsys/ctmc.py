"""
Core numerical tools for Continuous-Time Markov Chains (CTMC).

A CTMC is defined by its infinitesimal generator (transition-rate) matrix Q:
    q_ij >= 0          for i != j   (rate of moving from state i to state j)
    q_ii = -sum_{j!=i} q_ij         (every row sums to zero)

Row-vector convention is used throughout:
    dp(t)/dt = p(t) Q,      p(t) = p(0) expm(Q t)
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import expm


class CTMC:
    """A finite-state continuous-time Markov chain.

    Parameters
    ----------
    states : list of str
        State names, in the order used by Q.
    Q : (n, n) array_like
        Generator matrix (rows sum to zero).
    p0 : array_like, optional
        Initial distribution. Defaults to starting in the first state.
    up : list of str, optional
        States in which the *system* is operational. Defaults to every
        non-absorbing state.
    """

    def __init__(self, states, Q, p0=None, up=None, name: str = ""):
        self.states = list(states)
        self.Q = np.asarray(Q, dtype=float)
        self.name = name
        n = len(self.states)
        if self.Q.shape != (n, n):
            raise ValueError(f"Q must be {n}x{n}, got {self.Q.shape}")
        self._validate()

        if p0 is None:
            p0 = np.zeros(n)
            p0[0] = 1.0
        self.p0 = np.asarray(p0, dtype=float)
        if not np.isclose(self.p0.sum(), 1.0):
            raise ValueError("p0 must sum to 1")

        if up is None:
            up = [s for s, row in zip(self.states, self.Q) if not np.allclose(row, 0)]
        self.up = list(up)
        self.down = [s for s in self.states if s not in self.up]

    # ------------------------------------------------------------------ build
    @classmethod
    def from_rates(cls, states, rates: dict, **kw) -> "CTMC":
        """Build a CTMC from a dict {(from_state, to_state): rate}."""
        idx = {s: k for k, s in enumerate(states)}
        n = len(states)
        Q = np.zeros((n, n))
        for (a, b), r in rates.items():
            if a == b:
                raise ValueError("Self-transitions are not allowed in a CTMC")
            Q[idx[a], idx[b]] += r
        np.fill_diagonal(Q, -Q.sum(axis=1))
        return cls(states, Q, **kw)

    def _validate(self):
        off = self.Q - np.diag(np.diag(self.Q))
        if (off < -1e-12).any():
            raise ValueError("Off-diagonal rates must be non-negative")
        if not np.allclose(self.Q.sum(axis=1), 0, atol=1e-9):
            raise ValueError("Each row of Q must sum to zero")

    def _idx(self, names):
        return [self.states.index(s) for s in names]

    # -------------------------------------------------------------- transient
    def transient(self, t) -> np.ndarray:
        """State probabilities p(t) for each time in t. Shape (len(t), n)."""
        t = np.atleast_1d(np.asarray(t, dtype=float))
        # Uniform grid -> reuse one matrix exponential (fast and exact).
        if len(t) > 2 and np.allclose(np.diff(t), t[1] - t[0]) and np.isclose(t[0], 0):
            step = expm(self.Q * (t[1] - t[0]))
            out = np.empty((len(t), len(self.states)))
            p = self.p0.copy()
            for k in range(len(t)):
                out[k] = p
                p = p @ step
            return out
        return np.array([self.p0 @ expm(self.Q * tk) for tk in t])

    def prob_up(self, t) -> np.ndarray:
        """P(system is in an up state at time t).

        Equals R(t) if down states are absorbing (no repair),
        and the point availability A(t) if the system is repairable.
        """
        return self.transient(t)[:, self._idx(self.up)].sum(axis=1)

    def reliability(self, t) -> np.ndarray:
        """R(t): probability of no system failure in [0, t].

        Down states are made absorbing, so this is correct even for
        repairable systems (it gives the time to *first* failure).
        """
        return self.absorbing_version().prob_up(t)

    def availability(self, t) -> np.ndarray:
        """Point availability A(t) (repair allowed)."""
        return self.prob_up(t)

    def absorbing_version(self) -> "CTMC":
        """Copy of the chain with all down states made absorbing."""
        Q = self.Q.copy()
        for k in self._idx(self.down):
            Q[k, :] = 0.0
        return CTMC(self.states, Q, self.p0, self.up, self.name + " (absorbing)")

    # ------------------------------------------------------------ long run
    def steady_state(self) -> np.ndarray:
        """Stationary distribution pi with pi Q = 0, sum(pi) = 1."""
        n = len(self.states)
        A = np.vstack([self.Q.T, np.ones(n)])
        b = np.zeros(n + 1)
        b[-1] = 1.0
        pi, *_ = np.linalg.lstsq(A, b, rcond=None)
        return pi

    def steady_state_availability(self) -> float:
        return float(self.steady_state()[self._idx(self.up)].sum())

    def failure_frequency(self) -> float:
        """Long-run frequency of system failures (transitions up -> down)."""
        pi = self.steady_state()
        U, D = self._idx(self.up), self._idx(self.down)
        return float(sum(pi[i] * self.Q[i, j] for i in U for j in D))

    def mut_mdt(self):
        """Mean up time and mean down time in steady state."""
        A = self.steady_state_availability()
        f = self.failure_frequency()
        if f == 0:
            return np.inf, 0.0
        return A / f, (1 - A) / f

    # ---------------------------------------------------------------- MTTF
    def fundamental_matrix(self) -> np.ndarray:
        """N = (-Q_UU)^{-1}; N[i, j] = expected time spent in up state j
        before system failure, starting from up state i."""
        U = self._idx(self.up)
        return np.linalg.inv(-self.Q[np.ix_(U, U)])

    def mttf(self) -> float:
        """Mean time to (first) system failure."""
        U = self._idx(self.up)
        return float(self.p0[U] @ self.fundamental_matrix() @ np.ones(len(U)))

    # ------------------------------------------------------------- display
    def Q_table(self, digits: int = 6) -> str:
        w = max(10, digits + 6)
        head = " " * 8 + "".join(f"{s:>{w}}" for s in self.states)
        rows = [head]
        for s, row in zip(self.states, self.Q):
            rows.append(f"{s:>8}" + "".join(f"{v:>{w}.{digits}g}" for v in row))
        return "\n".join(rows)

    def summary(self) -> str:
        lines = [f"CTMC: {self.name}", f"States: {self.states}",
                 f"Up states: {self.up}", "Q =", self.Q_table()]
        if self.down:
            lines.append(f"MTTF = {self.mttf():.6g}")
        if not any(np.allclose(self.Q[k], 0) for k in range(len(self.states))):
            A = self.steady_state_availability()
            mut, mdt = self.mut_mdt()
            lines += [f"Steady-state availability = {A:.8f}",
                      f"MUT = {mut:.6g},  MDT = {mdt:.6g}"]
        return "\n".join(lines)

    def __repr__(self):
        return f"CTMC(name={self.name!r}, states={self.states})"
