# Preregistration v0.1.0 — recalibration-membrane (frozen before measuring)

Classical toy simulation only. Metaphor for sensorimotor recalibration after a
gravity-like parameter shift. No neuroscience, spaceflight, or clinical claim.

## Model

Membrane of N sensorimotor units, phase error e_i (target 0). Three sensory
channels (vestibular / proprioceptive / visual) report meas_c = e + b_c + noise.
Controller correction uses weighted consensus s = sum_c w_c meas_c:
e <- e - alpha * s (optionally delayed). Recalibration = sensory reweighting:
channel disagreement q_c = mean_i (meas_c - s)^2 is tracked by EMA with rate
eta; weights w = softmax(-beta * qhat). There is NO absolute reference channel:
recalibration can only use cross-channel disagreement. Gravity shift = abrupt
bias b on the vestibular channel at t=50 (primary B=1.0 rad).
Primary: N=64, alpha=0.6, sigma=0.10, eta=0.05, beta=3.0, 64 paired seeds,
horizon 600. Recovery = |mean e| < 0.05 sustained 20 steps after shift.

## Frozen claims

- C1 Spike-then-recover: peak |mean e| after shift > 0.15, final |mean e| < 0.05,
  log-linear fit of recovery window R^2 > 0.80, and tau(eta=0.02) > tau(eta=0.10).
- C2 Reweighting beats fixed weights: recovery time (reweight) < 0.7 x recovery
  time (fixed equal weights, capped at horizon if never), and final error lower.
- C3 Independence law: single-channel corruption recovery rate > 0.90 while
  common-mode corruption (same bias all channels) recovery rate < 0.10 and
  final |mean e| > 0.5*B.
- C4 Savings on re-exposure: after recovery, return to zero bias for 150 steps,
  then same shift again: second peak < 0.7 x first peak AND second recovery
  time < 0.7 x first recovery time.
- C5 Delay harms: delay=2 recovery time > 1.5 x delay=0 (or recovery rate
  drops by > 0.3); at alpha=1.2, delay=1 recovery rate < 0.10.
- C6 Imagery pre-load helps: adding a fourth unbiased imagery channel (equal
  initial weight) gives recovery time < 0.8 x three-channel OR peak < 0.8 x.

## Sweeps (exploratory, no frozen bar)

eta {0.01,0.02,0.05,0.1,0.2}, B {0.3,0.6,1.0,1.5}, sigma {0,0.03,0.1,0.3},
delay {0,1,2,3}, N {8,64,256}, alpha {0.3,0.6,1.0,1.2}.
Robustness: fresh seeds 201-264, same verdicts expected.
