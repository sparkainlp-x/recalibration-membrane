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


def simulate_v2(seeds=range(64), N=64, alpha=0.6, sigma=0.10, eta=0.05,
                beta=3.0, B=1.0, horizon=600, shift_t=50,
                corrupt_channel=0, mode="single", anchor_floor=None,
                anchor_reweighted=False, context_dual=False,
                reexposure=False, return_len=150, cue_delay=0):
    """v0.2.0 symmetry variant. See prereg_v0.2.0.md (frozen first).

    anchor_floor f: 4th unbiased channel, FIXED weight f (privileged).
    anchor_reweighted: 4th unbiased channel inside the softmax pool.
    context_dual: two stored (w, qhat) sets switched by context cue.
    Seeds actually vary with the seed list; paired across conditions.
    """
    seeds = list(seeds); S = len(seeds)
    child = np.random.SeedSequence(seeds).spawn(S)
    rngs = [np.random.default_rng(c) for c in child]
    has_anchor = anchor_floor is not None or anchor_reweighted
    C = 4 if has_anchor else 3
    e = np.zeros((S, N))
    # context sets: index 0 = normal, 1 = shifted (dual) else single set
    nctx = 2 if context_dual else 1
    w_ctx = [np.full((S, C), 1.0 / C) for _ in range(nctx)]
    q_ctx = [np.zeros((S, C)) for _ in range(nctx)]
    if anchor_floor is not None:
        for w in w_ctx:
            w[:, :3] = (1.0 - anchor_floor) / 3.0
            w[:, 3] = anchor_floor
    mean_e_trace = np.zeros((S, horizon))
    wcorr_trace = np.zeros((S, horizon))

    def bias_active(t):
        if reexposure:
            return (shift_t <= t < 400) or (t >= 400 + return_len)
        return t >= shift_t

    def bias_at(t):
        b = np.zeros(C)
        if bias_active(t):
            if mode == "single":
                b[corrupt_channel] = B
            elif mode == "common":
                b[:3] = B
        return b

    for t in range(horizon):
        b = bias_at(t)
        ctx = 0
        if context_dual:
            ctx = 1 if bias_active(max(0, t - cue_delay)) else 0
        w = w_ctx[ctx]; qhat = q_ctx[ctx]
        noise = np.stack([r.normal(0, sigma, size=(N, C)) for r in rngs]) \
            if sigma > 0 else np.zeros((S, N, C))
        meas = e[:, :, None] + b[None, None, :] + noise
        s = np.sum(meas * w[:, None, :], axis=2)
        e = e - alpha * s
        resid = meas - s[:, :, None]
        q = np.mean(resid ** 2, axis=1)
        qhat = qhat + eta * (q - qhat)
        q_ctx[ctx] = qhat
        if anchor_floor is not None:
            logits = -beta * qhat[:, :3]
            logits -= logits.max(axis=1, keepdims=True)
            ew = np.exp(logits)
            w[:, :3] = (1.0 - anchor_floor) * ew / ew.sum(axis=1, keepdims=True)
            w[:, 3] = anchor_floor
        else:
            logits = -beta * qhat
            logits -= logits.max(axis=1, keepdims=True)
            ew = np.exp(logits)
            w = ew / ew.sum(axis=1, keepdims=True)
            w_ctx[ctx] = w
        mean_e_trace[:, t] = e.mean(axis=1)
        wcorr_trace[:, t] = w[:, corrupt_channel]
    return {"mean_e": mean_e_trace, "w_corr": wcorr_trace,
            "shift_t": shift_t, "horizon": horizon}


def fit_tau_asymptote(trace_median, start):
    """Fit |err| = plateau + A exp(-(t-t_peak)/tau) by log-linear on
    (|err| - plateau), plateau = median of last 50 steps. Returns
    (tau, r2, plateau)."""
    seg = np.abs(trace_median[start:])
    plateau = float(np.median(seg[-50:]))
    pk = int(np.argmax(seg))
    y = seg[pk:] - plateau
    mask = y > 0.01
    if mask.sum() < 10:
        return float("nan"), float("nan"), plateau
    x = np.arange(len(y))[mask].astype(float); ly = np.log(y[mask])
    A = np.vstack([x, np.ones_like(x)]).T
    coef, *_ = np.linalg.lstsq(A, ly, rcond=None)
    pred = A @ coef
    ss_res = np.sum((ly - pred) ** 2); ss_tot = np.sum((ly - ly.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    tau = -1.0 / coef[0] if coef[0] < 0 else float("inf")
    return float(tau), float(r2), plateau


def plateau_fixed_point(B, beta=3.0):
    """Self-consistent corrupted weight w0 and plateau err w0*|B| from
    w0 = 1 / (1 + 2 exp(beta B^2 (1 - 2 w0)))."""
    w0 = 1.0 / 3.0
    for _ in range(1000):
        w0_new = 1.0 / (1.0 + 2.0 * np.exp(beta * B * B * (1.0 - 2.0 * w0)))
        if abs(w0_new - w0) < 1e-12:
            w0 = w0_new; break
        w0 = w0_new
    return float(w0), float(w0 * abs(B))
