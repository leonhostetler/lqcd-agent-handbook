---
title: QUDA staggered solver memory and capacity accounting
summary: Source-exact field sizes, evidence-tiered CG and multigrid high-water estimates, integrated decomposition search, and capacity decision rules.
scope: [software:quda, software:milc, fermion:staggered]
load_when: Sizing or diagnosing device and host memory for plain CG, deflated CG, or staggered multigrid; or finding rank decompositions under a machine-scoped node limit.
evidence: experiment
sources:
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/quda_internal.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/color_spinor_field.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solve.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_cg_quda.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_gcr_quda.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_ca_gcr.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/gauge_field.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/dirac_coarse.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/lattice_field.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/targets/cuda/malloc.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L341-L366
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L437-L471
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/staggered_kd_build_xinv.cu#L151-L193
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/gauge_field.cpp#L1232-L1239
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L190
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L737-L772
  - operator's screened tuning records
  - operator's screened Horizon benchmark campaign records, 2026-10
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/targets/cuda/malloc.cpp#L641-L650
observed: "2026-10-07"
observed_on:
  software:
    quda:
      commit: 00c7ef33dacadfb94860e3ca1cc06862926182dc
      branch: develop
    milc:
      commit: 6b9b8a06eec5746187bbfd197eac2629ab8d8e72
      branch: develop
---

# QUDA staggered solver memory and capacity accounting

Use this page in two layers. The source layer computes individual current QUDA field
allocations. The empirical layer estimates solver high-water counters from a retrospective
MILC/QUDA staggered-solver corpus on Perlmutter A100 GPUs. The second layer is valuable for
planning, but it is not a source invariant and does not become one by being packaged in a
calculator.

The companion tool is [`../../../tools/quda-staggered-memory.py`](../../../tools/quda-staggered-memory.py).
Its JSON output separates source geometry, calibration scope, extrapolation warnings, and
capacity advice. Prefer its `mg-fit --global ... --ranks ...` interface: it derives the
local lattice and partitioned directions, emulates QUDA's block adjustment, and feeds the
effective blocks directly into the memory model. This removes the error-prone manual
handoff. Use
[`../../../tools/quda-staggered-decomposition.py`](../../../tools/quda-staggered-decomposition.py)
when only the source legality and coarse-grid metrics are needed.

## Keep the counters separate

At `endQuda`, current QUDA reports several allocation high-water marks. They are maxima of
the running allocation totals, not live memory at exit:

- `Device memory used` tracks ordinary device allocation;
- `Pinned device memory used` tracks a disjoint device communication-buffer category;
- `VMM pinned device memory used`, printed from merge `200cc07d5` (PR #1667), tracks a further
  disjoint category used by the multi-node NVLink path; a parser written for the earlier list
  must not fold it into either line above;
- `Page-locked host memory used` tracks pinned host allocation; and
- `Total host memory used >= ...` includes another host category but explicitly remains a
  lower bound on all process memory.

Add the first two, and on a multi-node NVLink build the third, before comparing QUDA-visible use
with device capacity. Do not add a
communication-pool estimate to a measured `Pinned device memory used`; that would count it
twice. Scheduler `MaxRSS` includes the application, MPI, runtime, libraries, and untracked
allocation, so it is not interchangeable with a QUDA host counter.

**The device counter carries two systematic corrections, and they run in opposite directions.**
QUDA's pool can charge a live allocation far more than it requested, which the counter includes
and the field arithmetic below does not; and every allocation is rounded up to the driver's
granularity, which the counter excludes because it records requested bytes. A residual between a
computed total and a measured high-water mark is therefore not automatically an error in these
formulas, and a saving modelled inside a pooled object may not be recoverable at all. See
[`../internals/device-memory-pool.md`](../internals/device-memory-pool.md).

All formulas below are per rank. `V0` is fine **local** volume. Local shape matters even
at fixed volume because communication storage scales with partitioned surfaces.

## Source-exact object layer

For QUDA `c1224c588`, native unreconstructed gauge storage follows

```text
stride = V / 2 + pad
Ninternal = 2 * Ncolor^2
bytes = 2 * align128(site_dim * 2 * stride * Ninternal * precision / 2)
```

where `site_dim` is 1 for scalar, 4 for vector, 6 for tensor, 8 for coarse, and
16 for Kähler–Dirac-inverse geometry. Current native color-spinor storage follows

```text
raw = site_subset * (V / 2) * Ncolor * Nspin * 2 * precision
raw += site_subset * (V / 2) * 4        when precision is below single
bytes = site_subset * align128(raw / site_subset)
```

with `site_subset` one for a parity field and two for a full field. For a native coarse
link field, the padding used by `DiracCoarse` is twice the largest checkerboarded local
surface. These formulas include field padding and alignment but exclude shared
communication buffers, allocator reservation, peer/runtime state, and every other live
field. Their accuracy is exact only inside that object contract and source revision.

Examples:

```bash
python3 "$LQCD_HANDBOOK/tools/quda-staggered-memory.py" spinor \
  --local 36 36 24 32 --ncolor 3 --nspin 1 --precision single \
  --subset parity --count 2048

python3 "$LQCD_HANDBOOK/tools/quda-staggered-memory.py" gauge \
  --local 6 6 6 8 --ncolor 128 --precision half --geometry coarse \
  --coarse-pad
```

The first command is a retained-vector field allocation, not the eigensolver setup peak.
The second is one native coarse field, not the complete coarse operator.

## Named empirical calibration

The fit commands use calibration `perlmutter-a100-staggered-2024-2026`. The
[`staggered-MG calibration manifest`](staggered-multigrid/calibration.md) defines the
shared operator, machine, hierarchy, ensemble, and convention scope. Memory-specific
populations, errors, build sensitivity, and exclusions live beside the constants in
[`quda-staggered-memory.py`](../../../tools/quda-staggered-memory.py). These are planning
models, not source invariants; inspect both records when applying or updating a fit.

**The error direction is not shared across solvers, so do not carry one solver's bias to
another.** On one workload the plain-CG device estimate **under**-predicted the measured
high-water by roughly a third, while the single matched three-level MG point ran the other
way and **over**-predicted by about a tenth. Treat a CG device estimate as a **lower bound**.
Treat an MG device estimate as **neither bound** until a matched-phase measurement exists on
the target.

That MG over-prediction is weak evidence and must not be read as headroom: it came from a
warm run whose measured peak fell in the steady solve while the model's winning term was a
setup phase, so the two numbers describe different moments. It is one point, phase-mismatched,
and it is **not** licence to shave a cold setup-phase prediction — where the model's known
failure is the opposite direction, below.

For MG, inspect `prediction_assessment.tier` before using the number:

- `calibrated-envelope-current-code` means every checked machine, hierarchy, precision,
  geometry, block, and vector component is inside the recorded calibration envelope. It
  is a reliable screening prediction with the published error, not a runtime guarantee.
- `caveated-extrapolation` means the source formulas still produce a planning estimate,
  but at least one component leaves that envelope and no combined empirical error bound
  applies.
- `unvalidated-structural-extrapolation` is used for two-, three- and five-level
  hierarchies. These paths have never been measured and always emit a loud warning.

The current-code KD correction remains a separately declared one-point extrapolation even
inside the first tier. A final candidate must still be measured on its target stack.

For `mg-fit` JSON, top-level `evidence` is the actual prediction tier above, while
`model_basis` records `corpus-calibrated-with-source-geometry`. Thus an
`--machine other` result says `evidence: caveated-extrapolation` instead of inheriting a
calibrated label. The `detail.phase_model_evidence` string describes whether the
two-, three-, four-, or five-level phase structure has empirical support; it does not claim
that every four-level candidate is inside the calibration envelope.

### Plain CG

For this calibration,

```text
QUDA Device high-water ~= 616.2 MiB + 3003 B * V0
QUDA host high-water   ~= 625.2 MiB + 5014 B * V0
```

These coefficients were fitted to the named Perlmutter A100 corpus. See the companion
script for the fit population, observed errors, build sensitivity, and exclusions.

**Expect it to under-predict on a QUDA that contains `01c0fb883` when the pool is on and the same
process builds its links.** `[inferred]` Since that commit, gauge ghost buffers capture the link
build's cached blocks (open upstream defect, see the warning in
[`../internals/device-memory-pool.md`](../internals/device-memory-pool.md)). The fit behaves as a
pre-commit fit. It reproduced one 27-node HISQ CG peak measured on a pre-commit build to within a
fraction of a percent. The same placement on a post-commit build did not fit the 40 GB device with
the pool on, and did fit with the pool off or with a flush after the link build.

```bash
python3 "$LQCD_HANDBOOK/tools/quda-staggered-memory.py" cg-fit --local 36 36 24 32
```

The command excludes the separately reported communication pool and does not predict
scheduler RSS.

### Plain-CG active batch width

For current unsplit mixed-precision MATPC/direct-PC CG, the source-derived device
increment from active batch width `w0` to `w` is

```text
Delta D_CG(w; w0) = (w - w0) [
    5 C_pc(V0, 3, 1, P_precise)
  + (Np + 4) C_pc(V0, 3, 1, P_sloppy)
]
```

`C_pc` is the source-exact parity `ColorSpinorField` allocation and `Np` is
`solution_accumulator_pipeline`. The five precise fields are interface `b`/`x`, CG
`r`/`y`, and the precise operator temporary. The sloppy set is `p`, `Ap`, the mixed
residual, `Np` search-direction fields, and the sloppy operator temporary.

The public command intentionally exposes only the audited current profile: double
precise, half sloppy, and `Np = 1`. In that profile the law reduces to

```text
Delta D_CG(w; w0) = (w - w0) * 160 B * V0.
```

```bash
python3 "$LQCD_HANDBOOK/tools/quda-staggered-memory.py" mrhs-cg-delta \
  --local 36 36 24 24 --reference-width 1 --width 3
```

Here `w` is the number of right-hand sides in one `qudaInvertMsrc` call — the source count
of one MILC block solve, not the application's total — since QUDA applies no further
batching on the CG path; the multigrid parameter file's `block_solver_batch_size` does not
reach it. Three matched Perlmutter A100 width-1 to width-3 cells, spanning a factor of 10.7
in local volume, validate the per-additional-RHS device term to at most 0.04%. One cell
records QUDA `d61517229`; the relevant field structure remains at the current `c1224c588`
anchor. The other two cells widen the geometry check but omit their source revision. Older
unversioned cells form a different source/path regime and are excluded rather than fitted
into this law.

This is an increment to add to an appropriate one-RHS device estimate, not a replacement
base fit. It excludes deflation-space storage, equal-precision alias changes, other
inverters, heavy-quark residual workspaces, split grid, and whole-process RSS. The
matched cells did not establish any width term for QUDA's pinned-device, page-locked
host, or total-host counters.

### Deflated CG

A single-precision staggered color vector on one parity has logical payload

```text
3 colors * 2 real components * 4 B * V0 / 2 = 12 B * V0.
```

For `n_ev` resident vectors, the observed incremental model was

```text
device increment ~= 1.03 * n_ev * 12 B * V0
host increment   ~=        n_ev * 12 B * V0.
```

The multiplier was fitted to retained-space results in the named Perlmutter A100 corpus;
the companion script contains the population and observed errors. In the observed
file-backed workflow, size for the resident vector count in the file, not only the count
selected for projection.

```bash
python3 "$LQCD_HANDBOOK/tools/quda-staggered-memory.py" deflated-fit \
  --local 36 36 24 32 --vectors 2048
```

This estimate does not include a larger active eigensolver search basis, a second
preserved parity space, double-precision vectors, the plain-CG production-width
increment above, or
whole-process RSS. Add or measure those according to the executed lifecycle.

## Staggered-MG high-water model

The model is a maximum over allocation phases rather than a sum over every object:

| MG levels | Included phases | Evidence |
|---|---|---|
| 4 | A: near-null generation; B: level-2 build; C: level-3 build | corpus-calibrated |
| 3 | A and B, with estimated deflation on the larger level-2 grid | **never empirically validated** |
| 2 | KD resident state only, plus an optional estimated deflation term | **never empirically validated** |
| 5 | A, B and C as at four levels, with C holding the level-3 near-null set instead of the eigenspace; then E: level-4 build, with the estimated deflation on the level-4 grid (D names the post-setup phase below, which is not inventoried at five levels) | **never empirically validated** |

This matters operationally. If A wins, changing aggregation may not change the peak at
all. If B wins, block size, level-2 volume, coarse color, and MMA copies are directly on
the capacity path. A field inventory added without lifetimes overstates phases that never
coexist and can still miss the real peak phase.

**A fourth candidate exists and is reported beside these three, not folded into the maximum:
phase D, the resident hierarchy plus the width-1 solve workspace.** See "Phase D" below.

**The winning phase decides whether the coarsest deflation count is visible at all.** The
coarsest eigenspace
is carried in exactly one phase — A at two levels, B at three, C at four, E at five — and the
four-level term is sized by `max(nvec 2, nvec 3)`, the five-level one by `max(nvec 3, nvec 4)`.
When another phase wins, or when the deflation count is at or below the coarse colour above it
(`nvec 3 <= nvec 2` at four levels), the reported total is **flat in the deflation count** and its
headroom is not eigenspace-aware. This is not a corner case: a large-volume four-level
candidate frequently peaks in phase A, where the fitted setup workspace dominates, so a
requested eigenspace of several thousand vectors can contribute nothing to the estimate.
`mg-fit` reports `detail.deflation_enters_total` and `detail.deflation_phase`, and emits a
`LOUD WARNING` whenever a positive coarsest deflation count does not reach the total. Never rank an
eigenspace-blind candidate's headroom against a responsive one's.

**The published error has been tested against runs it was not fitted to, and it did not
hold.** Across 16 candidates of one independent 0.09 fm campaign -- a different lattice
from the calibration corpus, at the model's own source-anchor revision -- the device estimate
missed in opposite directions depending on level count: it **under**-predicted every
four-level candidate, and **over**-predicted the three-level ones, with the worst
three-level cases at `nvec_1` values outside the fitted `nvec_1 = 64`. Neither set lay inside
the published error, and the sign of the error is not predictable from the tier label.

Two consequences, and the second is the operational one:

- **The tier reports envelope membership, not accuracy.** A result labelled
  `calibrated-envelope-current-code` means every checked dimension was inside the fitted
  ranges; it is not evidence that the published error applies to that candidate.
- **Do not take a capacity decision at a margin smaller than the model's own miss**, and
  treat an MG device estimate as neither an upper nor a lower bound until a matched-phase
  measurement exists on the target. Where the margin matters, measure the winner.

The direction is level-count dependent, so a three-level result and a four-level result carry
opposite risk: the three-level estimate tends to overstate the requirement and the four-level
estimate to understate it.

**A measured peak can also fall outside every modelled phase.** The phases above are setup
phases, treated as alternatives; a run whose high-water occurs in the steady solve, with the
complete hierarchy and a resident eigenspace co-allocated, has no term here. The resulting
error is one-sided — the model under-predicts — and it is not detected by any tier label.
Measure the winner on the target stack.

**One post-setup allocation is source-exact and worth pricing on its own: the full multigrid
update's Kähler-Dirac rebuild.** `[source]` at QUDA `c1224c588`. A full update deletes the
level-0 coarse operators and rebuilds the KD inverse while the previous inverse and its sloppy
copy are still held, and the build allocates, at fine local volume and KD geometry: a
MILC-order inverse temporary (created zeroed, so a failure surfaces as a memset), an
unreconstructed single-precision copy of the fine fat-link field unless the smoother already holds
that field in single precision (the reconstruct pair does not enter, because the MILC interface
stores fat links at `18`;
[`../internals/milc-gauge-reconstruct.md`](../internals/milc-gauge-reconstruct.md)), a
native-order temporary, and the new inverse. Compute each with the object layer above
(`gauge` with the KD `site_dim` of `16`, and `vector` geometry for the gauge copy); at a fine
local volume of order a million sites the transient is of order several gigabytes, against
**nothing** for a thin update. `[experiment]` One run at the calibration ensemble completed setup
and then failed exactly the first of those allocations on the first solve, on the device that
also carried the per-node transport term above. Whether a run pays it is decided by the MILC
set type, not by a solver parameter — see
[`staggered-multigrid.md`](staggered-multigrid.md), "Reuse, updates, and cleanup".

**A second setup-tail term the model does not carry: `verify_results`.** `[source]` at QUDA
`c1224c588`. With MILC's `verify_results true`, every level except the coarsest allocates `Nvec`
fine temporaries at the sloppy precision plus `Nvec` coarse temporaries for the duration of its
checks, and the level-1 pass runs last in setup, after the whole hierarchy is resident. Size the
fine term with the object layer: `Nvec` full fine fields at the sloppy precision — with `64`
vectors on a fine local volume of order a million sites, about two gigabytes. The phases above
are alternatives that end before this pass, so a run whose peak is the verify pass is a run whose
peak the model does not see, in the under-predicting direction. `[experiment]` In one run at the
calibration ensemble the computed level-1 term matched the telemetry step at that moment to
within a few percent and set the run's pre-solve peak; the temporaries returned to the pool as
`Nvec` separate blocks, and the next request, larger than any one of them, could not be served
from them ([`../internals/device-memory-pool.md`](../internals/device-memory-pool.md)). Turn the
gate off for any run whose margin matters; a production run never allocates it.

### Phase D: the resident hierarchy plus the width-1 solve workspace, reported and not folded

`[source]` After setup the device holds a **resident** set — the gauge fields at every precision,
the Kähler-Dirac inverse and its sloppy copy, every level's near-null vectors, transfer fields and
coarse links with their MMA copies, and the coarsest eigenspace — plus **solver workspaces**
allocated once at first use: the outer GCR's search and operator-image fields at the sloppy
precision, each CA-GCR smoother's basis at the preconditioner precision (from merge `c1224c588`, PR
#1540, one shared basis on a level whose pre- and post-smoother have the same type and iteration
count), each coarse solver's basis, and the cycle temporaries. None of it depends on the number of
solves; it scales with the active right-hand-side width, `gcrNkrylov` and the smoother basis sizes.
The MRHS-MG section below already enumerates the per-right-hand-side slope for one topology; phase D
is the width-1 instance of that inventory on top of the resident set.

**Why it is a maximum candidate and not an additive term.** QUDA's pool never returns a freed
block to the driver and serves a request from the smallest cached block that fits
([`../internals/device-memory-pool.md`](../internals/device-memory-pool.md)), so post-setup
requests that fit blocks setup freed cost no new device memory. The footprint is therefore
`max(A, B, C, D)`, with two corrections: a request larger than every cached free block grows
the footprint even when the cached total would suffice, and a full multigrid update adds the
transient priced above inside D.

**`mg-fit` reports it as `detail.post_setup_phase_D`** — total, resident and workspace parts,
per-term breakdown, and whether it exceeds the winning setup phase, with a loud warning when it
does — and **deliberately does not fold it into `device_gib`**, which stays the setup-phase
maximum with its published error. The setup phases are corpus-fitted, and no fit is revised
while the corpus that validates it lives outside this repository; folding D in is the intended
change for a session that can re-validate the four-phase model against the retrospective
counters, recorded as an obligation in the roadmap.

**Read the field as a one-way signal.** A candidate whose D exceeds its setup phases is one
whose published `device_gib` under-predicts by at least the excess, and one that the loading-run
saving below will not rescue, because loading removes setup workspace and D contains none. A D
**below** the setup peak is not reassurance: D is a **lower bound** on the post-setup footprint.
The pool never returns memory, so the whole-device footprint after setup is at least the setup
peak plus every later request the cached free blocks cannot serve — and that is the term this
inventory does not carry.

`[experiment]` **The observation that motivates it, at the calibration ensemble, and what the
field does and does not reproduce.** One four-level run at a placement outside the fitted
envelope, with `verify_results` on and one node sampled, showed a phase-A plateau
**over**-predicted by about a third and a phase-B plateau within about one percent of its
prediction, and then kept climbing: through level-2 generation, through the level-3 build
and eigensolve, to a peak with the whole hierarchy resident some `7.7` GB above its phase-B
plateau, before the first solve's full update failed a
further allocation. The model had named phase A the winner. **At that placement the reported D
sits well below the model's phase A**, so the inventory alone would not have flagged the run:
what climbed was the pool's retained footprint, fed by allocations the inventory does not hold
— the freed setup workspace, the verify temporaries, the build temporaries of each level — and
by requests too large for any freed block. That is a scoped accuracy observation, not a
correction: it says the peak phase was wrong for that run and that D as an inventory is a
floor, not by how much the fitted constants are wrong. Folding D into the maximum properly
therefore needs a pool-retention term as well as re-validation, which is why it waits.

Most terms are enumerated from source. The model also uses `setup_ws = 17,787 B` per
fine local site for setup workspace and `copy_factor = 1.718` on coarse Y-sets. Those
constants were fitted to four-level, half-precision, `nvec_1 = 64` runs in the named
Perlmutter A100 corpus; detailed population, error, and identifiability caveats are in
the companion script. Another `nvec_1` is an explicit extrapolation. The model reports
the communication pool separately as `Pinned device memory used` and also predicts the
QUDA page-locked host counter.

**The fitted setup-workspace constant is far larger than the source-exact workspace, and the
gap is now measured at one point.** `[source]` The near-null setup solver holds ten fields per
right-hand side at a batch width of `16` when `nvec` divides by `16`
([`../internals/staggered-mg-setup-allocation.md`](../internals/staggered-mg-setup-allocation.md)):
at a fine local volume of order a million sites that is about `4.4` GB at level 1 and a fraction
of a gigabyte at level 2, against a fitted `setup_ws` term of order five times that for the same
candidate. `[experiment]` In the run above, the device grew about `5.7` GB from the post-link
plateau to the end of level-1 generation (phase A) and about `12` GB to the end of the level-1
coarse-operator construction (phase B), of which the level-1 near-null set, the setup solver,
the KD inverse and its copy account for roughly three quarters before pool rounding. At
matched phase a loading run of the same hierarchy held about `4.9` GB less in phase B, close to
the source-exact workspace above. **Recorded as a
scoped observation, not a refit**, under the same rule as phase D. Two consequences travel: the
source-exact workspace bounds what the fitted term can legitimately absorb, and **a loading
run saves at most that workspace and probably less**, because the blocks it frees are the sizes
the outer GCR and any verify pass later take from the pool.

`[observed]` **A width-1 setup sits far below the model, in the direction the workspace argument
predicts.** One four-level run at a 0.06 fm placement generated all three levels with
`nvec_1 = 24`, whose level-1 setup runs at batch width `1`. `mg-fit` named an eigenspace-blind
phase A the winner at `20.1` GiB of QUDA Device memory; the run's endQuda `Device memory used` was
`14.6` GiB, `27.6%` below. A run of the same blocks, `nvec_2` and placement at `nvec_1 = 64`
that **loaded** its level-1 set, and so allocated no level-1 setup workspace at all, reported
`21.8` GiB. The model's setup term carries no batch width and was fitted only at `nvec_1 = 64`,
where the width is `16`, so at any `nvec_1` not divisible by `16` it charges a workspace the run
never allocates; the level-1 near-null set and the coarse links shrink with `nvec_1` as well.
The direction matches the three-level over-predictions at `nvec_1` other than `64` recorded
above. **Recorded as a scoped observation, not a refit:** at such an `nvec_1`, read phase A as
an upper estimate of unknown slack and measure the run.

Coarse gauge color is `2*nvec`, so its link storage scales quadratically. Raising
`nvec` from 64 to 96 multiplies that object by 2.25, not 1.5. Here MMA means the
tensor-core matrix-multiply-accumulate path selected by MILC `use_mma`. It can allocate
additional MILC-order/AoS coarse fields and ghosts, but affects total high-water only
when its phase is the winner. It is not MRHS batch width.

Use global geometry whenever it is known. Requested blocks are adjusted and validated
inside the same command, so the memory model cannot accidentally consume stale requested
values:

```bash
python3 "$LQCD_HANDBOOK/tools/quda-staggered-memory.py" mg-fit \
  --global 144 144 144 288 --ranks 6 3 6 8 \
  --levels 4 --block1 4 6 6 6 --block2 3 2 2 3 \
  --nvec1 64 --nvec2 96 --nvec3 4000 --mma \
  --compiled-nvecs 24 64 96 112 128 \
  --machine perlmutter-a100-40 --corpus-advisories
```

The output includes requested and effective blocks, local and coarse geometry, phase
totals, the winning term breakdown, the reported post-setup phase D beside them, device and
page-locked-host counters, prediction tier, and every extrapolation. The nested
`geometry.build_capability.QUDA_MULTIGRID_NVEC_LIST.status` is `pass` or `fail` only
when `--compiled-nvecs` is supplied and otherwise says `unchecked`; source-valid geometry
does not prove build capability. If only local dimensions are available, `--local`
remains supported but requires an explicit `--partitioned` mask and cannot establish
that the rank geometry itself lies in the calibration envelope.

### The floor at a fixed placement is phase A, and hierarchy tuning cannot lower it

At a placement already chosen, the device high-water **floor** is phase A — near-null
generation on the fine grid. Phase A scales with fine **local** volume and is invariant to
level count, aggregation blocks, the coarse near-null counts, the coarsest deflation count
and MMA. Only the level-1 near-null count moves it, and in the model weakly: roughly `4%`
between counts of `64` and `24`. **Measured, that pair differed by about a third** — the
width-1 observation above — so the `nvec_1` dependence is the one part of this rule the
evidence questions; the invariance to blocks, coarse counts, deflation and MMA is untouched
by it.

**So retuning the hierarchy cannot rescue a placement whose local volume has already broken
the fit.** No choice of levels, blocks or coarse counts reaches the floor.

**But it can change which placements legally exist**, and that is a different question. An
aggregation block change can make a node count legal that was source-invalid before, and a
legal smaller node count carries a larger local volume and therefore a higher floor. The
order in which to screen those two questions is a tuning decision, not a memory fact; it is
stated once, at
[`tuning.md` gate 3](staggered-multigrid/tuning.md).

This rule was filed with a stronger operational clause — that no hierarchy retuning can
restore a fit that local volume has already broken — and that clause was **falsified the same
day** by a block change that opened a node count where the original blocking was
source-invalid. The floor claim survived; the enumeration around it did not. Evidence:
mechanism, at one ensemble and placement family; the fitted setup-workspace coefficient it
rests on is corpus-fitted, so a refit invalidates the magnitude but not the invariance.

### What the coarsest eigenspace costs, and how that scales

Stored coarsest eigenvectors are the term most often traded against hierarchy shape, so its
scaling is worth stating directly. Storage runs as

```text
coarsest eigenvector storage  ~  coarsest_deflation_count
                                 * coarsest_global_volume
                                 * nvec_(L-1)
```

where `nvec_(L-1)` is the near-null count on the level above the coarsest — the coarse colour
— which is `nvec 2` in a four-level MILC parameter file and `nvec 1` in a three-level one.
Compute exact bytes with the source-exact object layer above rather than from this
proportionality; what follows is the ranking consequence.

**This relation predicts stored bytes on disk, not a device-memory peak.** It counts the full
coarsest volume; under `direct-pc` at the coarsest level the stored set is one parity, half
that ([`staggered-multigrid.md`](staggered-multigrid.md#vector-files)). The eigenspace is
resident in exactly one allocation phase, and whether that phase is the winner decides
whether it appears in the high-water figure at all — see the phase model above. Ranking
candidates by predicted device peak using this relation will silently rank an
eigenspace-blind candidate against a responsive one.

**Affordable density falls as the square of coarsest volume.** Under a fixed memory budget the
affordable `coarsest_vector_density` scales as `1/coarsest_global_volume^2`, because the
budget caps the count while the density divides it by the volume again. Halving coarsest
volume quadruples the density you can afford. This is the term that decides whether an
eigenspace-heavy candidate fits, and it is why two candidates with similar coarsest volumes
can differ sharply in what deflation they can carry.

**Coarsest volume is set by the product of the effective aggregation blocks, not by level
count.** Removing a final aggregation multiplies coarsest volume by that block's effective
volume. Matching density across two such hierarchies then costs a storage ratio of
`(V_a/V_b)^2 * (colour_a/colour_b)` — which is the quantified price of the substitution that
[`hierarchy-and-setup.md`](staggered-multigrid/hierarchy-and-setup.md) already tells you not
to make: carry the coarsest deflation count across a level-count change, do not match density.

**Use effective blocks, never requested ones.** QUDA halves a block it cannot use, and the
difference is not marginal: in one recorded case a requested `2x2x2x2` second aggregation
became `2x2x2x1`, because the level-2 local `t` extent of `6` would have given an odd coarse
extent — doubling the coarsest volume against what the requested blocks implied. Every
quantity in this section is wrong by that factor if requested blocks are used. The `mg-fit`
command above adjusts and validates blocks inside the same invocation for exactly this
reason.

### Unvalidated hierarchy, precision, and fit controls

Pass `--levels 2` with no aggregation blocks, `--levels 3` with `--block1`, or `--levels 5`
with `--block3`, `--nvec3` as the third coarse colour and `--nvec4` as the coarsest deflation
count. All three modes emit `LOUD WARNING` on stderr and in JSON because none has ever been
empirically validated. The three-level estimate includes the coarse deflation space on the
larger level-2 grid; omitting that term can turn an apparent fit into an out-of-memory run.
The five-level estimate adds phase E for the level-4 build and does not inventory the
post-setup phase D.

`--null-precision` and `--setup-precision` expose the source-sized precision terms.
`--setup-ws-bytes-per-site` and `--coarse-copy-factor` expose the two fitted controls.
The defaults are the only empirically calibrated combination. Any precision change or
control override is deliberately allowed for what-if analysis but emits a loud warning
and invalidates the published error statistics.

When improving the model, start in the companion script at `CALIBRATION`, the
`CALIBRATED_*` support sets, `mg_corpus_fit()`, and `prediction_assessment()`. Attach a
new allocation to the phases in which it is live, refit rather than silently replacing a
constant, and validate device, communication-pool, and page-locked-host counters
separately.

### Communication pool

Current source keeps four device communication buffers and grows them to the largest encountered
ghost requirement. From merge `200cc07d5` (PR #1667) a multi-node NVLink build takes them out of the
pinned-device allocator (send buffers become VMM allocations, receive buffers fabric allocations),
so the coefficient below does not transfer to such a build. The current-code corpus calibration
estimates the separate `Pinned device memory used` counter as

```text
26,812 B * sum(partitioned surfaceCB).
```

That coefficient was fitted to the later-code portion of the named Perlmutter A100
corpus; its detailed error is in the companion script metadata, while the historical-code
value appears only in an adjacent source comment. It is not an API guarantee and should be replaced by a target-build
measurement when available.

**Scope limit: the coefficient is calibrated on fully-partitioned geometries and
over-predicts when few directions are partitioned.** On a target with all four directions
partitioned (32 ranks, `2x2x2x4`) it was accurate to `0.4%` — predicted `1,361` MiB against
`1,366.9` MiB observed, and the observed value repeated on every run of that geometry. With
only `t` partitioned (4 ranks, `1x1x1x4`) it over-predicted by `31%`: about `3,350` MiB
predicted against `2,304.0` MiB observed. The likely mechanism is that current source keeps
four buffers grown to the largest encountered ghost requirement, so a coefficient fitted
against fully-partitioned geometries stops tracking the surface sum once few directions are
partitioned; that is a hypothesis, not a measured cause. The error direction is the safe
one. Empirical, one low-partition point.

### Kähler–Dirac current-code calibration

The calculator targets QUDA at or after `0006627c1` and applies the current-code
high-water correction fitted from a same-allocation 0.04-fm result. Scaling that
correction to another local volume is an extrapolation. The companion script records the
measurement and how the historical allocation differed; there is no pre-fix runtime
selector.

### MRHS-MG: marginal slope only

Source inspection closes a marginal production-field slope for one exact four-level topology:
optimized KD, outer GCR(15), post CA-GCR(8), intermediate GCR(8), bottom Chebyshev CA-GCR(16),
double outer precision, single sloppy/coarse precision, and half fine/pseudo-fine preconditioning,
with coarse right-hand sides not collapsed (the MILC default; from merge `c1224c588`, PR #1540,
`QUDA_MILC_MG_COLLAPSE_MRHS` can pack them into super-fields, which this inventory does not cover).
After the recursive solvers are created, each additional active RHS keeps the following fields live
together:

```text
fine and KD pseudo-fine: 3 double full + 54 single full + 18 half full
level 2:                2 single full + 27 single parity
level 3:                2 single full + 32 single parity
```

For the matched four-level hierarchy with fine volume `884736`, level-2 volume `1024`,
and `coarsest_global_volume = 64`,
`nvec_1 = 64`, and `nvec_2 = 96`, this field inventory is `1475.1875 MiB` per
additional active RHS. A historical build-`7519b9dcf` width-2 to width-3 pair measured
`1481.4 MiB`, 0.42% above that source slope.

This does **not** define an absolute MRHS-MG capacity model. On build `7519b9dcf` the
matched width-1 to width-2 transition also activated an unexplained `5467.3 MiB` fixed
high-water term; its source owner is unresolved.

`[observed]` **On `00c7ef33d` that term did not appear, and each added right-hand side
stacked on the measured width-1 footprint, not on the inventory.** The matched topology
above, on Perlmutter A100-40 at 48 nodes, loaded every level from single-file banks and ran
width-3 and width-6 `multicolorsource` sets in the same invocation as width-1 solves. QUDA
`Device memory used` at `endQuda` was `22276.6` MiB at width 1 (a separate job on the same
build and placement), `25387.4` at width 3 and `29993.5` at width 6. That is `1555` and
`1543` MiB per extra RHS counted from width 1, and `1535` from width 3 to 6: 4–5 % above
the source slope, with no fixed step. Ordinal 0's whole-device peak at width 6 was
`34377` MiB of `40960`. The width-1 counter sat `5.8` GiB above `mg-fit`'s phase D for the
same candidate (`15.99` GiB), as the phase-D section above expects of an inventory that is a
floor.

**Predict a width-`w` run from a measured width-1 run, not from the model.** Take the
width-1 high-water of a run in the same mode (loading or generating), on the same hierarchy,
build and placement. Add `(w − 1)` times this section's source inventory evaluated at the
candidate's fine and coarse volumes. Compare the result, as whole-device memory on ordinal 0
(the transport-carrying device), against the margin below. Starting from phase D
under-predicts by the pool-retained footprint. Starting from phase A carries setup workspace
that a loading run never holds. Where no width-1 measurement exists in that mode, measure
one first. The calculator still has no MRHS-MG width option: use the slope only for the
topology it was derived for, and measure the complete high-water at the target widths and
stack.

## Independent target measurements

The following were measured on a single 0.09-fm HISQ target (`64^3 x 96`, Perlmutter
A100-40, QUDA `b6998853f`, MILC `6b9b8a06e`, 32 ranks at `2x2x2x4`, `nvec_1 = 64`,
`use_mma` true), comparing each prediction with the QUDA `Device memory used` counter
like for like. **They are accuracy observations against the named calibration, not
correction factors.** Do not multiply a prediction by any ratio below: the population is
one workspace, one build, and one ensemble, and
[`staggered-multigrid/calibration.md`](staggered-multigrid/calibration.md) places the
0.09-fm population outside the fitted envelope for exactly this reason.

| Path | Prediction tier reported | Measured / predicted |
|---|---|---|
| Plain CG, two local volumes an eight-fold span apart | `corpus-calibrated` | `1.318`, `1.339` |
| Three-level MG, one hierarchy at three eigenspace sizes | `unvalidated-structural-extrapolation` | `0.902`, `0.923`, `0.980` |
| Four-level MG, three coarsest-grid shapes | `caveated-extrapolation` | `1.080`, `1.091`, `1.135` |

**On Horizon GB200 the plain-CG fit under-predicts by a near-constant factor of about 1.8.** MILC
`ks_spectrum_hisq` `inv_type UML` in one-mass `multimass` sets (`precision 2`,
`QUDA_MILC_HISQ_RECONSTRUCT 13`/`9`), QUDA `ba501e4f`, MILC `a5f8f9fa`, four ranks per board,
at seven placements on three HISQ ensembles, against the QUDA `Device memory used` counter like
for like `[reproduced ×7]`:

| Local volume | Fine sites per rank | `cg-fit` (GiB) | QUDA Device (GiB) | Measured / predicted | `nvidia-smi` peak / predicted |
|---|---|---|---|---|---|
| `48 48 24 32` | 1.77 M | 5.55 | 9.84 | 1.77 | 2.37 |
| `36 48 24 48` | 1.99 M | 6.17 | 11.00 | 1.78 | 2.35 |
| `32 32 32 96` | 3.15 M | 9.40 | 16.85 | 1.79 | 2.23 |
| `48 48 48 32` | 3.54 M | 10.50 | 18.97 | 1.81 | 2.25 |
| `36 48 48 48` | 3.98 M | 11.74 | 21.21 | 1.81 | 2.23 |
| `48 48 48 64` | 7.08 M | 20.40 | 36.90 | 1.81 | 2.14 |
| `36 48 48 96` | 7.96 M | 22.87 | 41.62 | 1.82 | 2.16 |

The ratio holds within 3 % over a 4.5-fold volume span, which points at a per-site storage term
the fit lacks on this stack rather than a fixed per-rank overhead, the same shape as the
Perlmutter shortfall above but larger. Its cause is not established: the machine is outside the
fit's scope, and the link reconstruction, the `multimass` dispatch and the build are all
confounded. QUDA `ba501e4f` contains `01c0fb883`, so the pooled-ghost capture is a candidate
here as well (the Perlmutter bullet below gives the separating run). The `nvidia-smi` peak sits a further 2.6–6.9 GiB above the counter, mostly the
communication pool, which the fit excludes. **On this stack, treat `cg-fit` as about half of what
QUDA will report**, and size a CG placement from a measurement or from this table.

Three consequences are worth carrying:

- **The plain-CG fit under-predicted by about a third at both volumes**, against its
  published device rms of `7.2%` and maximum of `12.6%`, with both points inside the
  stated envelope. The near-constant *relative* offset across an eight-fold volume span
  suggests a missing term that scales with `V0` rather than a fixed per-rank constant.
  Confounds that were not excluded: a `multimass` set dispatch issuing two solver calls
  per checked solve, resident application-side gauge state, and the build's
  `KS_MULTICG` option. **`[inferred]`, the leading candidate:** the pooled gauge ghosts above.
  Build `b6998853f` contains `01c0fb883`, and the capture scales with the extended-field
  volume, which is the missing-`V0` shape. One repeated point with
  `QUDA_ENABLE_DEVICE_MEMORY_POOL=0` separates it from the rest. **Treat a predicted plain-CG device figure as a lower bound for a
  MILC `ks_spectrum` multimass workload**, and measure before committing to a capacity
  decision inside the advisory band.
- **The sign of the MG error flipped with level count** — three levels over-predicted,
  four levels under-predicted — so no single correction exists, and a level count is not
  a free parameter for a capacity estimate. The four-level errors are the unsafe
  direction.
- **The tier labels did not order the outcomes.** The three-level path, which this page
  warns has never been empirically validated, was the more accurate of the two and erred
  conservatively; two of the three four-level points were eigenspace-blind in the sense
  described above, which inflates their spread. A tier states what evidence exists, never
  how accurate a given prediction will be.

## A loading run and a generating run are not the same capacity problem

Near-null generation allocates a fine-grid workspace that a run **loading** stored vectors
never allocates at all, so a loading run's device high-water sits materially below an
otherwise identical generating run's. The gap is structural — it is the presence or
absence of an allocation, not a fitted difference — so **size the two separately and never
quote one as a bound on the other.** A capacity plan built from a loading run will
under-provision the run that has to create the vectors in the first place. **The saving is
bounded above by the source-exact setup workspace** — ten fields per right-hand side at the
setup batch width — not by the fitted `setup_ws` term, and it does not lower a peak that falls
in phase D, which contains no setup workspace at all.

Two consequences follow for planning:

- **The expensive placement and the recurring placement can be decoupled.** Because
  single-file vectors carry no rank-grid binding, generation and later solves need not run
  at the same decomposition — the partfile format does bind, and that distinction is the
  subject of [`../internals/vector-io-layout.md`](../internals/vector-io-layout.md). A
  one-off generation run may therefore be placed where it fits rather than where the
  production solve is cheapest.
- **A run that loads some levels and generates others is neither case** and must be sized
  as a generating run.

**Scope and evidence.** Empirical at four levels on one ensemble, plus the source-level
fact that the workspace is allocated only on the generating path; the mechanism is
expected to transfer and no ratio is quoted, since the magnitude depends on the fine local
volume. Invalidated by a change to the setup-workspace model or to the vector format's
placement binding.

## Disabling MMA is a coupled memory-throughput lever, not a memory remedy

Turning `use_mma` off measurably lowers device high-water — consistent with the extra
MILC-order coarse-gauge copies and ghosts that the MMA path can retain, recorded in
[`staggered-multigrid.md`](staggered-multigrid.md) — but it is not free. In the one
recorded attempt the memory saving was real and substantial while the same eigensolve made
only marginal progress in the time available, so the throughput cost was large and remains
**unquantified**.

**Actionable consequence.** Treat `use_mma false` as a coupled axis to be measured on both
memory and time together, never as a capacity fix reached for when a candidate does not
fit. Where it is being considered for fit alone, prefer a decomposition or placement change
first — those move the fine local volume, which is what actually sets the floor.

**Scope and evidence.** Empirical, a single observation on one ensemble at three levels;
the direction of both effects is the transferable content and neither magnitude is quoted.
Invalidated by a change in QUDA's MMA implementation or in the coarse colour. **That condition
has been met:** merge `c1224c588` (PR #1540) reworked the MMA transfer and coarse operator, and
the observation predates it. At a build from that merge, treat even the direction as
unestablished until both memory and time are measured again.

## Capacity decisions and A100 margin

Three sampled Perlmutter A100 runs placed whole-device `nvidia-smi` high-water 1.8–2.8
GiB above the sum of QUDA's two device counters. The retrospective workflow used a 4-GiB
MG advisory band to cover that observed context/allocator gap together with model error
and fragmentation.

That 4-GiB number is a **Perlmutter A100 corpus advisory**, not a QUDA requirement or a
portable GPU default. Use it explicitly when that evidence is applicable:

**One device per node carries a term the band was not designed for.** In a multi-node job with
GPU-aware MPI and open visibility, ordinal `0` of every node holds one transport context per
sibling rank — about `416` MiB each on Perlmutter, three of them at four ranks per node — from
before any lattice work
([`../../../machines/perlmutter/gpu-aware-mpi-device-context.md`](../../../machines/perlmutter/gpu-aware-mpi-device-context.md)).
The whole-device gap above was sampled on one node, so on that node's ordinal `0` it plausibly
already contained this term `[inferred]`; on the other ordinals it did not. Budget ordinal `0`
separately, at capacity less that constant, rather than reading the band as covering it. The
calculator's Perlmutter capacity profile does **not** subtract it, deliberately: the profile is
per device, the term is per node, and folding a per-node term into a per-device capacity would
misprice the three devices that do not carry it.

```bash
python3 "$LQCD_HANDBOOK/tools/quda-staggered-memory.py" mg-fit \
  --global 144 144 144 288 --ranks 6 3 6 8 \
  --levels 4 --block1 4 6 6 6 --block2 3 2 2 3 \
  --nvec1 64 --nvec2 96 --nvec3 4000 --mma \
  --compiled-nvecs 24 64 96 112 128 \
  --machine perlmutter-a100-40
```

The tool reports `estimated-over-capacity`,
`estimated-headroom-below-margin`, or `estimated-headroom-meets-margin`. The names say
which side of the requested margin the estimate occupies; none is a guaranteed fit. On
another machine or allocator, measure the gap and supply a local margin. A prediction
inside its own error band is an unresolved sizing result, not evidence that a nearly
fitting job is safe.

### A silent abort with no error text is a device out-of-memory until proven otherwise

A device-memory exhaustion on this path has been observed to produce **no QUDA error text on any
rank** — no allocation-failure message, no `errorQuda` line, nothing but the MPI abort cascade. The
telemetry sample immediately preceding it showed the device essentially full.

So when a run aborts with a nonspecific status and the log carries no error text, **the diagnostic
is the device-telemetry series, not the log**. Check the last sample before the abort before
pursuing any other hypothesis, and treat the absence of an allocation-failure message as
uninformative rather than as evidence against exhaustion.

Two consequences for sizing. Budget against the **observed usable ceiling** rather than the device's
nominal capacity; a margin computed against the nominal figure has been observed to be
substantially smaller in practice, and a candidate projected to fit under it did not survive.
And where the telemetry sampler covers one node at a coarse interval, every peak it reports is a
**floor** on the true maximum across all nodes and between samples, so a projection validated
against such a peak is validated against a lower bound.

**Evidence:** one occurrence with corroborating telemetry. Sufficient to justify checking telemetry
first; not sufficient to claim why the message is absent.

## Exhaustive inverse node sizing

`mg-search` answers the inverse question without selecting only one cube-like layout. It
enumerates every four-dimensional rank-grid factorization that tiles the supplied global
lattice below an **exclusive** node limit, derives each local shape and partition mask,
applies QUDA block adjustment, discards source-invalid hierarchies, and prices every
remaining model-compatible decomposition. The default `--min-local 1` imposes no hidden
cube-size heuristic; a larger value is an explicit search filter, not a QUDA rule.

For example, to search a four-level 0.06-fm lattice on fewer than 17 Perlmutter
nodes (replace `17` with the intended exclusive bound):

```bash
python3 "$LQCD_HANDBOOK/tools/quda-staggered-memory.py" mg-search \
  --global 96 96 96 192 --nodes-lt 17 \
  --machine perlmutter-a100-40 \
  --levels 4 --block1 6 6 6 4 --block2 2 2 2 2 \
  --nvec1 64 --nvec2 96 --nvec3 2048 --mma \
  --compiled-nvecs 24 64 96 112 128
```

The result partitions every source-valid, model-compatible rank geometry into
`estimated_headroom_meets_margin`, `estimated_headroom_below_margin`, or
`estimated_over_capacity`. The first category is the defensible screening answer to
“which has the requested estimated headroom?”; it is still not a run guarantee.
Each row carries its prediction tier, requested-versus-effective blocks, both device
counters, page-locked host per rank and node, and warnings. The counts prove that all
rank geometries considered were source-invalid, outside the checkerboarded memory model's
representable domain, or returned exactly once.

The search currently has one built-in machine profile, `perlmutter-a100-40`. Use
`mg-fit --machine other --gpu-gib ... --margin-gib ...` for a caveated one-decomposition
estimate elsewhere. Add another named search profile only after its ranks per node,
device capacity, host capacity, context/allocator gap, and model transfer have been
measured.

## Page-locked host prediction and remaining limits

The MG tool predicts QUDA's `Page-locked host memory used` using

```text
MG page-locked host = CG QUDA host - CG host-pool + MG host-pool.
```

This identity and its parameter-to-counter prediction were validated in the named corpus;
population and errors live in the script. On current code, the CG and MG pool calibrations
are the same, but the explicit subtraction/addition is retained so a target-build pool
measurement has a correct place to enter.

Do not construct a whole-process host formula from this calibration. The unexplained gap
between QUDA's page-locked and total host counters reached 1.53 GiB, while scheduler
`MaxRSS` spanned 1.35–3.81 times the QUDA total across MG groups. The plain-CG device
increment above creates no host formula, and the unresolved MRHS-MG activation term must
not be added to a capacity estimate as though it were transferable.

For a capacity decision, record and compare all of the following on the target stack:

1. local lattice and rank geometry;
2. requested and executed blocks, `nvec`, precision, MMA, source count, and solver phase;
3. QUDA `Device`, `Pinned device`, `Page-locked host`, and `Total host` high-water;
4. whole-device sampling and scheduler `MaxRSS`;
5. QUDA/MILC revisions, allocator and communication backend, and warm-state contract;
6. model calibration name, result, error or advisory band, and every extrapolation; and
7. whether setup, steady solve, or a reused state owns the reported peak.

Measure the final candidate on the actual stack. The calculator is a screening and
diagnostic instrument; it does not upgrade a corpus fit into runtime validation.
