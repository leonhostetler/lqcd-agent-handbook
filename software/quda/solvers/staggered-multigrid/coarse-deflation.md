---
title: Staggered-MG coarse deflation guidance
summary: Corpus-scoped coarse-spectrum calibration, filter-window feedback, restart diagnostics, and solve-count-based deflation scheduling.
scope: [software:quda, software:milc, solver:multigrid, fermion:staggered]
load_when: Configuring or diagnosing the coarsest staggered-MG eigensolve, deflation window, requested vector count, or mass-dependent deflation schedule.
evidence: experiment
sources:
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/eigensolve_quda.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/eig_block_trlm.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/eigensolve_quda.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_cg_quda.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_ca_gcr.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp
  - operator's screened tuning records
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multi_blas_quda.hpp#L65-L124
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/eigensolve_quda.cpp#L865-L900
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/eig_block_trlm.cpp#L551
observed: "2026-10-07"
observed_on:
  software:
    quda:
      commit: 1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1
      branch: develop
    milc:
      commit: 6b9b8a06eec5746187bbfd197eac2629ab8d8e72
      branch: develop
---

# Staggered-MG coarse deflation guidance

Coarsest-level deflation is an eigensolver setup investment followed by a recurring
coarse-solve effect. Configure it from the executed hierarchy, measured spectrum,
eigenvector quality, compatible reuse count, and target workload. Do not copy a bare
coarsest deflation count — `nvec 3` in a four-level MILC parameter file, `nvec 2` in a
three-level one, `nvec 4` in a five-level one — or a mass switch from another ensemble.

All numerical bands and fitted constants below belong to the named
`perlmutter-a100-staggered-mg-2024-2026` retrospective. Its
[`calibration manifest`](calibration.md) defines the 49-cell fit population, ensemble
support, literal MILC input-mass convention, relevant precision, and exclusions.
Values outside that declared envelope are probes, not validated predictions.

**This page is the staggered-multigrid layer only.** Behaviour shared by every QUDA
eigensolver caller — the supported solver families and search-space invariants, Chebyshev
window semantics, the completion-only printing rule, the deflation-application log forms,
the recipes for establishing a filter window, and the block-variant diagnostics — lives in
[`../eigensolver.md`](../eigensolver.md). Read it first; this page adds only what is
specific to the coarsest level of a staggered MG hierarchy.

**Parameter spelling on this page is the MILC multigrid parameter file's.** Its
`deflate_`-prefixed keys are parsed by the MILC interface and copied into that level's
`QudaEigParam`; the prefix is not a QUDA field name and does not transfer to other
deflation entry points, including MILC's own non-multigrid path. The
[`entry-point mapping table`](../eigensolver.md) gives the four spellings.

## Which coarse solvers support deflation, and how one disables it silently

Deflation is not available for an arbitrary coarse solver, and one setting turns it
off without failing. Establish both before tuning a window or a vector count.

**Supported set.** `multigrid.cpp` accepts coarse-level deflation for `CGNR`, `CA_CGNR`,
`CGNE`, `CA_CGNE`, `GCR`, `CA_GCR`, and `BICGSTABL`, and errors out for anything else.
A coarse solver outside that set is a configuration error, not a quiet no-op.

**Two supported solvers deflate against the same operator family.** `CGNR` delegates to
the inner CG, which constructs its deflation space against the eigen-operator; `CA_GCR`
under `QUDA_EIG_TR_LANCZOS` or `QUDA_EIG_BLK_TR_LANCZOS` constructs it against `MdagM`.
The practical consequence is that **a persisted coarse eigenspace survives a
`cgnr` <-> `ca-gcr` change**, which is what makes that comparison affordable: the
eigenspace is loaded rather than rebuilt.

**The hazard.** For any other `eig_type`, `CA_GCR` constructs the deflation space against
the plain operator and then sets `deflate = false`. It inspects the space and **silently
turns deflation off.** The run completes normally, the eigenspace is simply unused, and
the symptom presents as a hierarchy-quality collapse rather than as a configuration error.

**Actionable check.** Whenever a CA-type coarse solver is configured with deflation, assert
that the applied vector count equals the requested count on **every** coarsest-level
invocation, and that the line appears at all — its absence is the signature of the
silent-disable branch above. The literal `Deflating <N> ...` forms, the reason the two
wordings are not the same quantity, and the per-invocation rule are on the
[`general eigensolver page`](../eigensolver.md). At the coarsest level of a four-level
hierarchy the line is prefixed `MG level 3 (GPU):`. Do not infer from a clean exit that the
eigenspace was applied.

**Evidence label.** The supported set, the operator families, and the disabling branch are
read from source at the observed revision. The supported branch has been confirmed at
runtime by the count check above; **the silent-disable branch has not been observed here**,
because the settings in use were on the safe branch. Treat it as a source-derived
hazard with a cheap runtime guard, not as a measured failure.

## Predict, then verify, the requested spectrum

The corpus fit for the largest requested coarse eigenvalue is

```text
eval_max                 = A * coarsest_vector_density^alpha + (c * m)^2
coarsest_vector_density  = coarsest_deflation_count / coarsest_global_volume

A        = 0.0585
alpha    = 1.551
```

The joint fit has 11.9% RMS and 20.4% p90 relative error over
`coarsest_vector_density = 0.022...0.250` vectors per coarsest site and
`m = 0.000569...0.01555`, all four-level, in the calibration manifest's literal MILC
input-mass convention. The coefficient `c` is ensemble-specific: it was `10.74` and `8.00` on the
two fitted ensembles, specifically `c(0.04 fm) = 10.74` and `c(0.06 fm) = 8.00`. On a
new ensemble, estimate it at two or more heavy-mass probes
from `c_i = sqrt(max(eval_max - A*coarsest_vector_density^alpha, 0))/m_i` while holding
the hierarchy fixed.
Agreement among the probes is an applicability check; do not transfer either fitted
value.

The shared exponent and coefficient are an empirical prior, not a source law. Changing the
near-null count on the level above the coarsest — `nvec 2` in a four-level MILC parameter
file, `nvec 1` in a three-level one, `nvec 3` in a five-level one — invalidates `A`, because
the calibration cannot
distinguish `coarsest_vector_density` from the fraction of the full coarse colour space.
Refit rather than extrapolate. In all cases, compare the prediction with the run's printed
`eval_max`; a large, one-sided mismatch can indicate a partially delivered eigenspace
instead of a new spectral law.

## Set `deflate_a_min` by feedback

The Chebyshev filter separates eigenvalues least effectively near its window edge.
`deflate_a_min` must exceed the largest requested eigenvalue, with enough margin that
the upper requested vectors are not left at that weak-discrimination edge.

**A window below the largest requested eigenvalue causes non-convergence, not merely poor
vectors**, and a non-converging eigensolve prints no spectrum at all. Both are general
eigensolver behaviour and are stated with their consequences in
[`../eigensolver.md`](../eigensolver.md); the point to carry here is that
`deflate_a_min` is the MILC multigrid spelling of that window, and that it should be the
**first** hypothesis when a coarsest eigensolve fails to converge — before setup-cap,
spectrum, or vector-count analysis.

In seven controlled four-level ladders at one fitted spacing, raising the margin within
`1.6x...14.5x` improved the coarse-vector residual in every ladder and usually increased
the restart count. The direction is established only over that scanned range; the
optimum was not located. Treat margins near or below `2x` as a corpus warning, not a
universal lower bound, and do not describe the combined evidence as an `8x...26x`
optimum.

**The direction also holds at three levels and over a much wider span.** A separate
five-point ladder on a three-level hierarchy at a coarser spacing, at fixed `deflate_n_kr`
and `deflate_poly_deg`, improved the worst coarse-eigenvector residual monotonically from
a margin of roughly `2x` out to two orders of magnitude — **with the measured spectrum
unmoved**, so the gain is filter quality rather than a different set of eigenvalues being
found. That widens the scanned range considerably and adds a second level count, and it
still does not locate an optimum. Evidence: empirical, one ladder, one ensemble.

**Below the fitted range there is a floor where the coarsest level stops paying at all.**
The joint fit above is calibrated over `coarsest_vector_density = 0.022...0.250`, and that
lower end is where the *fit* stops, not where the *usefulness* stops — the two are easy to
conflate. On one three-level hierarchy, requests near an order of magnitude below that
floor left the coarsest solve unable to contract, with outer iteration counts staying high
**regardless of how the eigensolver was tuned**. That is the deflation-side companion to
the adequacy result in [`hierarchy-and-setup.md`](hierarchy-and-setup.md): setup-side
eigensolver knobs cannot repair a coarsest level that has too little to work with, whether
the shortfall is in grid size or in requested vectors. Treat a density far below the fitted
floor as a candidate to measure, never as a cheap setting to adopt on the strength of
the fit. Evidence: empirical, one ensemble, three levels; the numerical floor is not
portable and no threshold is asserted.

**Re-derive `deflate_a_min` from a measured `eval_max` on every hierarchy that moves the
coarsest operator** — its volume, its coarse colour, the mass, or the operator itself.
Carrying one value across a scan does not hold the margin fixed; it lets the margin **walk**.
`eval_max` rises with `coarsest_vector_density` by the fit above, so a fixed numerator over a
rising denominator falls monotonically toward the weak-discrimination edge. In one scan the
margin drifted from roughly `2.7` to below `1.8` with no parameter having been deliberately
changed — the scan itself moved it.

**What re-deriving buys is vector quality, not iteration count.** On two classes it cut the
worst delivered coarsest-vector residual by about half while the outer iteration count moved
within a few percent. Do not expect a re-derived window to shorten the solve; expect it to
make the delivered vectors worth deflating with.

**On the colour axis the same drift is a convergence failure, not a quality regression.** A
coarse-colour change moves `eval_max` too, and carrying the window across one produced a
recorded eigensolve of sixty restarts that delivered **zero** of its 1024 requested vectors.
Re-deriving the window fixed it. That is the same non-convergence mode as a window below the
largest requested eigenvalue, reached by drift rather than by a mis-set value — which is why
it is worth checking after a change nobody thought of as touching the window. See also
[`tuning.md`](tuning.md) on why a coarsest-defining near-null count change is never a
one-variable move.

Use the [`observable extraction contract`](diagnostics.md#observable-extraction-contract)
so `eval_max`, `coarsest_res_max`, and restart counts refer to one delivered eigensolve
event.
Then use this loop:

1. predict `eval_max` inside the fitted envelope or obtain it from a cheap probe;
2. choose an explicit trial margin and hold the other eigensolver controls fixed;
3. record printed `eval_max`, `coarsest_res_max`, convergence state, and TRLM restarts;
   and
4. move the window edge based on vector quality and restart behavior, then remeasure.

Solve time alone did not resolve the window-edge direction in the corpus and is not the
quality objective for this scan.

### Establishing `deflate_a_min` when the coarse spectrum is unknown

Use the two methods and the choosing table in
[`../eigensolver.md`](../eigensolver.md) — a small accelerated probe fitted over its whole
delivered prefix, or a conservative window at the full count whose vectors are keepers —
together with their failure modes. Both keep acceleration on and are easier to read at
`deflate_block_size 1`.

What is specific to this level: the spectrum law above is the curve to fit in Method A, so
the reach of an extrapolation is set by its exponent, and `coarsest_vector_density` rather
than a bare coarsest deflation count is what transfers between hierarchies. A fully
delivered sibling spectrum at a different coarse colour is usually the better ratio source
than a short prefix at the same one.

## Prefer a preconditioned coarsest operator for the eigensolve

Where the coarsest eigensolve can be posed on either the preconditioned or the full
operator, the preconditioned form has been the better choice on both axes at once rather
than presenting a trade-off. In a matched pair the full-operator eigensolve **peaked
higher in device memory and delivered only a small fraction of its requested prefix** after
substantially more restarts, while the preconditioned control delivered the complete
requested prefix in fewer restarts. The storage side follows from the object layer in
[`../staggered-memory.md`](../staggered-memory.md): the full operator carries the larger
field.

**Actionable consequence.** Do not treat the full-operator form as a neutral alternative
worth a trial slot, and in particular do not reach for it when the preconditioned
eigensolve is delivering short — a short prefix there is partial delivery to be diagnosed
with the chains in [`diagnostics.md`](diagnostics.md), not a reason to change operator.

**Scope and evidence.** Empirical, one ensemble, three levels, two runs; magnitudes are
withheld because the transferable content is that both axes moved the same way, and the
sizes are hierarchy-specific. Invalidated by a change in the terminal operator
implementation or in deflation-vector precision.

## Deflation's recurring gain arrives as iteration count, not as cheaper iterations

In a matched deflated/undeflated pair the recurring solve speedup decomposed with the
**large majority of the log gain carried by the reduction in outer iteration count**, and
only a minor part by a lower cost per outer iteration. Mechanically that is what deflation
is for: removing the low modes shortens the outer Krylov recurrence, and it does not make
an individual cycle cheaper.

**This is the one place where an iteration count is the right thing to look at, and it
does not license the general habit.** For a *deflation* change, the iteration term is
where the benefit lives. For a **V-cycle work** change it is not, and reading across is
the documented failure: recurring cost is `outer iterations x per-iteration cost`, neither
factor predicts the product, and measured candidates have gone both ways — see the
cost-versus-convergence rule in [`tuning.md`](tuning.md). **Report the per-iteration cost
alongside the count even here**, so the decomposition is visible rather than assumed.

**Scope and evidence.** Empirical, one matched pair, one ensemble, three levels; the split
is quoted as a dominance rather than a ratio because a single pair does not fix a
magnitude. Invalidated by a change of terminal solver cap or tolerance, level-1 smoother
cap, blocking, mass, level count or ensemble.

## Tune the joint eigensolver channel

`deflate_poly_deg`, `deflate_a_min`, and `deflate_n_kr` all affect the number of TRLM
restarts. Use that restart count as their joint observable instead of assigning three
independent optimum values.

**A joint quality observable is not a cost observable.** Restart count orders these three
knobs for vector quality; it does not order them for eigensolve time, and the two orderings
can disagree. In one measured ladder, raising `deflate_n_kr` cut restarts by more than half
and setup time by about `13%` **at unchanged worst-vector residual**, paying roughly a
gigabyte of extra device memory for the larger search space. Reaching a similar restart count
by raising `deflate_poly_deg` instead moved wall time the other way. **To cut eigensolve cost
at fixed vector quality, raise `deflate_n_kr`; do not read a restart reduction as a saving
until the wall time is measured.**

**Do not shrink the requested vector count to save eigensolve time.** TRLM wall time grows
**sublinearly** with the requested coarsest deflation count, so the cost per delivered vector
*falls* as the request grows over the measured range. Worse, a request too small for the
spectrum costs more per delivered vector than a larger one, because the solve thrashes
restarts trying to separate vectors the filter cannot resolve — one measured small request
spent several seconds per delivered vector against a fraction of that for a request an order
of magnitude larger. Size the request from the spectrum and the memory budget, never from a
wish to shorten the eigensolve.

The corpus reference band is `4...9` restarts, fitted at four levels. One or two restarts
were a warning for worse `coarsest_res_max` across the spacings sampled by that fit.

**That direction did not reproduce in a later population, and the warning should be read
as unconfirmed outside its fit.** Across 22 completed coarsest eigensolves at 0.09 fm
spanning three- and four-level hierarchies, the eight rows at one or two restarts gave
`coarsest_res_max` of `6.3e-05...3.4e-04` — at or below the corpus middle-band reference —
while the five rows at five or six restarts gave `2.0e-04...3.3e-03`. **The contrast is
not clean and does not overturn the warning:** the two worst residuals both come from a
single class that was later retired, and with those excluded the two groups overlap. Read
this as a flag for a controlled one-parameter check before relying on the low-restart
warning at a new spacing or level count, not as a refutation. The
upper side is asymmetric: ten or more restarts were benign in one fitted population and
accompanied failed convergence in another. Above the reference band, inspect
`coarsest_res_max`, the convergence prefix, and whether `deflate_max_restarts` was reached;
do not declare failure from the count alone.

`deflate_block_size` belongs in this channel too, and the page previously omitted it. It is
the MILC multigrid spelling of the eigensolver's `block_size`: **source-exact**, the MILC
interface selects block TR Lanczos when `deflate_block_size > 1` and plain TR Lanczos
otherwise, so one key silently chooses between two code paths. `1` or unset is plain TRLM.
The general consequences — that the block variant prints its restart summary only when the
eigensolve finishes, and that the sawtooth reconstruction is a fallback rather than an
equivalent source — are in [`../eigensolver.md`](../eigensolver.md).

**What is specific to this level is the cost, and it is not source-derived.** Block TRLM
appears to require substantially more **autotuning** for a small performance gain, so on a
cold tunecache it can consume the walltime the coarsest eigensolve itself needs.
**Default to `1`**, and reserve a larger block for later-stage performance tuning or
benchmarking, once the cache is warm for that terminal shape **and** coarse colour — the two
are separate cache identities, as
[`../../internals/autotuning.md`](../../internals/autotuning.md) records. **Evidence label:
operator experience plus one uncontrolled observation** — a cold-cache run at a large block
size accumulated a full coarse-operator retune and was cut off mid-eigensolve. The
controlled pair has not been run. Mechanism-plus-caveat, never a fitted band.

**That warm state is paid once per coarsest grid, coarse colour and block size, not once per vector
count.** `[source]` at `c1224c58`: the multi-BLAS kernels the eigensolver calls carry in their tune
key the coarsest local volume, the coarse colour, the precision and the block size, and also the
sizes of the two vector sets in the call (`Nxz`, `Nyw`). The MILC interface sets `batched_rotate =
0`, so the rotation of the Krylov space is one block `axpy` over all kept vectors, which multi-BLAS
bisects until each piece fits an instantiated width. Those widths follow the running kept count, so
a new requested count, Krylov size or mass brings only a few new widths. `[observed]` once: after
one block-8 eigensolve at one vector count and Krylov size had warmed the cache from cold, adding
about 1 800 rows, the first block-8 eigensolve at a different count and Krylov size on the same
coarsest grid and colour added five. All five were multi-BLAS `caxpy` widths. Each later mass added
between none and sixteen more, all multi-BLAS kernels. So a warm-up invocation for a new vector
count is not needed. Do expect a few small retunes in later setups, and write any warm-state rule to
tolerate them ([`../../../../conventions/measurement.md`](../../../../conventions/measurement.md)).

The retrospective `deflate_poly_deg` solve-side slowdown has no established mechanism.
It is excluded as a tuning rule. Adjusting polynomial degree to move the restart count
is supported; predicting recurring solve performance from that incident is not.

## Derive a deflation schedule for the workload

At every sampled mass and `coarsest_vector_density`, measure a matched deflated and
undeflated candidate
with the same hierarchy, stack, tolerances, and reuse contract. Let

```text
Delta I = deflated setup investment - undeflated setup investment
Delta R = deflated recurring cost - undeflated recurring cost.
```

When `Delta R < 0`, the positive crossover is `Nstar = Delta I / -Delta R`. Enable the
coarse eigenspace only when the declared compatible solve count exceeds that measured
crossover and memory remains feasible. When `Delta R >= 0`, that pair provides no
positive performance crossover.

Write the resulting schedule as `coarsest_vector_density(m)` and derive the actual integer
coarsest deflation count from the selected `coarsest_global_volume`. A bare mass threshold
does not transfer, and two runs at one mass do not justify interpolation across an
unmeasured mass range. No corpus timing, crossover, or switch-point value is a public
default; measure all of them on the target workload.
