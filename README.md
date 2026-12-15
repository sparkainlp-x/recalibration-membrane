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

Next by value (v0.2.0): asymptote-corrected tau claim, B-threshold law
(beta*B^2 critical), context-memory weights for true savings, anchor channel
strength vs common-mode.
