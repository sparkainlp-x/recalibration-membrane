# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""v0.2.0 symmetry claims S1-S6. Prereg frozen before measuring:
prereg_v0.2.0.md. v0.1.0 stays 4/6."""
import json
import numpy as np
from recalibration import (simulate_v2, metrics, fit_tau_asymptote,
                           plateau_fixed_point)


def slim(m):
    return {k: v for k, v in m.items() if not k.endswith("per_seed")}


def ratio_ok(vals, lo=0.85, hi=1.18):
    vals = [float(v) for v in vals]
    return all(lo <= a / b <= hi for a in vals for b in vals if b != 0)


def run_all(seeds):
    out = {"metrics": {}}
    M = out["metrics"]

    # S1 sign symmetry
    plus = metrics(simulate_v2(seeds=seeds, B=1.0))
    minus = metrics(simulate_v2(seeds=seeds, B=-1.0))
    M["B_plus"] = slim(plus); M["B_minus"] = slim(minus)
    s1 = (ratio_ok([plus["peak"], minus["peak"]])
          and ratio_ok([plus["final_err"], minus["final_err"]])
          and ratio_ok([plus["recovery_time"], minus["recovery_time"]])
          and plus["recovery_rate"] == 1.0 and minus["recovery_rate"] == 1.0)

    # S2 permutation symmetry
    perms = []
    for ch in range(3):
        r = simulate_v2(seeds=seeds, corrupt_channel=ch)
        m = metrics(r)
        m["w_corr_final"] = float(np.median(r["w_corr"][:, -1]))
        perms.append(m)
    M["perm"] = [slim(m) | {"w_corr_final": m["w_corr_final"]} for m in perms]
    s2 = (ratio_ok([m["peak"] for m in perms])
          and ratio_ok([m["final_err"] for m in perms])
          and ratio_ok([m["recovery_time"] for m in perms])
          and all(m["recovery_rate"] == 1.0 for m in perms)
          and all(m["w_corr_final"] < 0.10 for m in perms))

    # S3 tau law, asymptote-corrected
    taus = {}
    for eta in (0.02, 0.05, 0.10):
        r = simulate_v2(seeds=seeds, eta=eta)
        tau, r2, plateau = fit_tau_asymptote(np.median(r["mean_e"], axis=0), 50)
        taus[str(eta)] = {"tau": tau, "r2": r2, "plateau": plateau,
                          "tau_eta": tau * eta}
    M["taus"] = taus
    tv = [taus[str(e)]["tau"] for e in (0.02, 0.05, 0.10)]
    s3 = (all(taus[str(e)]["r2"] > 0.95 for e in (0.02, 0.05, 0.10))
          and tv[0] > tv[1] > tv[2]
          and all(0.7 <= taus[str(e)]["tau_eta"] <= 1.2
                  for e in (0.02, 0.05, 0.10)))

    # S4 context-dual savings vs single-set control, original C4 bars
    dual = simulate_v2(seeds=seeds, context_dual=True, reexposure=True,
                       horizon=1000)
    single = simulate_v2(seeds=seeds, context_dual=False, reexposure=True,
                         horizon=1000)
    d1, d2 = metrics(dual, 50, 400), metrics(dual, 550, 1000)
    c1, c2 = metrics(single, 50, 400), metrics(single, 550, 1000)
    M["dual_first"], M["dual_second"] = slim(d1), slim(d2)
    M["single_first"], M["single_second"] = slim(c1), slim(c2)
    s4 = (d2["peak"] < 0.7 * d1["peak"]
          and d2["recovery_time"] < 0.7 * d1["recovery_time"]
          and c2["peak"] >= 0.7 * c1["peak"])

    # S5 anchor breaks common-mode proportionally
    anchors = {}
    for f in (0.0, 0.25, 0.50, 0.75):
        if f == 0.0:
            m = metrics(simulate_v2(seeds=seeds, mode="common"))
        else:
            m = metrics(simulate_v2(seeds=seeds, mode="common",
                                    anchor_floor=f))
        anchors[str(f)] = slim(m)
    M["anchors"] = anchors
    fe = [anchors[str(f)]["final_err"] for f in (0.25, 0.50, 0.75)]
    s5 = (all(abs(fe[i] - (1 - f)) < 0.10
              for i, f in enumerate((0.25, 0.50, 0.75)))
          and fe[0] > fe[1] > fe[2]
          and anchors["0.0"]["final_err"] > 0.90)

    # S6 B-threshold fixed-point law
    bsweep = {}
    for B in (0.3, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5):
        m = metrics(simulate_v2(seeds=seeds, B=B))
        w0, pred = plateau_fixed_point(B)
        bsweep[str(B)] = slim(m) | {"w0_pred": w0, "plateau_pred": pred}
    M["B_sweep"] = bsweep
    s6 = (all(abs(bsweep[str(B)]["final_err"] - bsweep[str(B)]["plateau_pred"])
              < 0.02 for B in (0.3, 0.6, 1.0, 1.5))
          and bsweep["0.3"]["recovery_rate"] == 0.0
          and bsweep["0.6"]["recovery_rate"] == 0.0
          and bsweep["1.0"]["recovery_rate"] == 1.0
          and bsweep["1.5"]["recovery_rate"] == 1.0)

    claims = {"S1_sign": bool(s1), "S2_permutation": bool(s2),
              "S3_tau_law": bool(s3), "S4_context_savings": bool(s4),
              "S5_anchor": bool(s5), "S6_B_threshold": bool(s6)}
    out["claims"] = claims
    out["pass"] = f"{sum(claims.values())}/6"

    # Exploratory (no frozen bar)
    expl = {}
    rw = metrics(simulate_v2(seeds=seeds, mode="common",
                             anchor_reweighted=True))
    expl["anchor_reweighted_common"] = slim(rw)
    for d in (5, 20):
        r = simulate_v2(seeds=seeds, context_dual=True, reexposure=True,
                        horizon=1000, cue_delay=d)
        expl[f"cue_delay_{d}"] = {"first": slim(metrics(r, 50, 400)),
                                  "second": slim(metrics(r, 550, 1000))}
    rp = simulate_v2(seeds=seeds, B=1.0, sigma=0.0)
    rm = simulate_v2(seeds=seeds, B=-1.0, sigma=0.0)
    expl["sign_sigma0_max_negation_resid"] = float(
        np.max(np.abs(rp["mean_e"] + rm["mean_e"])))
    out["exploratory"] = expl
    return out


if __name__ == "__main__":
    primary = run_all(range(64))
    robust = run_all(range(201, 265))
    res = {"primary": primary, "robustness_claims": robust["claims"],
           "robustness_pass": robust["pass"]}
    with open("results_v0.2.0.json", "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps({"claims": primary["claims"], "pass": primary["pass"],
                      "robustness": robust["claims"],
                      "metrics": primary["metrics"],
                      "exploratory": primary["exploratory"]}, indent=2))
