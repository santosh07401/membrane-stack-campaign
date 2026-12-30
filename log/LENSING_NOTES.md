# Void-lensing campaign log

## DES Y1 GAUNTLET — GATES 0-2 PASSED (2025-12-29)
GATE 0 ✓: 34,839,418 selected sources (matches published); total response
R = 0.652 (Rgamma 0.641 + R_sel 0.011); cache built.
DEBUG CHAPTER (per protocol "debug, never reinterpret"): first stack gave
wrong-shaped curve -> g-g lensing sanity test FAILED (null on 30k known
masses) -> 4-convention trial: DES handedness OPPOSITE ours (phi uses
-dra); also fixed RA=0 seam (+60 unwrap) + per-object tree-radius
inflation. Certified: g-g = +3.6e-3 at 0.8', textbook decline, 77M pairs.
GATE 1 ✓: cross-shear chi2/dof = 0.30 — silent.
GATE 2 ✓: **void lensing reproduced: S/N = 12.6** (published 10-14);
interior -1.6e-4 NEGATIVE, deepest at 0.7 Rv, zero-crossing ~1.4 Rv,
compensation ridge beyond — feature-for-feature published anatomy.
3,894 quality-cut VIDE voids x 35M shapes.
REMAINING: BPZ (3.1/14.2 GB) -> z-weighted refinement + Sigma_crit;
density-side profile (running); mock gate scoping; A_ex LAST.

## DES Y1 PRE-REGISTERED ANALYSIS PROTOCOL (written 2025-12-27, BEFORE the
## shear catalog finished downloading — do not renegotiate after unblinding)
Data: official DES Y1 VIDE voids (highdens; paper-matched quality cuts frozen
before A_ex), metacal shear (84 GB), redMaGiC tracers + randoms, MICE mocks.
GATES (in order, no skipping):
  0. Metacal response correction; mean R must match published (~0.7).
  1. Nulls: gamma_x chi2 ~ dof; random-centers subtracted by default.
  2. REPRODUCE published void lensing (S/N ~10, negative gamma_t inside R_v,
     compensation ridge). Failure here = debug pipeline, never reinterpret.
  3. Only then A_ex: joint fit of lensing vs redMaGiC-counted emptiness with
     published bias prior (b ~ 1.7); A_ex computed LAST (poor man's blinding).
PRE-COMMITMENTS:
  - cuts frozen before unblinding; no post-hoc tuning
  - A_ex > 0 at any sigma -> scrutiny protocol (bias stress, z/R_v splits,
    MICE mock chain where A_ex must = 0) before any claim
  - A_ex ~ 0 -> publishable upper limit on eps*f_web; write-up proceeds
  - expected sigma(A_ex) ~ 0.05-0.15 (bias-systematic limited): tightens the
    [0.01, 0.1] window; clean kill likely needs Y3/Euclid. Stated in advance.
THEORY STAKES (stated in advance): the void excess is the model's one
MANDATORY signal (anti-correlation offers no alibi here). Zero at the
percent level across successive datasets = the model exits falsifiable
physics.

## M2 RESULT (2025-12-27): dataset ceiling reached — instrument validated,
## detection requires denser data
Road (b): 2D void finding in BOSS tracers inside KiDS-N. Three iterations:
1. v1 finder: 5,568 "voids" — contaminated by survey holes (RMAX-fallback
   bug: circles that never fill are coverage gaps, not voids). Stack: wrong-
   shaped 2.7 sigma; nulls CLEAN (gamma_x chi2 9/10 — correction stack works).
2. v2 finder (holes dropped, footprint-normalized seeding): 5,671 genuine
   threshold-crossing voids. Stack: 1.9 sigma, shape still non-canonical.
3. v3 (100 Mpc/h slices, deeper threshold): 2,209 voids. Stack: 0.8 sigma —
   consistent with zero.
**Binding constraint identified: BOSS tracer sparsity** (~6 gal/deg^2/slice
-> sub-degree "voids" are Poisson fluctuations; matter contrast inside is
weak/uncertain). The KiDS-N x BOSS combination tops out at S/N ~ 2
regardless of finder tuning — consistent with the M1 audit.
**What stands:** a complete, validated, FAST void-lensing instrument
(15 s/stack for 5.6k voids x 9.9M sources on 12 cores; c-term + random-
subtraction + jackknife + clean cross-shear). Pointing it at dense tracers
(DES Y3 redMaGiC + DES shear, ~100+ GB southern campaign) is the real
path to the A_ex measurement. No constraint on the membrane model from
tonight's data — and no false claim either; every sigma was audited.

## M1 RESULT (2025-12-27): machinery validated, sample under-powered
First stack (102 BOSS voids × 9.9M KiDS-N sources): nominal S/N 4.6 — but
BOTH null tests failed (gamma_x ~ signal size; randoms chi2 17/10). Diagnosis:
KiDS additive c-terms (e1 +0.00032, e2 +0.00083 — comparable to any real
signal!) leaking through anisotropic phi-coverage (2-7 deg void annuli vs
|Dec|<5 strip). Applied textbook cures: weighted-mean c-term subtraction +
5x random-centers profile subtraction. **Corrected result: chi2 = 7.4/10 —
consistent with zero.** The 4.6 sigma was entirely systematics. Outer bins
show a ~1.4 sigma negative (diverging) whisper — the expected direction.
Sensitivity audit: with these GIANT voids (median 54 Mpc/h -> 2-7 deg) in a
narrow strip, the EXPECTED LCDM signal is only ~1-2 sigma total. Our null is
consistent with both zero and LCDM. No A_ex constraint possible from this
sample — as anticipated in expectation management, but now measured.
**Lesson bank:** c-term subtraction + random subtraction are mandatory;
jackknife alone lies; nominal sigma without nulls is fiction.
Path to real power: (a) DES Y3 (south, big overlap with BOSS CMASS South
+ DES's own redMaGiC voids, ~100 GB), or (b) 2D photometric voids found
INSIDE the KiDS footprint itself (matched geometry, hundreds of voids,
no strip-spillover). Option (b) is desk-scale next step.

# Void-lensing M0 — data reconnaissance (2025-12-27)

## Acquired
- **Void catalog:** Mao et al. 2017 (BOSS DR12), via VizieR **Harvard mirror**
  (CDS main was down): J/ApJ/835/161/table1 → `data/voids.npz`
  **1,228 cosmology-grade voids** (CMASS N/S + LOWZ N/S), z 0.21–0.67,
  median R_eff = 54 Mpc/h.
- **Shear catalog:** KiDS DR4.1 SOM-gold WL catalog, single FITS, **17.7 GB**
  — downloading. (KiDS DR5 lensing not public yet — 404.)
  Zenodo backup if ever needed: VAST SDSS DR7 voids (record 11043278).

## Overlap
KiDS-North band (RA 128–240, |Dec| < 5): **102 voids** (20 at z < 0.43).
Expectation management: ~100 voids → first stack S/N likely 3–6, i.e. M1
(reproduce the known void-lensing signal) — NOT the σ(A_ex) ≲ 0.03 decisive
regime, which needs DES Y3-scale overlap later.

## Tooling
treecorr: no aarch64 wheel, source build failed → **DIY stacking** with
numpy/scipy cKDTree instead (fine at 100-void scale, more transparent):
per void, sources in radial bins of r/R_eff out to ~3 R_eff;
e_t = −(e1·cos2φ + e2·sin2φ); lensing weights `weight`; KiDS m-bias
correction applied as global (1+m̄) for M1 (per-tomo-bin refinement later);
jackknife over voids for errors; cross-component e_x as null test;
random-centers stack as second null.

## M1 plan (next)
1. Load KiDS catalog columns: RA, Dec, e1, e2, weight, Z_B, (m per bin).
   Keep KiDS-N sources with Z_B > z_void + 0.1.
2. Stack Σγ_t(r/R_v) over the 102 voids, 10 bins, 0.3–3 R_eff.
3. Null tests: cross-shear ≈ 0; random centers ≈ 0.
4. Compare sign/shape with published void lensing (expect NEGATIVE γ_t —
   voids are underdense → divergent lensing).
5. THEN the physics: fit amplitude vs ΛCDM-ish expectation → first crude
   A_ex bracket. (Honest: density-profile degeneracy means M1 amplitude is
   NOT yet an ε constraint — that needs the void-galaxy profile joint fit,
   M2/M3 in VOID_LENSING.md.)

## PROTOCOL DEVIATION NOTE (2026-12-28, logged BEFORE unblinding)
NCSA server: BPZ file's storage beyond byte 7.54e9 is DEAD (48h,
offset-probes prove region-dead not congestion). On-disk 52.9% of rows
= coadd-id-ordered -> ids interleave across the sky = effectively
RANDOM ~47% source subsample at all sky positions (dec-band coverage
36-90%, no void-correlated geometry). DECISION: execute the
pre-registered A_ex with this subsample; stat error inflates ~1.44x;
every other protocol element unchanged (voids, cuts, gates, bias prior,
census side, compute-A_ex-last). If the server heals, the full-file
rerun is a confirmation, not a second chance. Label remains:
PRELIMINARY — mock gate deferred, +/-~0.12 sys.

## A_EX UNBLINDED (2026-12-28) — number delivered, QUARANTINED by the
## pre-registered scrutiny protocol
RESULT (47% source subsample, deviation note above):
  amplitude ratio obs/pred = 3.356 +/- 0.361 (stat)  [label: PRELIMINARY
  — mock gate deferred; +/-0.12 quoted sys covers b/point-z/template only]
NUMERATOR SOLID: textbook stacked ΔΣ (interior -1.3 h Msun/pc^2 at
0.7Rv, zero-crossing 1.25Rv, ridge beyond) — absolute scale in the
published DES-void ballpark; per-z-bin interiors consistent
(-3.3/-2.9/-3.1e-4).
SCRUTINY (pre-registered, run before any claim):
  Rv<40: 3.80+/-0.41 | Rv>=40: 4.21+/-0.76 | z-bins consistent at raw
  gt level | b+/-0.15 moves ratio only +/-9%.
  -> the x3.4 is GLOBAL and scale/z-independent = calibration factor on
  the census->DeltaSigma slab denominator, the same disease that
  quarantined A_out=2.15 (pros with 3D de-projection get ratio~1 on
  comparable data). Taken literally the number sits ~25x ABOVE the
  theory's own registered ceiling (1.10) — it would falsify the window,
  not support it; no post-unblinding story changes.
VERDICT: A_ex remains UNMEASURED at the percent level by this run.
The membrane window (1-10%) lies far beneath this pipeline's
calibration floor (stat alone 36%). Pre-registration's own forecast —
"clean kill likely needs Y3/Euclid" — confirmed by execution.
PATHS: (1) MICE mock gate via CosmoHub (account needed) — the one
instrument that calibrates the denominator; (2) full 3D de-projection
modeling v2; (3) Y3/Euclid-scale rerun. NCSA full-file rerun = numerator
confirmation only.

## AUDIT CORRECTION (2026-12-28, user demanded recheck — BEFORE the MICE
## mock job returned; timestamp matters)
Found: census->Sigma conversion mixed conventions — physical numerator
(Sigma_crit from angular-diameter distances) vs comoving denominator
(rho_m0 * L_com * delta), omitting the (1+z)^2 density-projection
factor (~2.14 at zbar=0.46).
CORRECTED UNBLINDING: ratio = 1.566 +/- 0.169 (stat) +/- ~0.12 (sys
quoted; slab/template residual NOT included — that is what the mock
gate measures). A_ex = +0.57 +/- 0.17 (stat), same label: PRELIMINARY,
mock gate pending.
Reading: nominally 3.3 sigma above unity, but the un-quantified slab-
shortcut systematic (vs full 3D de-projection) plausibly spans the
remaining 1.3-1.6x; the pros' published ~1.0 on comparable data stands
as the prior. The number is now INSIDE the regime where the mock gate
genuinely decides, rather than outside any sane window. The 3.36 entry
above is VOID — superseded by this audit.
### DIFFERENTIAL VERDICT (2026-12-28): D = 1.15 — the excess is SHARED
### CALIBRATION, not void physics
R_gg = 1.366 (recipe under-predicts around GALAXIES by the same
character); R_void = 1.566 +/- 0.169.
DOUBLE RATIO D = R_void/R_gg = 1.146 +/- ~0.12(stat) +/- ~0.10(sys:
r!=1, nonlinear bias at 2-3 Mpc/h, range mismatch).
Per the registered rule: D consistent with 1 -> the void excess is the
recipe's common calibration debt (C ~ 1.37, now MEASURED internally on
the gg anchor), not emptiness-specific physics.
INTERNALLY-CALIBRATED RESULT:
  A_ex = D - 1 = +0.15 +/- 0.17  — consistent with ZERO void excess.
  The 1-10% membrane window remains unresolved (needs sigma ~ 0.03);
  the 57%-excess story is dead; the 3.4x story died this morning.
REGISTERED FORECAST for the MICE mock (still pending, still blind to
us): the gate should print C ~ 1.3-1.45. If it prints ~1.0 instead,
the internal gg-anchor and the mock disagree -> systematics war.

## HETEROGENEITY TEST (user's amendment, 2026-12-28: "the influence may
## not be uniform" — the ch11 void-to-void variance signature, lensing
## currency). REGISTERED: standard = per-void amplitude scatter equals
## shape-noise prediction (+10-20% LCDM profile scatter); membrane-
## heterogeneous = EXCESS variance; also sky-patch map of A_ex(void)
## and R_gg(gal) — foreign-web texture varies by region, calibration
## does not. Variance verdict needs excess >> noise; patch map is
## exploratory/visual.
### HETEROGENEITY RESULT (2026-12-28): no detectable non-uniformity
Per-void amplitudes (N=2,115 with finite noise estimates): noise-scaled
distribution hugs the pure-noise Gaussian; chi2/dof = 0.79 -> zero
excess void-to-void scatter (sensitivity caveat: per-void noise ~ +/-10
amplitude units — only wild lumpiness excluded; window-level per-void
variation far below reach).
Sky patches (8): amplitudes 0.69-3.33; dramatic under shape-noise-only
errors, but adding line-of-sight cosmic-variance noise -> chi2/dof ~
1.8, p ~ 0.08 — not significant. Patch 5 (A=3.33+/-0.47 shape-only)
noted for future-data memory, no claim. Figure:
scratchpad/heterogeneity.png. The user's ch11-variance signature stays
OPEN below current sensitivity, not disfavored.
### MOCK GATE v1 (2026-12-28): FAILED OWN SANITY CHECKS — inconclusive,
### not evidence. 374 deg2 patch yielded only 136 usable centers; the
### stacked profile was bin-to-bin noise (no coherent void shape); the
### fit output (C=-1.5) is meaningless under the debug-never-reinterpret
### rule. Forecast (1.3-1.45) remains UNTESTED.
### CORRECTIVE: second CosmoHub order submitted — 45x45 deg quadrant
### (~1,823 deg2, ~5x area, ~30M galaxies expected, same columns).
### Gate v2 requirements: >=1,000 centers, center-finder upgrade
### (adaptive radius), profile sanity gate BEFORE any ratio is read.
### MOCK GATE v3 (2026-12-28): sanity FAILED again — autopsy complete,
### cause identified, v4 scoped as real work item
v3 adaptive radii found genuinely deep census voids (delta -0.25..-0.41)
but the growth rule "radius where density recovers to 0.6 nbar" SELECTS
void-in-cloud systems (fast recovery = wall-encircled pockets): lensing
around them is positive at all radii (walls dominate; far field +1.4
instead of 0) and only small-Rv survivors passed (47/127/405 centers).
LESSON LADDER: v1 starved (too few centers); v2 smeared (fixed radius);
v3 inverted selection (recovery criterion = clouds, not voids).
CONCLUSION: a transferable mock gate REQUIRES a VIDE-faithful watershed
finder on the 3D mock slabs + matched selection function — a scoped
engineering task (gate v4), not an evening hack. The professionals'
equivalent is collaboration-grade for good reason.
STANDING A_EX VERDICT (unchanged, and independently calibrated): the
internal galaxies-anchor differential D = 1.146 -> A_ex = +0.15 +/- 0.17
— consistent with zero; membrane window 1-10% untested below noise.
Forecast C ~ 1.3-1.45 remains sealed for gate v4.
