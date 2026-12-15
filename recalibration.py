# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Sensorimotor recalibration membrane: sensory reweighting after a shift.

Classical toy only; metaphor, no neuroscience claim. See prereg_v0.1.0.md.
"""
import numpy as np


def simulate(seeds=range(64), N=64, alpha=0.6, sigma=0.10, eta=0.05, beta=3.0,
             B=1.0, delay=0, horizon=600, shift_t=50, mode="single",
             reweight=True, imagery=False, reexposure=False, return_len=150):
    """Vectorized over seeds. Returns dict of per-seed metrics + mean traces."""
    seeds = list(seeds); S = len(seeds)
    rng = np.random.default_rng(12345)
    # per-seed streams via SeedSequence spawn for paired comparisons
    child = np.random.SeedSequence(999).spawn(S)
    rngs = [np.random.default_rng(c) for c in child]
    C = 4 if imagery else 3
    e = np.zeros((S, N))
    w = np.full((S, C), 1.0 / C)
    qhat = np.zeros((S, C))
    s_hist = []  # delayed consensus buffer
    mean_e_trace = np.zeros((S, horizon))
    w0_trace = np.zeros((S, horizon))
    # schedule of bias vector
    def bias_at(t):
        b = np.zeros(C)
        active = t >= shift_t
        if reexposure:
            # shift, return at 400, shift again at 400+return_len
            active = (shift_t <= t < 400) or (t >= 400 + return_len)
        if active:
            if mode == "single":
                b[0] = B
            elif mode == "common":
                b[:3] = B
            elif mode == "independent":
                b[:3] = [B, -B, 0.5 * B]
        return b
    for t in range(horizon):
        b = bias_at(t)
        noise = np.stack([r.normal(0, sigma, size=(N, C)) for r in rngs]) if sigma > 0 \
            else np.zeros((S, N, C))
        meas = e[:, :, None] + b[None, None, :] + noise  # S,N,C
        s = np.sum(meas * w[:, None, :], axis=2)  # S,N
        s_hist.append(s)
        s_used = s_hist[t - delay] if t - delay >= 0 else np.zeros_like(s)
        e = e - alpha * s_used
        if reweight:
            resid = meas - s[:, :, None]
            q = np.mean(resid ** 2, axis=1)  # S,C
            qhat = qhat + eta * (q - qhat)
            logits = -beta * qhat
            logits -= logits.max(axis=1, keepdims=True)
            ew = np.exp(logits)
            w = ew / ew.sum(axis=1, keepdims=True)
        mean_e_trace[:, t] = e.mean(axis=1)
        w0_trace[:, t] = w[:, 0]
    return {"mean_e": mean_e_trace, "w0": w0_trace, "shift_t": shift_t,
            "horizon": horizon}


def recovery_time(trace, start, thresh=0.05, sustain=20):
    """First t>=start with |trace|<thresh for sustain steps; horizon if never."""
    H = len(trace)
    for t in range(start, H - sustain):
        if np.all(np.abs(trace[t:t + sustain]) < thresh):
            return t - start
    return H - start


def metrics(res, start=None, end=None):
    tr = res["mean_e"]; start = res["shift_t"] if start is None else start
    end = res["horizon"] if end is None else end
    seg = tr[:, start:end]
    peak = np.max(np.abs(seg), axis=1)
    final = np.abs(tr[:, end - 20:end].mean(axis=1))
    rec = np.array([recovery_time(tr[i], start) for i in range(tr.shape[0])],
                   dtype=float)
    # cap rec at segment length for capped comparisons
    rec_capped = np.minimum(rec, end - start)
    recovered = (rec < (end - start - 20)).astype(float)
    return {"peak": float(np.median(peak)), "final_err": float(np.median(final)),
            "recovery_time": float(np.median(rec_capped)),
            "recovery_rate": float(np.mean(recovered)),
            "peak_per_seed": peak, "rec_per_seed": rec_capped}


def fit_tau(trace_median, start):
    """Log-linear fit on recovery window: from peak to thresh crossing."""
    seg = np.abs(trace_median[start:])
    pk = int(np.argmax(seg))
    y = seg[pk:]
    mask = y > 0.02
    if mask.sum() < 10:
        return float("nan"), float("nan")
    x = np.arange(len(y))[mask]; ly = np.log(y[mask])
    A = np.vstack([x, np.ones_like(x, dtype=float)]).T
    coef, *_ = np.linalg.lstsq(A, ly, rcond=None)
    pred = A @ coef
    ss_res = np.sum((ly - pred) ** 2); ss_tot = np.sum((ly - ly.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    tau = -1.0 / coef[0] if coef[0] < 0 else float("inf")
    return float(tau), float(r2)
