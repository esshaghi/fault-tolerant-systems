"""Check every numerical result against its closed-form solution.

    python -m pytest -q
"""
import pathlib
import sys

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from ftsys import CTMC, get_models  # noqa: E402
from ftsys.models import t  # noqa: E402

MODELS = get_models()
TT = np.linspace(0, 3000, 13)


@pytest.mark.parametrize("key", MODELS)
def test_generator_rows_sum_to_zero(key):
    Q = MODELS[key].ctmc().Q
    assert np.allclose(Q.sum(axis=1), 0)


@pytest.mark.parametrize("key", MODELS)
def test_mttf_numeric_equals_symbolic(key):
    m = MODELS[key]
    assert np.isclose(m.ctmc().mttf(), float(m.mttf_sym().subs(m.subs())), rtol=1e-9)


@pytest.mark.parametrize("key", [k for k, m in MODELS.items() if m.repairable])
def test_availability_numeric_equals_symbolic(key):
    m = MODELS[key]
    assert np.isclose(m.ctmc().steady_state_availability(),
                      float(m.Ass_sym().subs(m.subs())), rtol=1e-12)


@pytest.mark.parametrize("key", [k for k, m in MODELS.items() if m.R_closed is not None])
def test_reliability_closed_form(key):
    m = MODELS[key]
    f = m.R_closed.subs(m.subs())
    exact = np.array([float(f.subs(t, x)) for x in TT])
    assert np.allclose(m.ctmc().reliability(TT), exact, atol=1e-12)


def test_textbook_values():
    lam = 1e-3
    assert np.isclose(MODELS["ex2"].ctmc(lam=lam).mttf(), 1.5 / lam)
    assert np.isclose(MODELS["ex3"].ctmc(lam=lam).mttf(), 5 / (6 * lam))
    assert np.isclose(MODELS["ex5"].ctmc(lam=lam, c=1.0).mttf(), 2 / lam)
    # warm standby spans cold (lam_s = 0) ... hot (lam_s = lam)
    assert np.isclose(MODELS["ex6"].ctmc(lam=lam, lam_s=0.0).mttf(), 2 / lam)
    assert np.isclose(MODELS["ex6"].ctmc(lam=lam, lam_s=lam).mttf(), 1.5 / lam)


def test_from_rates():
    ch = CTMC.from_rates(["up", "down"], {("up", "down"): 0.01, ("down", "up"): 1.0}, up=["up"])
    assert np.isclose(ch.steady_state_availability(), 1 / 1.01)
