# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import numpy as np
from recalibration import simulate, metrics, recovery_time


def test_no_shift_no_error():
    r = simulate(seeds=range(8), B=0.0, horizon=200)
    assert np.max(np.abs(r["mean_e"])) < 0.05


def test_reweight_recovers():
    m = metrics(simulate(seeds=range(16)))
    assert m["recovery_rate"] == 1.0 and m["final_err"] < 0.05


def test_fixed_weights_stuck():
    m = metrics(simulate(seeds=range(16), reweight=False))
    assert m["recovery_rate"] == 0.0 and m["final_err"] > 0.25


def test_common_mode_blocks():
    m = metrics(simulate(seeds=range(16), mode="common"))
    assert m["recovery_rate"] == 0.0 and m["final_err"] > 0.5


def test_corrupted_channel_downweighted():
    r = simulate(seeds=range(16))
    assert np.median(r["w0"][:, -1]) < 0.1


def test_recovery_time_helper():
    tr = np.array([1.0] * 10 + [0.01] * 50)
    assert recovery_time(tr, 0) == 10


def test_delay_harms():
    d0 = metrics(simulate(seeds=range(16)))
    d2 = metrics(simulate(seeds=range(16), delay=2))
    assert d2["peak"] > d0["peak"]


def test_imagery_helps():
    base = metrics(simulate(seeds=range(16)))
    imag = metrics(simulate(seeds=range(16), imagery=True))
    assert imag["recovery_time"] < base["recovery_time"]
