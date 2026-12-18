---
title: QUDA staggered CG through MILC
summary: Operator contract, recurrence, precision behavior, memory objects, suitability, and runtime checks for MILC's QUDA staggered CG path.
scope: [software:quda, software:milc, solver:cg, fermion:staggered]
load_when: Selecting, configuring, sizing, debugging, or validating non-deflated QUDA CG for a MILC staggered solve.
evidence: source
sources:
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/CMakeLists.txt
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/invert_quda.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solve.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_cg_quda.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/dirac_staggered.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/dirac_improved_staggered.cpp
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/CMakeLists.txt
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/d_congrad5_fn_quda.c
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L923-L958
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_cg_quda.cpp#L78-L85
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_cg_quda.cpp#L440-L832
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp#L403-L424
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/setup.c#L521-L526
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/CMakeLists.txt#L207-L217
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/CMakeLists.txt#L207-L265
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/Makefile#L604-L619
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/d_congrad5_fn_quda.c#L136-L220
  - operator's benchmark records (the L2-breakdown observation)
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

# QUDA staggered CG through MILC

This page covers the native `QUDA_CG_INVERTER` reached through MILC's staggered
QUDA interface when no deflation space is attached. It describes the backend solve,
not the higher-level distinctions among MILC's `CG`, `CGZ`, and `UML` algorithms.
Those algorithms prepare different right-hand sides and parity sequences before
calling a parity solver; see
[`../../milc/internals/staggered-inverter-types.md`](../../milc/internals/staggered-inverter-types.md).

## Operator and solve contract

For the observed MILC interface, `setInvertParams` selects:

- `QUDA_CG_INVERTER`;
- `QUDA_MATPC_SOLUTION`;
- `QUDA_DIRECT_PC_SOLVE`;
- the even-even or odd-odd preconditioned operator selected by the MILC parity;
- `QUDA_ASQTAD_DSLASH` when long links are present, otherwise
  `QUDA_STAGGERED_DSLASH`; and
- mass normalization and a caller-supplied initial guess.

The parity-preconditioned staggered `M` implemented by QUDA is the Hermitian
normal-equation operator

```text
A_p(m) = 4 m^2 - D_pq D_qp,
```

on the selected parity. `DiracStaggeredPC::MdagM` and its improved-staggered
counterpart are deliberately undefined because `M` already represents the normal
operator. QUDA's solver factory rejects CG if the matrix reports that it is
non-Hermitian.

Do not transfer this contract to the staggered-MG path. The current MILC MG wrapper
solves the full, unpreconditioned Dirac system with outer GCR.

## How the iteration works

After preparing the parity field, CG:

1. computes `r = b - A x0` when initial-guess use is enabled, otherwise starts from
   `r = b` and a zero solution accumulator;
2. applies the sloppy-precision matrix once per Krylov iteration;
3. updates the solution, residual, and search direction with fused BLAS operations
   and global reductions; and
4. periodically performs a reliable update in the precise operator, recomputing
   `r = b - A x` and restarting the low-precision recurrence from that residual.

The solver can pipeline reductions and can accumulate several direction updates
before touching the precise solution, but the observed CG implementation hard-codes
precise rather than sloppy partial-solution accumulation. Increasing
`solution_accumulator_pipeline` can allocate additional sloppy direction fields and
is not a free tuning knob.

MILC passes `qic->max * qic->nrestart` as QUDA's `maxiter`. That is an iteration cap;
the source warns that QUDA's restart criterion is not MILC's restart criterion, so do
not interpret the product as a count of MILC-style restarts.

## Setup and reusable state

Plain CG has no eigensolver or multigrid setup. It still depends on QUDA's resident
gauge fields and on the operator identity represented by the fat and long links,
mass, parity, boundary phases, precision, and action parameters.

The solver object owns its Krylov workspace and is destroyed after the inversion.
Gauge residency can survive that solver object, subject to the MILC interface's
link-change notification and QUDA gauge-cache checks. A reused initial solution is a
caller concern; it is not a persistent CG search space.

## Build and stack requirements

The QUDA library must include the MILC interface and staggered Dirac operators:

```text
QUDA_INTERFACE_MILC=ON
QUDA_DIRAC_STAGGERED=ON
```

MILC must link QUDA and compile the improved-staggered CG backend, corresponding to
`HAVE_QUDA` and `USE_CG_GPU` in the observed source. Through MILC `6b9b8a06` both build
systems also enabled `USE_EIG_GPU` whenever the CG switch was on; from `d17e9559` (PR #99,
2026-10-06) the Makefile rule is commented out and `WANT_EIG_GPU` is set explicitly, while the
CMake build sets `GPU_EIG` from `GPU_FN_CG` through `a5f8f9fa` and honours an explicit
`GPU_EIG` from `ab5011f5` (PR #102, 2026-10-09). Through `a5f8f9fa` a Make build with the CG
switch and without `WANT_EIG_GPU` does not compile `[observed]`; from `ab5011f5` it compiles,
with MILC supplying host eigenvectors and no QUDA eigensolver. Either way the
coupling does not turn every solve into a deflated solve: runtime deflation is inactive when
the deflation count MILC passes is zero. Through `6b9b8a06` a build without `USE_EIG_GPU`
called the plain inverter; from `d17e9559` every QUDA CG call goes through the deflatable
entry with `n_ev_deflate` zero unless the propagator says `deflate yes`, eigenpairs were
requested, and no relative residual is set.

Build-option presence proves only that the path was compiled. A machine stack should
also validate one representative staggered solve at each precision and communication
mode that will be used.

## When to use it

Use this path when all of the following are true:

- the requested backend system is the Hermitian parity-preconditioned staggered
  normal equation;
- a lightweight solve with no low-mode or hierarchy setup is desired;
- the resident gauge and requested parity are valid for the current source; and
- a validated QUDA/MILC stack exposes the required precision and communication mode.

Plain CG is the source-level baseline for measuring whether the setup and persistent
memory of deflation or multigrid are justified. Source structure alone does not supply
that crossover; record the expected solve count and benchmark the executed path.

## When not to use it

Do not use this path:

- as a direct CG solve of the full staggered Dirac matrix—the full operator is not the
  Hermitian parity operator required by native CG;
- when the application requires a full-system MG-preconditioned solve rather than a
  parity normal equation;
- when the requested residual, precision, or operator combination has not been
  validated on the selected stack; or
- solely because an input file says `CG`: MILC set dispatch, initial-propagator rules,
  and multimass dispatch can select a different executed path.

If low modes dominate repeated solves, plain CG may remain correct but cease to be the
best amortized choice. That is a benchmark decision, not a universal source fact.

## Tunables and hard invariants

The primary solve controls are the L2 and optional heavy-quark tolerances, precise and
sloppy precision, reliable-update threshold, iteration cap, pipeline setting, and
initial-guess policy.

Keep these invariants explicit:

- CG requires a matrix that reports Hermitian.
- A zero-norm source is handled as a trivial solution by MILC's block parity wrapper before
  the QUDA call. The test is on the norm summed over all sources of the block.
- When advanced features are disabled for preconditioning, QUDA disables reliable
  updates and pipelining and forces a zero initial guess.
- The separate heavy-quark CG path does not support CG as a preconditioner and disables
  some advanced features. Deflation is an error on that path.
- Convergence of the iterated residual is not a substitute for the post-solve true
  residual when `compute_true_res` is enabled.

## Heavy-quark residual target

MILC's `rel_error_for_propagator` is not a looser alternative to `error_for_propagator`. On
this path they are two targets the solve must satisfy together, and setting the second changes
how the solve runs.

- `setInvertParams` in `lib/milc_interface.cpp` maps MILC's L2 target to `tol` and its
  relative (Fermilab heavy-quark) target to `tol_hq`, and enables the L2 and heavy-quark residual
  types for whichever target is nonzero. A zero target switches that criterion off.
- **A nonzero heavy-quark target also switches off mixed precision.** The same routine sets the
  sloppy precision equal to the precise one whenever the heavy-quark check is on, so the whole
  solve runs at the precise precision whatever sloppy precision the input requests.
- Any heavy-quark target sends the solve to `CG::hqsolve` in `lib/inv_cg_quda.cpp`, whatever
  the right-hand-side count. It stops only when the heavy-quark target is met just after a
  reliable update **and** the L2 target is either met or abandoned. It abandons L2 at "L2
  breakdown", logged as a warning of that name: at a reliable update where the residual has
  risen, either the residual norm is below 100 times the precise unit roundoff or the count of
  such increases has passed its cap.

**An L2 target below what the precision can reach therefore does not mean "heavy-quark only".**
Every solve first grinds the L2 residual to the precision floor, and only then does the
heavy-quark test decide it. In one production-scale benchmark, on an earlier QUDA `develop`
revision with an L2 target of 1e-16, every heavy-quark solve logged `L2 breakdown` and ended
near the double-precision floor. To stop on the heavy-quark criterion alone, set
`error_for_propagator 0`. MILC's own convergence flag tests the L2 residual only, so it is 0
on every such solve, and MILC's status line passes when either target is met `[source]`; judge
a heavy-quark solve from the returned residuals. Which to use is a precision decision, not an error to fix: treat
`L2 breakdown` on such solves as expected, and judge them by their final heavy-quark and true
residuals.

`[source]` **"The precision floor" here means an IEEE-double build.** From merge `016b02c97`
(PR #1654) a CUDA build can compute double precision in float-float, by default on some
architectures ([`../project.yaml`](../project.yaml), `QUDA_FPMP_FLOATFLOAT`). The solver's unit
roundoff then comes from the float-float type and is coarser than IEEE double's, so the floor an
L2 target can reach and the `L2 breakdown` threshold both sit higher. How much higher is not
measured here. Before comparing a residual floor between two builds, establish that both are
IEEE-double or both float-float.

**A block solve with a heavy-quark target is steered by its first right-hand side.** In
`hqsolve`, the reliable-update baselines, the L2-breakdown decision and the stall check read
only the first right-hand side's residuals, while the final convergence test covers all of
them. In a MILC `multisource` or `multicolorsource` set with a heavy-quark target, the other
right-hand sides therefore stop pursuing L2 when the first one breaks down, and their L2 floor
is not guaranteed to match a single-source solve; the MILC interface reports only the last
source's residuals (see below). This is source-derived and has not been exercised: before
relying on such a block solve, check every right-hand side's final residual in QUDA's output and
compare the results against single-source solves.

## Memory model

For each active right-hand side, the observed CG implementation owns:

- precise residual and solution-accumulator fields (`r` and `y`);
- sloppy search-direction and matrix-image fields (`p` and `Ap`);
- a separate sloppy residual when precise and sloppy precision differ; and
- any extra direction fields required by the solution-accumulator pipeline.

The working set scales approximately linearly with local parity volume and active
right-hand-side count. It sits on top of resident precise/sloppy gauge fields and QUDA
runtime allocations. There is no persistent eigenvector or coarse-grid hierarchy in
plain CG.

This inventory is the stable source contract, not a byte-exact capacity estimator.
Allocator pools, halo buffers, field order, gauge reconstruction, communication backend,
and concurrent right-hand sides affect the observed high-water mark. Use
[`staggered-memory.md`](staggered-memory.md) for source-exact object sizes, the explicitly
scoped Perlmutter A100 plain-CG fit, counter accounting, and companion calculator. Fit
populations and errors live in that script; measure the final candidate on its actual
stack.

## Runtime confirmation and correctness

Confirm the executed path from output and returned state:

1. At verbose logging, look for `Creating a CG solver` and `CG` iteration/summary lines.
2. In MILC timing output, identify the relevant `fn_QUDA` parity or block call. A
   single-source MG solve prints `fn_QUDA_MG`, but a block MG solve prints `fn_QUDA ... srcs =
   <n>` exactly as block CG does: tell those apart by line count, one per block for MG and two
   for CG or UML, or by the `mat_invert_block_mg:` lines.
3. Record selected parity, mass, Dslash type, source count, precise/sloppy precision,
   tolerance, iteration cap, and whether the initial guess was nonzero.
4. Check `num_iters`, the returned true residual, MILC's convergence flag, and an
   application-level residual or solution comparison appropriate to the workflow.
5. Treat a maximum-iteration warning, non-finite residual, or disagreement between
   iterated and true residual as a failed validation even if a timing was printed.

For multi-source calls, the observed MILC interface reports the last source's true
residual fields and uses QUDA's block-solver iteration convention. Record source count
and batching before comparing that number with sequential solves.

## Limitations and version sensitivity

This page is exact for the observed QUDA and MILC revisions. In particular, it relies on
the current MILC parameter mapping, the parity-preconditioned staggered `M` convention,
and the current CG workspace/reliable-update implementation. Recheck these files when
upgrading either repository.

This source-backed page intentionally gives no universal timing rank against deflated CG
or multigrid and no fitted memory constant.
