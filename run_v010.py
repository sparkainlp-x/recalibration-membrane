# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import json
import numpy as np
from recalibration import simulate, metrics, fit_tau, recovery_time


def run_all(seeds):
    out = {}
    base = simulate(seeds=seeds)
    m_base = metrics(base)
    tau, r2 = fit_tau(np.median(base["mean_e"], axis=0), 50)
    slow = metrics(simulate(seeds=seeds, eta=0.02))
    fast_res = simulate(seeds=seeds, eta=0.10)
    tau_slow, _ = fit_tau(np.median(simulate(seeds=seeds, eta=0.02)["mean_e"], axis=0), 50)
    tau_fast, _ = fit_tau(np.median(fast_res["mean_e"], axis=0), 50)
    fixed = metrics(simulate(seeds=seeds, reweight=False))
    common = metrics(simulate(seeds=seeds, mode="common"))
    indep = metrics(simulate(seeds=seeds, mode="independent"))
    # re-exposure: horizon extended
    reexp = simulate(seeds=seeds, reexposure=True, horizon=1000)
    first = metrics(reexp, start=50, end=400)
    second = metrics(reexp, start=550, end=1000)
    d0 = m_base
    d2 = metrics(simulate(seeds=seeds, delay=2))
    d1_hi = metrics(simulate(seeds=seeds, delay=1, alpha=1.2))
    imag = metrics(simulate(seeds=seeds, imagery=True))
    out["metrics"] = {"base": {k: v for k, v in m_base.items() if not k.endswith("per_seed")},
                      "tau": tau, "fit_r2": r2, "tau_eta002": tau_slow, "tau_eta010": tau_fast,
                      "fixed": {k: v for k, v in fixed.items() if not k.endswith("per_seed")},
                      "common": {k: v for k, v in common.items() if not k.endswith("per_seed")},
                      "independent": {k: v for k, v in indep.items() if not k.endswith("per_seed")},
                      "first": {k: v for k, v in first.items() if not k.endswith("per_seed")},
                      "second": {k: v for k, v in second.items() if not k.endswith("per_seed")},
                      "delay2": {k: v for k, v in d2.items() if not k.endswith("per_seed")},
                      "delay1_alpha12": {k: v for k, v in d1_hi.items() if not k.endswith("per_seed")},
                      "imagery": {k: v for k, v in imag.items() if not k.endswith("per_seed")},
                      "w0_final": float(np.median(base["w0"][:, -1]))}
    c = {}
    c["C1"] = bool(m_base["peak"] > 0.15 and m_base["final_err"] < 0.05 and r2 > 0.80
                   and tau_slow > tau_fast)
    c["C2"] = bool(m_base["recovery_time"] < 0.7 * fixed["recovery_time"]
                   and m_base["final_err"] < fixed["final_err"])
    c["C3"] = bool(m_base["recovery_rate"] > 0.90 and common["recovery_rate"] < 0.10
                   and common["final_err"] > 0.5)
    c["C4"] = bool(second["peak"] < 0.7 * first["peak"]
                   and second["recovery_time"] < 0.7 * first["recovery_time"])
    c["C5"] = bool((d2["recovery_time"] > 1.5 * d0["recovery_time"]
                    or d0["recovery_rate"] - d2["recovery_rate"] > 0.3)
                   and d1_hi["recovery_rate"] < 0.10)
    c["C6"] = bool(imag["recovery_time"] < 0.8 * m_base["recovery_time"]
                   or imag["peak"] < 0.8 * m_base["peak"])
    out["claims"] = c
    out["pass"] = f"{sum(c.values())}/6"
    # sweeps
    sweeps = {}
    for name, kw_list in [
        ("eta", [dict(eta=v) for v in [0.01, 0.02, 0.05, 0.1, 0.2]]),
        ("B", [dict(B=v) for v in [0.3, 0.6, 1.0, 1.5]]),
        ("sigma", [dict(sigma=v) for v in [0.0, 0.03, 0.1, 0.3]]),
        ("delay", [dict(delay=v) for v in [0, 1, 2, 3]]),
        ("N", [dict(N=v) for v in [8, 64, 256]]),
        ("alpha", [dict(alpha=v) for v in [0.3, 0.6, 1.0, 1.2]]),
    ]:
        sweeps[name] = []
        for kw in kw_list:
            m = metrics(simulate(seeds=seeds, **kw))
            sweeps[name].append({**kw, "peak": m["peak"], "final_err": m["final_err"],
                                 "recovery_time": m["recovery_time"],
                                 "recovery_rate": m["recovery_rate"]})
    out["sweeps"] = sweeps
    return out


if __name__ == "__main__":
    primary = run_all(range(64))
    robust = run_all(range(201, 265))
    res = {"primary": primary, "robustness_claims": robust["claims"],
           "robustness_pass": robust["pass"]}
    with open("results_v0.1.0.json", "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps({"claims": primary["claims"], "pass": primary["pass"],
                      "metrics": primary["metrics"],
                      "robustness": robust["claims"]}, indent=2))
    print(json.dumps(primary["sweeps"], indent=2))
