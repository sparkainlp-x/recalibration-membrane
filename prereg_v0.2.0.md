# Preregistration v0.2.0 — recalibration-membrane: symmetry observation
# (frozen before measuring v0.2.0; v0.1.0 stays 4/6 forever)

Classical toy simulation only. Metaphor for sensorimotor recalibration.
No neuroscience, spaceflight, or clinical claim.

## Symmetry framing

The v0.1.0 system has exact symmetries, and its two FAILs plus its fatal
case are symmetry statements:

- Sign symmetry: dynamics are odd in (e, b); +B and -B shifts should
  recalibrate identically in distribution.
- Channel permutation symmetry: channels are exchangeable; which channel
  is corrupted should not matter.
- Common-mode = unbroken symmetry: if all channels shift together there is
  no disagreement, hence no learning signal (v0.1.0 C3). Only a
  symmetry-breaking anchor (a privileged reference channel) can restore
  recalibration, proportionally to its strength.
- Return symmetry: a single weight set is time-symmetric under
  gravity -> microgravity -> gravity; it must unlearn on return, so no
  savings (v0.1.0 C4 FAIL). Savings requires breaking that symmetry with
  a context tag: two stored weight sets, one per context.
- The B-threshold (small shifts never recalibrate) should follow the
  disagreement fixed point: plateau error = w0(B) * B with
  w0 = 1 / (1 + 2 exp(beta * B^2 * (1 - 2 w0))), since the disagreement
  gap between corrupted and clean channels is (1 - 2 w0) B^2.

## Model additions (v0.2.0)

Same membrane as v0.1.0 (N=64, alpha=0.6, sigma=0.10, eta=0.05, beta=3.0,
64 paired seeds, shift at t=50, recovery = |mean e| < 0.05 sustained 20).
New knobs, each used only where its claim says so: corrupt_channel in
{0,1,2}; signed B; anchor_floor f (fourth unbiased channel with FIXED
weight f, remaining 1-f distributed by the usual disagreement softmax —
the anchor is privileged, not reweighted); context_dual (two stored
(w, qhat) sets switched by a context cue that tracks the bias schedule:
shift 50-400, return 400-550, shift again 550+, horizon 1000, same
schedule as v0.1.0 C4).

## Frozen claims (S1-S6; 6/6 means all six, bars not moved after measuring)

- S1 Sign symmetry: B=+1.0 vs B=-1.0, paired seeds: median peak, final
  error, and recovery time each agree within a ratio band [0.85, 1.18],
  and recovery rate = 1.000 in both.
- S2 Permutation symmetry: corrupt channel 0, 1, or 2 (B=1.0): median
  peak, final error, recovery time each within ratio band [0.85, 1.18]
  across the three, recovery rate = 1.000 in all, and final corrupted
  channel weight < 0.10 in all.
- S3 Tau law (C1 corrected form, new claim): asymptote-corrected fit
  err(t) = plateau + A exp(-(t - t_peak)/tau) on the median trace gives
  R^2 > 0.95 at eta in {0.02, 0.05, 0.10}, tau strictly decreasing in
  eta, and tau * eta in [0.7, 1.2] at all three eta. (v0.1.0 C1 remains
  FAIL as frozen; this is a new claim with the corrected fit form.)
- S4 Savings requires broken return-symmetry: context_dual under the C4
  schedule meets the ORIGINAL C4 bars verbatim — second peak < 0.7 x
  first peak AND second recovery time < 0.7 x first recovery time —
  while the single-set control under the identical schedule does NOT
  meet them (second peak >= 0.7 x first peak).
- S5 Anchor breaks common-mode proportionally: common-mode bias B=1.0 on
  all three channels plus anchor_floor f in {0.25, 0.50, 0.75}: median
  final error within 0.10 of (1 - f) * B at each f, strictly decreasing
  in f; and f=0 control final error > 0.90 (unbroken symmetry, no
  learning, as v0.1.0).
- S6 B-threshold fixed-point law: B in {0.3, 0.6, 1.0, 1.5}: median
  final (plateau) error within 0.02 absolute of the fixed-point
  prediction w0(B) * B above; recovery rate = 0.000 at B <= 0.6 and
  = 1.000 at B >= 1.0 (threshold crossing bracketed in (0.6, 1.0)).

## Sweeps (exploratory, no frozen bar)

B fine grid {0.7, 0.8, 0.9} to locate B*; anchor as a REWEIGHTED (not
privileged) fourth channel under common-mode — does disagreement learning
punish the truth-teller?; context cue delayed by {5, 20} steps after each
switch; sign symmetry at sigma=0 (exact negation check).
Robustness: fresh seeds 201-264, same verdicts expected. Note: v0.2.0
seeding actually varies with the seed list (v0.1.0 simulate() spawned a
fixed stream; left untouched so v0.1.0 results stand as measured).
