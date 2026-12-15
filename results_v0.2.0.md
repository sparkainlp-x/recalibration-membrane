# Results v0.2.0 — recalibration-membrane: symmetry observation

**6/6 symmetry claims PASS.** Robustness seeds 201-264 agree on every
verdict. Prereg frozen before measuring (`prereg_v0.2.0.md`).
**v0.1.0 remains 4/6** — C1 and C4 stay FAIL as frozen there; S3/S4 are
new claims (corrected fit form; context-memory mechanism) meeting, for
S4, the original C4 bars verbatim. No threshold was moved.
Primary: N=64, alpha=0.6, sigma=0.10, eta=0.05, beta=3.0, B=1.0,
64 paired seeds.

| claim | result | numbers |
|---|---|---|
| S1 sign symmetry | PASS | +B peak 0.300 / final 0.028 / rec 57; -B 0.300 / 0.028 / 56; rate 1.000 both |
| S2 permutation | PASS | corrupt ch 0/1/2: peak 0.300/0.300/0.300, rec 57/56/56, final w_corr 0.028 each |
| S3 tau law | PASS | tau 46.6 / 18.5 / 9.0 at eta .02/.05/.10; R^2 >= 0.998; tau*eta 0.93/0.93/0.90 |
| S4 context savings | PASS | dual: peak2 0.044 vs 0.300 (0.15x), rec2 0 vs 57; single-set control peak2 0.299 (no savings) |
| S5 anchor | PASS | common-mode final err 1.000 / 0.750 / 0.500 / 0.250 at anchor floor f = 0 / .25 / .50 / .75 = (1-f)B |
| S6 B-threshold | PASS | plateau err vs fixed-point pred: B=.3 .093/.093, .6 .125/.127, 1.0 .028/.029, 1.5 .001/.001; recovery 0.000 at B<=.6, 1.000 at B>=1.0 |

## Symmetry statement

Recalibration is symmetry breaking, and every failure mode is an
unbroken symmetry. Sign and channel-permutation symmetries hold exactly
(at sigma=0 the -B trace is the exact negation of +B, residual 0.0), so
direction and channel identity carry no information. Common-mode shift
preserves channel symmetry — no disagreement, no learning (final err
1.000) — and only a privileged anchor breaks it, restoring accuracy
exactly in proportion to anchor strength, (1-f)B. A single weight set is
symmetric under gravity -> microgravity -> gravity, so it must unlearn
on return: no savings, peak2 = peak1. Tagging weights by context breaks
that return symmetry and savings appear at full strength (peak2 0.15x,
recovery immediate). The small-shift dead zone is the disagreement
fixed point w0(B)B: below B* ~ 0.9 the B^2 disagreement signal cannot
push the corrupted weight low enough to cross the recovery threshold.

## Exploratory (no frozen bar)

- Anchor inside the reweighting pool (not privileged) under common-mode:
  final err 0.982 — disagreement learning punishes the lone truth-teller;
  the anchor must be trusted, not voted on.
- Context cue delay destroys peak savings fast: delay 5 -> peak2 0.299
  (full spike) though rec2 still 13 vs 62; delay 20 -> rec2 57, savings
  gone. Savings need a prompt context signal.
- B fine grid: plateau .105 (B=.7), .075 (.8), .048 (.9, recovery rate
  0.484) — threshold B* ~ 0.9, plateau predictions within 0.002.
- v0.2.0 seeding varies with the seed list (v0.1.0 simulate() spawned a
  fixed stream, left untouched); primary numbers reproduce v0.1.0's
  (peak 0.300, rec 57) under the new streams.

Honest limits: classical toy, metaphor only. Context cue is assumed
given and prompt; anchor is assumed privileged and unbiased. Those
assumptions are the symmetry-breaking inputs — the result is that
without them the corresponding recovery is impossible in this system,
not that a real nervous system lacks them.
