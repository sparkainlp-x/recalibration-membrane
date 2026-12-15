# recalibration-membrane

<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

How does a system relearn movement when gravity changes? Classical toy
simulation of sensorimotor recalibration as **sensory reweighting** on a phase
membrane: vestibular / proprioceptive / visual channels report a shared error
plus channel bias; the controller follows their weighted consensus; weights
adapt by cross-channel disagreement (no absolute reference). A gravity shift is
an abrupt bias on one channel.

Inspired by Chiara Martinelli's "Beyond Gravity" neuromuscular recalibration
writing. Metaphor only — no neuroscience, spaceflight, or clinical claim.

## Measured (v0.1.0, 4/6 frozen claims PASS)

- Error spikes to 0.301 after the shift, recovers to 0.027 in 57 steps;
  corrupted channel weight 0.333 -> 0.028. Fixed weights never recover (0.333).
- **Common-mode corruption never recalibrates** (final err 1.000): if every
  channel shifts together there is no disagreement to learn from. The
  independence law, inside recalibration.
- Small shifts (B<=0.6) do not recalibrate — disagreement signal scales B^2,
  below threshold the system lives with the bias. Large shifts recover faster.
- Feedback delay harms (delay 2: 7.3x slower; delay 3 diverges); an unbiased
  imagery channel halves recovery time.
- FAILs kept: frozen exponential fit ignored the nonzero plateau (corrected
  tau ~ 0.93/eta, R^2>=0.997, exploratory); savings on re-exposure exist only
  while weight memory survives the return interval (<~60 steps).

See `prereg_v0.1.0.md` (frozen before measuring), `results_v0.1.0.md/.json`.
Run: `python run_v010.py`, tests: `pytest test_recalibration.py`.

## Measured (v0.2.0, 6/6 symmetry claims PASS; v0.1.0 stays 4/6)

Recalibration is symmetry breaking; every failure mode is an unbroken
symmetry. Prereg frozen first (`prereg_v0.2.0.md`), robustness seeds agree.

- Sign symmetry: +B and -B recalibrate identically (peak 0.300 both; at
  sigma=0 traces are exact negations). Permutation symmetry: which
  channel is corrupted does not matter (peak/rec/final weight equal).
- Tau law (C1 corrected form): recovery is exponential to a plateau,
  tau = 46.6/18.5/9.0 at eta .02/.05/.10, R^2 >= 0.998, tau*eta ~ 0.9.
- Savings need broken return-symmetry: context-tagged dual weight sets
  meet the original C4 bars (peak2 0.044 vs 0.300, rec2 0 vs 57);
  single-set control shows no savings (peak2 0.299). Cue delay kills it.
- Anchor breaks common-mode proportionally: final err = (1-f)B exactly
  for anchor floor f = .25/.50/.75; a merely reweighted anchor is
  punished by disagreement learning (final err 0.982) — it must be
  privileged, not voted on.
- B-threshold is a fixed point: plateau err = w0(B)B predicted within
  0.002 across B = 0.3-1.5; recovery 0 below B ~ 0.9, 1.000 above.

See `results_v0.2.0.md/.json`. Run: `python run_v020.py`,
tests: `pytest test_recalibration.py test_recalibration_v020.py` (16).

Next by value: learned (not given) context cue, anchor bias tolerance,
two corrupted channels vs one anchor, savings vs cue-delay law.
