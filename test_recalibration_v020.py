# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import numpy as np
from recalibration import (simulate_v2, metrics, fit_tau_asymptote,
                           plateau_fixed_point)


def test_sign_symmetry_sigma0_exact():
    rp = simulate_v2(seeds=range(8), B=1.0, sigma=0.0)
    rm = simulate_v2(seeds=range(8), B=-1.0, sigma=0.0)
    assert np.max(np.abs(rp["mean_e"] + rm["mean_e"])) == 0.0


def test_permutation_symmetry():
    peaks = [metrics(simulate_v2(seeds=range(16), corrupt_channel=ch))["peak"]
             for ch in range(3)]
    assert max(peaks) / min(peaks) < 1.18


def test_tau_law():
    r = simulate_v2(seeds=range(16), eta=0.05)
    tau, r2, plateau = fit_tau_asymptote(np.median(r["mean_e"], axis=0), 50)
    assert r2 > 0.95 and 0.7 <= tau * 0.05 <= 1.2 and plateau > 0.01


def test_context_dual_savings():
    dual = simulate_v2(seeds=range(16), context_dual=True, reexposure=True,
                       horizon=1000)
    d1, d2 = metrics(dual, 50, 400), metrics(dual, 550, 1000)
    assert d2["peak"] < 0.7 * d1["peak"]
    assert d2["recovery_time"] < 0.7 * d1["recovery_time"]


def test_single_set_no_savings():
    single = simulate_v2(seeds=range(16), reexposure=True, horizon=1000)
    c1, c2 = metrics(single, 50, 400), metrics(single, 550, 1000)
    assert c2["peak"] >= 0.7 * c1["peak"]


def test_anchor_proportional():
    for f in (0.25, 0.50, 0.75):
        m = metrics(simulate_v2(seeds=range(16), mode="common",
                                anchor_floor=f))
        assert abs(m["final_err"] - (1 - f)) < 0.10


def test_reweighted_anchor_punished():
    m = metrics(simulate_v2(seeds=range(16), mode="common",
                            anchor_reweighted=True))
    assert m["final_err"] > 0.9


def test_B_threshold_fixed_point():
    for B in (0.3, 0.6, 1.0, 1.5):
        m = metrics(simulate_v2(seeds=range(16), B=B))
        _, pred = plateau_fixed_point(B)
        assert abs(m["final_err"] - pred) < 0.02
