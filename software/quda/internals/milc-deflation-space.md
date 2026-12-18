---
title: QUDA MILC deflation-space lifecycle
summary: Ownership, parity reconstruction, eigenvalue mass shifting, batching, invalidation, and exact-current preconditions for the QUDA MILC deflation cache.
scope: [software:quda, software:milc, solver:eigensolver]
load_when: Loading, preserving, reusing, debugging, or cleaning a QUDA deflation space through the MILC interface.
evidence: source
sources:
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda_milc_interface.h#L70-L101
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda_milc_interface.h#L185-L225
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda_milc_interface.h#L400-L452
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/eigensolve_quda.cpp#L693-L728
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_cg_quda.cpp#L146-L165
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L60-L135
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1344-L1675
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1904-L2024
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/generic/milc_to_quda_utilities.c
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic/milc_to_quda_utilities.c#L50-L62
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/eigen_stuff_QUDA.c#L112-L255
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic_ks/eigen_stuff_QUDA.c#L112-L260
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/generic_ks/f_meas_current.c#L1577-L1635
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1928-L1943
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp#L279-L303
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1506-L1592
  - agent-run A/B validation on DeltaAI reviewed in the working directory; raw output is not committed
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/covariant_derivative.cu#L161-L169
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1644-L1675
observed: "2026-10-09"
observed_on:
  software:
    quda:
      commit: 1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1
      branch: develop
    milc:
      commit: 75ae2b128ded1f128dc3d4ceb0c34b95216b70e6
      branch: develop
---

# QUDA MILC deflation-space lifecycle

The QUDA MILC interface owns process-global preserved deflation state. It keeps:

- one deflation-space pointer for even parity and one for odd parity;
- the mass associated with each parity's current eigenvalues; and
- one shared snapshot of eigenvalues back-shifted to zero mass.

This state can be consumed by deflated MILC solves, `qudaProject`, and
`qudaExactCurrent`. It is separate from QUDA's resident-gauge cache.

## Load modes

`qudaLoadDeflationSpace` accepts one of three modes for the parity selected by
`inv_args.evenodd`:

| Mode | Behavior |
| --- | --- |
| `QUDA_MILC_EIG_COMPUTE` | Calls the deflatable inverter with a dummy source so the eigensolver computes a space or loads it through `vec_infile`. The resulting space is preserved and its eigenvalues are unconditionally back-shifted to refresh the shared zero-mass snapshot. |
| `QUDA_MILC_EIG_LOAD` | Copies the selected parity from full MILC eigenvectors into device fields, then computes Rayleigh-quotient eigenvalues and residuals for the requested operator. |
| `QUDA_MILC_EIG_FROM_OTHER_PARITY` | Reconstructs and normalizes the requested-parity vectors by applying the staggered Dslash to the preserved opposite-parity vectors. Eigenvalues are shifted from the zero-mass snapshot when available; otherwise they are reused or recomputed according to the recorded mass. |

The interface rejects an invalid parity, a missing opposite-parity space, too
few opposite-parity vectors, a null MILC vector array for `EIG_LOAD`, or a
zero-mass cache smaller than the requested preserved space.

When `qudaInvertMsrcDeflatable` requests a preserved parity that does not yet
exist, it reconstructs it from the opposite parity when possible. Otherwise
the eigensolver or vector-file load inside the inversion creates the requested
space.

## Deflated initial guess and reported residual

When initial-guess use is enabled, CG first forms `r = b - A x0` from the caller's
guess and copies `x0` into its solution accumulator. If deflation is enabled, QUDA
then adds `V Lambda^-1 Vdag r` to that accumulator and recomputes `r = b - A y`
before the Krylov iteration. A zero caller guess therefore does not mean that the
iterative phase starts from zero, and an initial residual reported after this step is
the post-deflation residual rather than the source norm.

For a sequential or repeated inverse, inspect the residual entering each deflation
separately. If a later source already contains inverse-amplified low-mode content,
another projection divides those components by the eigenvalues again. This is
mathematically expected, but it amplifies any inconsistency between the projection
used to prepare the source and the preserved or reconstructed space. Compare the
source norm, pre-deflation residual, projected-guess norm, and post-deflation residual
by right-hand side and parity; do not infer input-guess corruption from post-deflation
`r2` alone.

## Eigenvalue mass convention

For the preconditioned staggered normal operator used by this interface, the
stored mass dependence is

```text
lambda(m) = lambda(0) + 4*m^2
```

After a fresh computation at mass `m`, QUDA records

```text
lambda(0) = lambda(m) - 4*m^2
```

When a preserved space is requested at a different mass and the zero-mass
snapshot exists, QUDA updates the eigenvalues by adding the new `4*m^2`
instead of applying the operator and recomputing every Rayleigh quotient.

A direct `QUDA_MILC_EIG_COMPUTE` intentionally replaces the zero-mass snapshot.
When a deflatable inversion creates a preserved space, it initializes the
snapshot only if none exists. This distinction makes cleanup important before
starting a logically new operator.

The shift is exact only when the operator changes by the mass term alone. The
source explicitly marks shifted eigenvalues as approximate when
`inv_args.naik_epsilon != 0`; more generally, do not reuse the shift across
changes to links, boundary phases, action parameters, or any other
non-mass part of the operator.

If a preserved space is reused at another mass without a zero-mass snapshot,
the deflatable inverter disables preserved eigenvalues so QUDA recomputes them
for that mass.

## Batching

`eigargs.compute_evals_batch_size` controls temporary-vector batching for:

- Rayleigh-quotient and residual computation after `EIG_LOAD`; and
- Dslash reconstruction and any eigenvalue/residual work in
  `EIG_FROM_OTHER_PARITY`.

The implementation caps the batch at the requested eigenvector count. The
configured value must be positive: these paths advance their loops by the
computed batch size. Larger batches expose more multi-right-hand-side work but
allocate more temporary device vectors. This source mechanism does not establish
one universally optimal value.

When shifted eigenvalues are used in the other-parity path, applying the
operator solely to check residuals is gated by `QUDA_DEBUG_VERBOSE`. Normal
verbosity therefore avoids that diagnostic mat-vec work.

## Invalidation and cleanup

`qudaCleanUpDeflationSpace`:

1. deletes both parity spaces and clears their eigenvectors and eigenvalues;
2. resets both recorded masses; and
3. clears the shared zero-mass eigenvalue snapshot.

Call it before reusing the interface with a new gauge field or another change
to the represented operator. Invalidating or reloading QUDA's resident gauge
does not itself clear these process-global deflation pointers or the
zero-mass snapshot.

MILC's `finalize_quda` calls the cleanup routine before `qudaFinalize` (under
`USE_CG_GPU` through MILC `6b9b8a06`; under any of `USE_CG_GPU`, `USE_EIG_GPU`,
or `USE_CURRENT_GPU` from `d17e9559`), and through `a5f8f9fa` nothing else in
`ks_spectrum` or `ks_measure` calls it. Finalization is too late to protect multiple distinct
operators processed within one QUDA lifetime. The caller that changes operator
identity owns that earlier lifecycle boundary, and from `d17e9559` through
`a5f8f9fa` neither application takes it: each input set calls `load_evecs_quda`,
whose `QUDA_MILC_EIG_COMPUTE` mode runs the deflatable inverter, and that inverter
restores an existing parity space instead of computing one, with no check that
the links changed. A second gauge configuration in one process therefore
deflates, and for the exact current projects, with the first gauge configuration's
eigenvectors.

From PR #102 (merge `ab5011f5`, 2026-10-09) `load_evecs_quda` calls
`qudaCleanUpDeflationSpace()` before it computes or loads anything, so every call
starts from an empty space for the current links, in either load mode. Both
applications call it once per input set, and it loads every parity it is asked for
in that one call, so the cleanup discards nothing the same set loaded. A space is
therefore never reused across input sets, including a `continue` set on the same
gauge configuration, which now pays a fresh eigensolve or load.

The host-eigenvector path, a build without `USE_EIG_GPU`, is exposed too once it compiles, which
it does from `ab5011f5`; through `a5f8f9fa` it needs `load_quda_default_eig_args`'s
eigensolver-only reads guarded (see
[`../../milc/internals/eigenvector-sources.md`](../../milc/internals/eigenvector-sources.md)).
`QUDA_MILC_EIG_LOAD` replaces only the parity it loads, so the opposite parity a deflated solve
reconstructed during the earlier input set, and the zero-mass snapshot, survive into the next one
`[source]`. `[observed]` In such a build from `a5f8f9fa` plus that guard, with QUDA `ba501e4f8`,
set 1 a physical 16³×48 HISQ gauge configuration with an externally computed eigenpack and set 2 a
`warm` field reloading the same eigenpack, the second set's even-parity solves diverged to NaN and
the process aborted in `errorQuda`; clearing the space before the second set's load let all of its
solves converge. Neither `QUDA_MILC_EIG_LOAD` nor `QUDA_MILC_EIG_FROM_OTHER_PARITY` frees the
space it replaces: each assigns the parity's pointer over the old one, so repeated loads without
cleanup also leak device memory `[source]`. Through `a5f8f9fa`, hold one gauge configuration
per process when the space is QUDA-resident, or clear the space whenever a new one is loaded;
from `ab5011f5` `load_evecs_quda` does the clearing. Any other caller that loads a space
through the interface still owns that boundary.

`[experiment]` Measured in `ks_spectrum` at MILC `a5f8f9fa` with QUDA `ba501e4f8` on one
DeltaAI node: two input sets, each a different random (`warm`) gauge field with 32 fresh QUDA
eigenpairs and deflated two-mass solves, against the same build with
`qudaCleanUpDeflationSpace()` added before each `load_evecs_quda` — the one variable moved.
The unmodified build ran one eigensolve, not two. Its first input set matched the control's
(same eigenvalues; correlators within 1.4e-7 of scale). In the second, 6 of 12 deflated solves
ended with true residuals between 1 and 3e4 against a requested 1e-8, five of them at the
iteration limit, while QUDA printed its usual `Convergence at` line, MILC reported
`RUNNING COMPLETED`, and the job exited 0; that set's correlators differ from the control's by
about 7e5 times their scale. The control ran two eigensolves and converged all 12. So the reuse
corrupts propagators, not only the exact current, and the corruption is silent: judge each
deflated solve by its true residual. The cleanup call is a demonstrated remedy for
`ks_spectrum`.

`[experiment]` The same A/B in `ks_measure_current_hisq` with `WANT_CURRENT_GPU`, on the same
machine and commits against a QUDA that also enables `QUDA_DIRAC_COVDEV`: two random input sets,
32 fresh eigenpairs each, one mass, two 16-source stochastic blocks per set. The unmodified build
ran one eigensolve; its second set's space "loaded" in 2 ms against tens of seconds for a fresh
one. The first set's exact low-mode current matched the control's to 1.4e-4 of its scale. In the
second set the exact current differed from the control's by about 1.5e4 times its scale, the
stochastic high-mode part by about 2e8 times, and one 16-source block of deflated solves diverged,
15 of its 16 ending above the requested 1e-8 (worst true residual 3e9). The run reported
completion and exited 0, and the control converged every solve. So the exact current is wrong,
silently, from the second gauge configuration of a process; the cleanup call removes it here
too. Both measurements used debugging builds, not validated stacks.

`[experiment]` The cleanup's merged placement, at the start of `load_evecs_quda`, was measured
against the same source without it, the tree `ab5011f5` merged and its parent commit on the
branch, with QUDA `ba501e4f8` on one DeltaAI node, in three A/B pairs. `ks_spectrum` with the
QUDA eigensolver on two random input sets: without it one eigensolve and 6 of 12 second-set
solves above the requested 1e-8; with it two eigensolves and all converged.
`ks_measure_current_hisq` with `WANT_CURRENT_GPU`: 16 of 32 second-set solves above tolerance
without, all converged with. `ks_spectrum` without `USE_EIG_GPU`, set 1 a physical 16³×48 HISQ
gauge configuration with an externally computed eigenpack and set 2 a random field reloading
the same eigenpack: the second set diverged and aborted without, and converged with. In each
pair the first set's correlators agreed to solver precision, so the placement removes nothing
a set loaded for itself.

## Exact-current preconditions

At the observed revision, `qudaExactCurrent` requires:

- both even and odd preserved deflation spaces;
- both parity mass tags to be exactly zero;
- at least the requested `eigargs.n_ev` vectors, which must be positive. From merge `016b02c97`
  (PR #1654) the call checks this and stops in `errorQuda` naming the sizes it found; before it,
  the requirement was unchecked;
- gauge and covariant-derivative operators compatible with the eigenvector
  storage precision; and
- a QUDA built with `QUDA_DIRAC_COVDEV`. Without it the call is still linked, and stops in
  `errorQuda` at its first covariant-derivative application `[source]`.

From the same merge the computation itself runs in the core behind `exactCurrentQuda`
([`../interface-layers.md`](../interface-layers.md)); these preconditions are still checked in
the adapter.

Having a zero-mass snapshot is not a substitute for those first two
conditions: the actual parity spaces must be loaded and tagged at mass zero
before the exact-current call. MILC's caller exists from `d17e9559`:
`ks_measure` built with `WANT_CURRENT_GPU` or `WANT_FN_CG_GPU` loads both parities
at mass zero in every input set that requests eigenpairs (`load_evecs_quda(fn, 1)`).
It calls `qudaExactCurrent` once per mass, or one to three times per mass-difference
group depending on the mass count.

The exact-current path uses eigensolver precision for its device fields and
operators, even when MILC's solve precision differs. Its host mass and current
arrays are interpreted at MILC's external precision.

## Debugging checklist

When reuse is unexpected or residuals change:

1. record the requested parity, mass, `naik_epsilon`, load mode, vector count,
   eigensolver precision, and batch size;
2. establish whether the parity space came from a fresh computation, MILC
   vectors, a QUDA vector file, or opposite-parity reconstruction;
3. distinguish the caller-supplied guess and source norm from the pre-deflation
   residual, deflation correction, and post-deflation initial residual;
4. check whether the operator changed without
   `qudaCleanUpDeflationSpace`;
5. distinguish resident-gauge invalidation from deflation-space invalidation;
6. use debug verbosity when a shifted-path residual check is needed; and
7. for exact current, verify both parity mass tags are zero rather than merely
   assuming the cached zero-mass snapshot is sufficient.

See [`../solvers/eigensolver.md`](../solvers/eigensolver.md) for native
eigensolver algorithm and search-space invariants. Apart from the four labelled
measurements above, this page documents source behavior; no validated stack yet covers the
exact-current path.
