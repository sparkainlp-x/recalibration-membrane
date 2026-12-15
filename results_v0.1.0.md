# Results v0.1.0 — recalibration-membrane

**4/6 claims PASS.** Robustness seeds 201-264 agree on every verdict.
Primary: N=64, alpha=0.6, sigma=0.10, eta=0.05, beta=3.0, B=1.0, 64 paired seeds.

| condition | peak | final err | recovery time | recovery rate |
|---|---|---|---|---|
| base reweight | 0.301 | 0.027 | 57 | 1.000 |
| fixed weights | 0.347 | 0.333 | never | 0.000 |
| common-mode bias | 1.014 | 1.000 | never | 0.000 |
| independent biases [B,-B,B/2] | 0.766 | 0.750 | never | 0.000 |
| delay 2 | 0.640 | 0.027 | 414 | 0.703 |
| delay 1, alpha 1.2 | diverges | — | never | 0.000 |
| + imagery channel | 0.215 | 0.018 | 30 | 1.000 |

- C1 FAIL (analysis, not dynamics): spike 0.301 and final 0.027 hold, but the
  frozen log-fit assumed decay to zero; recovery decays to a 0.027 plateau, so
  R^2=0.29 and tau ordering inverts. Exploratory asymptote-corrected fit:
  tau = 46.7 / 18.2 / 9.2 steps at eta = 0.02 / 0.05 / 0.10, R^2 >= 0.997 —
  exponential with tau ~ 0.93/eta. Bar not moved; corrected fit is v0.2.0 work.
- C2 PASS: reweighting recovers in 57 steps; fixed weights never (err 0.333).
  Corrupted channel weight falls 0.333 -> 0.028.
- C3 PASS: single-channel corruption recovers 1.000; common-mode 0.000,
  final err 1.000 = full bias. No disagreement, no recalibration — the
  independence law inside sensorimotor recalibration.
- C4 FAIL as frozen: 150-step return fully restores weights, second peak
  0.299 vs first 0.301, recovery 58 vs 57 — no savings. Exploratory:
  savings exist only while weight memory survives: return 10 steps ->
  peak2 0.078, rec2 23; return 30 -> 0.187/43; return 60 -> 0.271/53.
  Memory half-life is the return interval, not permanent.
- C5 PASS: delay 2 peak 0.640, recovery 414 (7.3x), rate 0.703; delay 3
  diverges; alpha 1.2 + delay 1 diverges (same cliff family as attraction law).
- C6 PASS: imagery channel peak 0.215 (0.72x), recovery 30 (0.53x).

## Sweeps

- eta: recovery 289 / 143 / 57 / 28 / 14 at eta .01/.02/.05/.1/.2 (1/eta law).
- B: small shifts do NOT recalibrate — B=0.3 final 0.093, B=0.6 final 0.125,
  both recovery 0.000; B=1.0 recovers, B=1.5 recovers in 17 (final 0.001).
  Disagreement signal scales B^2: below threshold, system lives with the bias.
- sigma 0-0.3: recovery 52-69, robust. N=8 slower (105) than 64 (57) / 256 (53):
  pooled disagreement estimate needs membrane size.
- alpha 0.3-1.2 no delay: all recover, peak grows with gain.

Honest limits: classical toy, metaphor only. No absolute reference by design —
that assumption is what makes common-mode fatal; a real nervous system has
more anchors. Independent biases on all channels also never recover (0.750):
reweighting fixes a minority corrupted channel, not a corrupted consensus.
