---
title: QUDA staggered multigrid through MILC
summary: Full-system GCR-MG structure, hierarchy lifecycle, build and decomposition constraints, memory objects, suitability, and runtime checks for MILC staggered solves.
scope: [software:quda, software:milc, solver:multigrid, fermion:staggered]
load_when: Selecting, configuring, sizing, debugging, or validating QUDA staggered multigrid through MILC.
evidence: source
sources:
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/CMakeLists.txt
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/CMakeLists.txt
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/milc_interface_internal.hpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/multigrid.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solve.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/transfer.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/block_orthogonalize.hpp#L86-L95
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/coarse_op.cuh
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/interface_quda.cpp
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/CMakeLists.txt#L34-L48
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/CMakeLists.txt#L207-L265
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/mat_invert.c
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L2318-L2347
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L2242-L2256
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L2353-L2373
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/milc_interface_internal.hpp#L45
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/interface_quda.cpp#L2994-L3095
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L73-L202
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L204-L237
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L341-L366
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L437-L471
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L350
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L530
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L190
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L737-L772
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/coarse_op_mma_launch.h#L338-L356
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L66-L71
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L107-L108
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L535-L545
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L602-L619
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L1285-L1321
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L1553-L1557
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/vector_io.cpp#L86-L133
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/eigensolve_quda.cpp#L295-L304
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/milc_interface_internal.hpp#L273-L294
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L55-L87
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L402-L414
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L533
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L541-L549
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L667-L690
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/invert_quda.h#L824-L866
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/invert_quda.h#L685
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp#L83-L158
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp#L265-L285
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/mat_invert.c#L619-L664
  - https://github.com/milc-qcd/milc_qcd/commit/db6adc7d7bdc58910b58ff6fbca10e055a86c216
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/setup.c#L559-L577
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/setup.c#L748-L826
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/mat_invert.c#L645-L656
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L161-L164
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L498-L505
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L650-L657
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp#L666-L689
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/dirac_coarse.cpp#L578-L587
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp#L265-L309
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_gcr_quda.cpp#L207-L213
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/eigensolve_quda.cpp#L296-L304
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/check_params.h#L1106-L1110
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/milc_interface_internal.hpp#L41-L42
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L45-L46
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L269-L270
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L468-L469
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/staggered_kd_build_xinv.cu#L209-L251
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/staggered_kd_reorder_xinv.cu#L82-L86
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/solver.cpp#L403-L425
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_gcr_quda.cpp#L307
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_gcr_quda.cpp#L348-L351
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_gcr_quda.cpp#L350-L351
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/inv_ca_gcr.cpp#L150
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/transfer.cpp#L145-L167
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda.h#L688-L689
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L275-L325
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

# QUDA staggered multigrid through MILC

The observed MILC “MG” path is a full staggered Dirac solve with outer
`QUDA_GCR_INVERTER` and a reusable QUDA multigrid preconditioner. The outer solver is
not `QUDA_MG_INVERTER`; that enum identifies the attached preconditioner through
`inv_type_precondition`.

This distinction determines the operator, residual, memory model, and runtime messages.
It also makes the path non-equivalent to MILC's parity-normal-equation CG call.

## Operator and solve structure

The MILC interface fixes the outer solve to:

```text
inv_type              = QUDA_GCR_INVERTER
inv_type_precondition = QUDA_MG_INVERTER
solution_type         = QUDA_MAT_SOLUTION
solve_type            = QUDA_DIRECT_SOLVE
gcrNkrylov            = 15
pipeline              = 16
```

Thus GCR solves the full naive or improved-staggered Dirac system. The parity field in
`QudaInvertArgs_t` is currently a dummy for this path; source parity is a property of the
right-hand side, not a request for an even-only or odd-only MG solve.

Each preconditioner application executes a recursive multigrid cycle. Depending on the
level and its parameters, that cycle performs pre-smoothing, residual construction and
restriction, a coarse solve or another recursive cycle, prolongation of the correction,
and post-smoothing. The outer flexible GCR recurrence retains a Krylov basis and applies
the full fine operator to converge the requested residual.

## Hierarchy construction

`qudaMultigridCreate` loads the fat/long gauge fields, reads the MILC-interface MG
parameter file, builds a `QudaMultigridParam`, and calls `newMultigridQuda`. The default
interface constructs four levels:

1. the fine staggered or asqtad operator;
2. a Kahler–Dirac-transformed level, using optimized KD by default;
3. one or more aggregation-coarsened levels with generated near-null vectors; and
4. the coarsest solver, optionally with eigensolver deflation when its configured
   `nvec` is positive.

For optimized KD, the top transfer has geometric block size one and uses the fine color
count. Coarse KD instead requires `2 x 2 x 2 x 2` blocking and exactly 24 coarse vectors.
Subsequent aggregation levels generate and block-orthonormalize near-null vectors and
build coarse link fields.

**`dagger_approximation` changes how the KD block inverse is built, not the hierarchy's shape.**
With optimized KD the KD-transformed level applies the inverse of the fine operator's
Kähler–Dirac block (`lib/multigrid.cpp:468-469`), and every coarser operator is built from that
level. The default is `false` in both QUDA
(`lib/check_params.h:1106-1110`) and the MILC interface
(`include/milc_interface_internal.hpp:42`; parsed at `lib/milc_interface_internal.cpp:45-46`,
passed on at lines 269-270): the inverse is built by a batched matrix inversion in single
precision (`lib/staggered_kd_build_xinv.cu:209-234`). `dagger_approximation true` copies the block
`X` in its place, rescaled by `1/(4 (max|X|^2 + m^2))` so that its norm matches the inverse's in
the free field (`lib/staggered_kd_reorder_xinv.cu:82-86`): a scaled `X^dagger` standing in for
`X^-1`. The field has the same geometry either way (`lib/staggered_kd_build_xinv.cu:251`), so
the approximation saves only the one-time inversion in setup. QUDA logs
`Using the dagger approximation to Xinv` at verbose level when it is on (line 240), which
confirms the executed path. `[source]` at `c1224c588`. Call `false` the true KD inverse, not an
"exact dagger": setting it restores QUDA's default rather than selecting a special mode.

The parameter file controls level count, preconditioner precision, KD transfer type,
aggregation sizes, near-null counts and setup solves, smoothers, coarse solvers, MMA
flags, optional vector I/O, coarsest-level deflation, and multi-source batch size. Some
top-level choices remain prescribed by the interface rather than the file, including the
full outer solve and GCR.

For the four-level optimized-KD hierarchy, use this index crosswalk:

| Executed level | MILC parameter-file index | Tool argument | Meaning |
|---|---|---|---|
| `0`, fine operator and KD transfer | interface-fixed `n_vec[0] = 3` and unit KD block | none | optimized-KD fine-color transfer |
| `1`, KD pseudo-fine | `nvec 1`, `geo_block_size 1`, `setup_* 1` | `--nvec1`, `--block1` | first user aggregation constructs level 2 |
| `2`, intermediate coarse | `nvec 2`, `geo_block_size 2`, `setup_* 2` | `--nvec2`, `--block2` | second user aggregation constructs level 3 |
| `3`, coarsest solve/deflation | `nvec 3` | `--nvec3` | requested deflation-vector count, not a coarse color |

Which keys select generated coarse-color kernels — and so must appear in
`QUDA_MULTIGRID_NVEC_LIST` — depends on the level count, because the last `nvec` key is a
deflation count rather than a coarse colour. **At four levels** `nvec 1` and `nvec 2` are
coarse colours and must be in the list; `nvec 3` is the coarsest deflation count and must
not. **At three levels** only `nvec 1` is a coarse colour; `nvec 2` is the coarsest
deflation count, and there is no `nvec 3`. **At five levels** `nvec 1`, `nvec 2` and `nvec 3`
are coarse colours and `nvec 4` is the coarsest deflation count. Checking the four-level rule
against a three-level file therefore requires a compiled colour that the run never uses, and
misses none that it does; against a five-level file it misses the third colour.

<a id="level-naming"></a>
### Numbered symbols are level indices; role names are roles

**A numbered symbol names an executed level, not a position in the hierarchy.** `V2` and `V3`
are the global grid volumes at executed levels 2 and 3. They coincide with "the coarsest grid"
only for the four-level hierarchy tabulated above; a three-level hierarchy's coarsest grid is
level 2, so its coarsest volume is `V2` and its coarsest density is `nvec_2 / V2`.

Three rules follow, and the third is the one that is easy to get wrong:

1. **Use role names in any statement meant to hold at more than one level count** —
   `coarsest_global_volume`, `coarsest_vector_density`, `coarsest_cell_aspect`. These are what
   [`quda-staggered-decomposition.py`](../../../tools/quda-staggered-decomposition.py) always
   reports. It emits the numbered aliases `V3_global` and `nu3` only for a four-level hierarchy,
   `V2_global` only for a three-level one and `V4_global` and `nu4` only for a five-level one,
   so an alias cannot outlive its level count.
   `coarsest` is the canonical role word throughout this handbook; `terminal` appears in some
   campaign records as a synonym for the same grid and is normalized to `coarsest` on import.
2. **Use a numbered symbol only where the level count is fixed** by the surrounding text or by
   an explicit statement. Read a numbered symbol from another page or corpus as naming a
   *different grid* unless that page's level count matches.
3. **Renaming a quantity does not rescope a band.** `coarsest_global_volume` is well defined at
   any level count; `V3 >= 10000` is a threshold fitted on four-level hierarchies. Rewriting the
   threshold in role-based form does not make it apply at three levels — it silently converts a
   level-scoped advisory into a level-independent one, which is the extrapolation
   [`calibration.md`](staggered-multigrid/calibration.md) excludes. **Every numerical band
   therefore carries its fitted level count inline, next to the number**, and the decomposition
   tool declines to evaluate a band outside the level count it was fitted at, reporting
   `empirical_screen.evaluated = false` rather than an empty advisory list.

The distinction is between a *quantity*, which is role-based, and a *band*, which is
population-scoped. Only the first travels for free.

MILC `use_mma` selects QUDA's tensor-core matrix-multiply-accumulate path. In the
observed memory path it can retain extra MILC-order/AoS coarse-gauge copies and ghosts.
It is independent of active multi-right-hand-side batch width: `use_mma = true` does not
mean multiple sources, and a batch-width setting does not by itself enable MMA.

`[source]` Merge `c1224c588` (PR #1540) reworked this path. `QudaMultigridParam` gained a
per-level `collapse_mrhs` flag, which packs a batch of right-hand sides into one wider coarse
field and requires the MMA dslash on that level and the MMA transfer on the level above; the
MILC interface sets it only from the environment variable `QUDA_MILC_MG_COLLAPSE_MRHS`
([`../runtime-environment.md`](../runtime-environment.md)), which no stack here has run. An
MMA transfer now keeps its vectors in one field of the MMA order in place of the native-order
field, which was previously its only copy. Because the struct grew, a MILC built against
earlier QUDA headers must be recompiled, not relinked. Every `use_mma` memory and throughput
observation in this handbook predates the merge.

## Reuse, updates, and cleanup

MILC stores the MG object in one static process-global `mg_preconditioner` pointer.
It creates the hierarchy when notified that fermion links are fresh and the pointer is
null. An update is issued by `qudaInvertMG` / `qudaInvertMsrcMG` whenever the gauge field is
invalid, the mass changed, or MILC's fresh-link signal arrived. **Through MILC `6b9b8a06` that
signal was still in force on the very first solve after `qudaMultigridCreate`**, sent by the
same code path that created the hierarchy, so the first solve after setup always performed an
update at unchanged links and mass. From merge `db6adc7d` (PR #100, 2026-10-06) the create
consumes the signal and the first solve runs no update, announced by
`fresh-link signal consumed by hierarchy creation; no first-solve MG update`. `[source]` at
QUDA `c1224c588` / MILC `6b9b8a06` and `a5f8f9fa`. Which kind is decided by the
`mg_rebuild_type` argument MILC passes, and the two are not a "cheap" and "thorough" version of
one thing:

- a **thin** update swaps the fine operators' gauge-field pointers and calls `setMass` on them,
  and, for an optimized-KD transfer, does the same on the level-0 KD operators through
  `resetStaggeredKD`. It allocates nothing and touches no coarse level. It does **not** rebuild
  the KD inverse — a source to-do at the observed revision — so after a mass change the KD
  inverse and every level below the fine one describe the **old** mass, while the outer solve
  stays exact. At unchanged links and mass, which was the first-solve case before `db6adc7d`,
  thin is exact and free;
- a **full** update deletes and recreates the fine Dirac objects and then resets every level:
  re-orthonormalises the existing near-null vectors, re-coarsens each level, rebuilds the KD
  inverse **while the old one and its sloppy copy are still held**, recreates the smoothers and
  coarse solvers, and re-runs `MG::verify` if enabled. It never regenerates near-null vectors:
  the MILC interface hard-codes `setup_maxiter_refresh` to zero, so the refresh branch is dead.
  What it does with a resident coarsest eigenspace depends on the coarsest solver; see below.

**A full update keeps the coarsest eigenspace only when the coarsest solver is not a normal-equation
wrapper.** `[source]` at QUDA `c1224c588`. The MILC interface sets `preserve_deflation` true
unconditionally (`milc_interface_internal.cpp:533`). On a full update `MG::reset` destroys the
coarse solver, extracting its deflation space first when `deflationSpaceSize()` is nonzero
(`multigrid.cpp:541-549`), and the rebuilt solver takes it back and recomputes only the eigenvalues
in a one-iteration dummy solve (`:668-690`). That size query is not virtual: it reads the outer
solver object's own vector list (`invert_quda.h:685`). `gcr`, `ca-gcr` and `bicgstab-l` are direct
solvers and preserve the space. `cgnr` and `ca-cgnr` (and `cg3nr`, which the MILC parser does not
accept) are all built as one wrapper that holds an inner solver (`solver.cpp:89-91`, `:156-158`;
`invert_quda.h:866`), so the query returns zero, nothing is extracted, and the rebuilt solver's
dummy solve reconstructs the space (`solver.cpp:265-285`): it reloads the coarsest `mg_vec_infile`
when one is named and otherwise **reruns the whole coarsest eigensolve**. The `cgne` forms are built
the same way and are affected by the same construction. `[observed]` once for `cgnr` with a vector
file: the file was read again inside the full update, with no extract or transfer line in the log;
the no-file rerun is read from source. **Actionable consequence:** with a normal-equation coarsest
solver, price every full update as a coarsest reload or a fresh eigensolve, and prefer a thin-update
policy, or a direct coarsest solver, where full updates recur.

**The full update's KD rebuild is a memory transient in the steady-solve phase**, sized in
[`staggered-memory.md`](staggered-memory.md); it has been observed to be the allocation that fails
in a run whose setup completed.

**Which update MILC asks for is decided by a field that, before merge `db6adc7d`, the input
could only set for one set type.** Through `6b9b8a06`, `ks_spectrum` read `rebuild_type` for
`multisource` and `multicolorsource` sets into a per-set array that **nothing copied** into the
inverter control block the solver reads, read it for `multimass` sets into that control block
directly, and never read it for `single` sets. Under a multigrid build the control block's default
is `FULL` (the enum's zero value in a zero-initialised global), so at those revisions **every
`single`, `multisource` and `multicolorsource` set took a full update on the first solve whatever
the input said, and only a `multimass` set could request `THIN`**; a `multimass` set of one mass
takes the single-source MG path, so the recipe there was `set_type multimass` sets of one mass
each. From `db6adc7d` the per-set value reaches the control block, `single` sets read the keyword
per propagator, and the choice in effect is echoed per propagator. The set-type dispatch, the
grammar change, and the timer-line consequence are in
[`../../milc/internals/staggered-inverter-types.md`](../../milc/internals/staggered-inverter-types.md).

The requested rebuild mode is consulted only when an update is required. It does not
force work on every solve.

The observed MILC source explicitly notes that changing `mgparamfile` after the static
object exists is not detected. Treat the parameter-file identity as part of the MG
object's lifecycle: destroy and recreate the object rather than assuming a new filename
will reconfigure it.

`mat_invert_mg_cleanup` calls `qudaMultigridDestroy`; use it as a terminal cleanup in the
observed implementation. The static pointer is not reset to null after destruction, so
creating another hierarchy in the same process after that cleanup requires a source fix
or an audited lifecycle wrapper.

Stored near-null vectors carry a further lifecycle boundary that is invisible to the
hierarchy parameters: a set saved in QIO partfile format is readable only under the rank-grid
factorization that wrote it. See
[`../internals/vector-io-layout.md`](../internals/vector-io-layout.md) before reusing saved
vectors across a placement change.

<a id="vector-files"></a>
### Saving and loading the hierarchy's vectors

The MG parameter file names the files level by level `[source]` at QUDA `c1224c588`:

- `mg_vec_outfile <L> <prefix>` saves level `L`'s near-null vectors when that level's
  generation ends, to `<prefix>_level_<L>_nvec_<n>`, where `n` is the file's `nvec <L>`.
  `mg_vec_infile <L> <prefix>` loads that name instead of generating. `L` is the parameter
  file's level index, the one `nvec <L>` uses. Level 0's transfer is the KD one, not an
  aggregation, so it has no near-null vectors; QUDA's save and load paths print a warning there.
- On the coarsest level the same two keys name the **coarsest eigenvectors**, as
  `<prefix>_level_<L>_defl_<n>` with `n` the coarsest deflation count: `_level_3_defl_2048` for
  `nvec 3 2048` in a four-level file.
- **Under `coarse_solve_type <coarsest> direct-pc` the coarsest eigenvectors are one parity, so
  their files hold half the coarsest volume.** The MILC interface maps `direct-pc` on a coarse
  level to a `MATPC` solution. The coarsest solver is then a `PreconditionedSolver` on the
  even-odd operator, which hands its inner solver a one-parity source. Every deflating QUDA
  solver clones its deflation space from that source, and the MILC MG path sets
  `io_parity_inflate` false, so the save writes the vectors as they are. Under `direct` both
  the space and the file cover both parities. Size a vector bank and its write time from the
  parity actually solved. Read at `c1224c588`. Observed once, in a four-level partfile save: the
  coarsest file was exactly half the both-parity byte count, while levels 1 and 2 matched
  theirs to within QIO headers.
- **The coarsest level's file format comes from `deflate_vec_partfile`; `mg_vec_partfile` on
  that level is parsed and ignored.** `mg_vec_partfile <L>` sets the format of every other
  level. A four-level file that sets `mg_vec_partfile 3 true` and leaves `deflate_vec_partfile`
  unset writes its eigenvectors single-file, the format a multi-node write damages on NFS
  ([`../../qio/parallel-singlefile-writes.md`](../../qio/parallel-singlefile-writes.md)).
- A field below single precision is written in single, so half-precision near-null vectors take
  twice their device footprint on disk. Before writing, all of the level's vectors are copied to
  host memory at once on every rank; at a large level 1 that is gigabytes of host memory per rank.
- Each write prints `Start saving <N> vectors to <file> in PARTFILE format` (or `SINGLEFILE`).
  Confirm the format from that line, not from the parameter file.

Evidence: read from source only. No saved set has yet been read back on a stack recorded here.

## Cost structure

Separate these costs in every measurement:

- gauge load and hierarchy setup or update;
- near-null generation, orthonormalization, and coarse-operator construction;
- optional coarsest-level eigensolver setup;
- one recursive MG preconditioner application per outer GCR step;
- outer fine-operator work and GCR orthogonalization; and
- multi-source batching, residual checks, and any vector I/O.

Hierarchy setup is reusable only across solves for which its links, mass/update policy,
parameter file, decomposition, and other operator state remain valid. A timing that
omits setup answers a different question from end-to-end time. Always state the solve
count over which setup is amortized, and take it from the **production** campaign rather than
from however many solves a tuning or benchmark trial ran — the trial runs few by design, to
price setup and recurring cost cheaply
([`../../../conventions/measurement.md`](../../../conventions/measurement.md)). Because MG's
one-time cost is large relative to one solve, the ranking of two hierarchies routinely inverts
between a low and a high production count, so a cost share or a winner reported without its
solve count is not a partial answer but a wrong one.

## Build and stack requirements

QUDA must compile the MILC interface, staggered operators, and multigrid:

```text
QUDA_INTERFACE_MILC=ON
QUDA_DIRAC_STAGGERED=ON
QUDA_MULTIGRID=ON
```

MILC must link QUDA, enable its improved-staggered GPU CG backend, and define the MG
path (`HAVE_QUDA`, `USE_CG_GPU`, and `MULTIGRID` in the observed source). The Makefile
switches are `WANTQUDA`, `WANT_FN_CG_GPU`, and `WANT_MULTIGRID`, and the CMake build at
`6b9b8a06` used the same names; from `d2fd151f` (PR #95, 2026-10-06) CMake spells them
`WANTQUDA`, `GPU_FN_CG`, and `GPU_MULTIGRID`.

QUDA compiles coarse-color and multi-right-hand-side kernels for configured lists. Every
requested coarse colour must be represented in `QUDA_MULTIGRID_NVEC_LIST` — `nvec 1` and
`nvec 2` at four levels, `nvec 1` alone at three, `nvec 1`, `nvec 2` and `nvec 3` at five,
since the last `nvec` key is a deflation count — while a selected active multi-source batch
shape must be represented in
`QUDA_MULTIGRID_MRHS_LIST`. These are separate checks from the runtime
`use_mma` switch. The QUDA defaults are not proof that an arbitrary MILC `nvec` or batch
size was instantiated. A batch padded up to an instantiated width can stall at QUDA
`00c7ef33d`; see [the padded-batch stall](staggered-multigrid/diagnostics.md#padded-batch-stall).

**The active width is the parameter file's `block_solver_batch_size`, and a value of `1` silently
unblocks.** `[source]` at QUDA `c1224c588`: `qudaInvertMsrcMG` solves a
multi-source set in consecutive batches of that many right-hand sides, and `-1`, the default when
the line is absent, means the whole set in one batch (`lib/milc_interface.cpp`,
`include/milc_interface_internal.hpp`). The single-source entry point calls the same function with
one source, so a file tuned only on one-RHS solves can carry any value with no visible effect —
and then runs a `multicolorsource` set as one-RHS solves. Before using such a file for a blocked
solve, set the line to the intended width or `-1`, and record it with the width actually run.

The `mg-staggered` build profile and
`machines/perlmutter/stacks/quda-cuda13-mg-staggered-2026q3/stack.yaml` record one validated
native QUDA path on `gpu-a100-40`. Its synthetic unit-gauge test covers the listed
hierarchy, generated coarse-color set, QMP backend, and `sm_80` target; it does not validate
a linked MILC executable, other hierarchy shapes, `gpu-a100-80`, or production performance.
The linked MILC layer is recorded separately in
[`milc-cuda13-quda-ks-spectrum-mg-2026q3`](../../../machines/perlmutter/stacks/milc-cuda13-quda-ks-spectrum-mg-2026q3/notes.md),
which is itself narrow. On Horizon `gpu-gb200` the pair is
[`quda-cuda13-mg-staggered-2026q4`](../../../machines/horizon/stacks/quda-cuda13-mg-staggered-2026q4/notes.md),
the same native test on one board, and
[`milc-cuda13-quda-ks-spectrum-mg-2026q4`](../../../machines/horizon/stacks/milc-cuda13-quda-ks-spectrum-mg-2026q4/notes.md),
one four-level hierarchy built from scratch at one and two boards, with solves checked only at a
heavy mass on a synthetic field. Require a stack whose scope matches the intended run rather than
generalizing from any bounded validation.

## Geometry and decomposition constraints

Each aggregation block acts on the local lattice at that level. QUDA's transfer
constructor checks each requested block size and, when invalid, repeatedly halves it
while warning until it finds a usable value or reaches zero and errors. A usable block
must divide the local extent and produce a supported even coarse extent; the x direction
also cannot collapse to a single block in the rejected case.

This behavior means the input `geo_block_size` is not necessarily the executed block
size. Confirm the `Transfer: using block size ...` message for every aggregation level.

Additional hard constraints include:

- optimized KD requires unit geometric block volume and fine-color `Nvec`;
- coarse KD requires block size two in all four dimensions and `Nvec = 24`;
- an aggregation coarse space may not exceed the degrees of freedom in its aggregate;
- the aggregate itself is capped, by three predicates rather than one: block
  orthogonalization requires the block's **product** to be **not `1`**, **even**, and **at
  most `1024`**. All three act on the **executed** block, after QUDA's halving, and on
  **every** aggregation transfer rather than only the first. They never act on a KD transfer
  at all, because `Transfer::reset` returns early for the three KD types — which is why
  "optimized KD requires unit geometric block volume" and "an aggregate may not be `1`" are
  not in conflict. **A requested product above `1024` is therefore not by itself illegal.**
  `4 6 6 8`, product `1152`, aborts where the local `t` extent is `48` and passes where it is
  `24`, because there the `t` block halves to `4` and the executed product is `576`. Screen
  the executed block — `effective_block` and `block_volume` in the decomposition tool — never
  the requested one. The cap is on the block rather than the local extent, so whatever
  survives halving places a hard floor of `fine global volume / 1024` under the coarsest
  volume of any single aggregation;
- the current top-level MG constructor accepts only `QUDA_DIRECT_SOLVE` for the outer
  system;
- each smoother solve type must be direct or direct-preconditioned; and
- improved-staggered long-link coarsening requires aggregate extent at least three in
  each coarsened direction unless `allow_truncation` explicitly permits dropping those
  long-link contributions. This binds on the **first** aggregation, where the improved
  operator still carries long links, and never on a coarse-to-coarse stage; with
  `allow_truncation` false, QUDA's default, it is a hard error rather than a silent
  adjustment. Combined with the level-1 even requirement, a first-stage extent must be
  even and at least four; and
- with `use_mma true`, the coarse gauge colour `2*nvec_(L-1)` must be one of `12, 48,
  64, 128, 192`; other values abort in coarse-operator construction. This restricts the
  usable near-null counts to `{6, 24, 32, 64, 96}` and is **independent of**
  `QUDA_MULTIGRID_NVEC_LIST`. The constraint acts on the derived coarse gauge colour, not
  on the requested `nvec`, which is why a value such as `nvec_1 = 48` can be a legal
  aggregation and a compiled coarse colour and still fail at runtime. This is the second
  constraint that turns on `2*nvec_(L-1)` rather than `nvec` itself — coarse-operator
  cost, which scales as `(2*nvec)^2`, is the other.

  **That colour rule is necessary, not sufficient: the coarse-to-coarse build is
  instantiated per colour PAIR.** `[source]` at QUDA `c1224c588`,
  `lib/coarse_op_mma_launch.h`: a coarse operator built from an already-coarse level has
  MMA kernels only for the (fine colour, coarse colour) pairs `6->6, 24->24, 24->32,
  24->64, 24->96, 32->32, 32->64, 64->64, 64->96, 96->96`, and every other pair reaches a
  catch-all that aborts with `MMA implementation not available for fineColor = .. coarseColor
  = ..`. The colours here are near-null counts. The first aggregation out of the KD level is
  not such a build, so the rule binds only from the second aggregation on — in a four-level
  MILC parameter file the pair (`nvec 1`, `nvec 2`); in a five-level file the two pairs
  (`nvec 1`, `nvec 2`) and (`nvec 2`, `nvec 3`); a three-level hierarchy has none.
  `nvec 1 = 32` with `nvec 2 = 96` passes the colour rule and `QUDA_MULTIGRID_NVEC_LIST`,
  and still aborts at the first coarse-to-coarse build, which in a generating run comes only
  after the level-1 near-null generation has been paid for. So with MMA on, `nvec 1 = 32`
  admits `nvec 2` in `{32, 64}`, `24` admits `{24, 32, 64, 96}`, and `64` admits `{64, 96}`,
  and **changing one level's `nvec` can make the hierarchy illegal through its neighbour's**.
  Re-read the table from the header at the revision being built; it is a list of
  instantiations, not a rule QUDA derives.

Decomposition choice therefore changes both legality and the executed hierarchy. Check
it before allocating a long setup job; do not infer validity from global lattice
divisibility alone.

**Two different quantities are called "aggregate size" in QUDA, and both appear in errors that
say so.** Block orthogonalization's is the bare geometric product of the executed block, and it
is what the `1024` cap binds. The transfer constructor's is that product multiplied by the fine
colour and the spin factor, and it bounds `nvec` — `Requested coarse space %d larger than
aggregate size %d`. The decomposition tool names them apart, per level, as `block_volume` and
`aggregate_space_capacity`.

Reading the wrong one is not hypothetical. A four-level candidate was recorded as
`∏block1 = 256 <= 1024` when its first-aggregation block volume was `1024`, exactly at the cap;
the `256` was the *second* aggregation's space capacity, read off the wrong level. The candidate
was still legal, so nothing failed — only the stated margin, from an apparent 75 percent
headroom to none, and every later claim that rested on it. **The quantity the cap binds is
`block_volume`, at the level in question.** The tool reports `block_volume_cap` and
`block_volume_headroom` beside it, so there is one number to read rather than four to choose
between; a headroom of zero means no extent of that block may be widened, only traded.

**A block extent that is not a power of two restricts which rank counts are legal, not
merely which are efficient.** The local extent in that direction must stay divisible by the
block, so the block's odd factors propagate into the rank count. A first-aggregation `t`
extent of `6` on a global `t` of `96`, for instance, admits only `1, 2, 4, 8, 16` ranks in
`t`; with spatial ranks dividing a power-of-two extent the total rank count is then itself a
power of two, and the node ladder has no intermediate rung. A rank geometry outside that set
does not merely perform poorly — the block is halved until it reaches an illegal odd or unit
extent and the build errors out. Enumerate the legal ladder with the decomposition tool
before assuming a node count exists between two you have already run.

Use the source-scoped preflight tool before sizing:

```bash
python3 "$LQCD_HANDBOOK/tools/quda-staggered-decomposition.py" \
  --global 64 64 64 96 --ranks 2 2 2 3 \
  --block1 4 4 4 4 --block2 2 2 2 2 \
  --nvec1 64 --nvec2 96 --nvec3 0 \
  --compiled-nvecs 24 64 96 112 128
```

It emulates the current transfer constructor's halving, keeps requested and effective
blocks separate, checks aggregate, long-link, and compiled-`nvec` constraints, and reports
global and local coarse volumes. Pass `--mma` to check the coarse gauge colour against
QUDA's supported MMA set and the coarse-to-coarse colour pair against its instantiated
pairs; the results appear as `build_capability.QUDA_MMA_COARSE_GAUGE_COLOR.status` and
`build_capability.QUDA_MMA_COARSE_COLOR_PAIR.status`, each `unchecked` unless `--mma` or
`--no-mma` is supplied, and the pair check is `not-applicable` below four levels. Pass
`--allow-truncation` to enumerate the truncated long-link space deliberately. A five-level
hierarchy is `--levels 5` with `--block3`, `--nvec3` as the third coarse colour and
`--nvec4` as the coarsest deflation count; every per-step rule, the compiled-colour list and
both MMA pairs are then checked one aggregation deeper, and the four-level corpus screens
are declined as they are at three. Every result is derived from the supplied global lattice
and rank geometry; there is no built-in lattice size or lattice-spacing default. The
`build_capability.QUDA_MULTIGRID_NVEC_LIST.status` field is `pass` or `fail` only when
`--compiled-nvecs` is supplied; otherwise it is explicitly `unchecked`. A geometry
`source_status: pass` with an unchecked build capability is not proof that the executable
contains the requested coarse-color kernels.

For the observed optimized-KD MILC hierarchy, the first true
aggregate has coarse-space capacity `3*b1/2`, while the next uses
`nvec_1*b2`: coarse `ColorSpinorField` color is `nvec_1` with spin stored separately,
even though the corresponding coarse **gauge** field combines them into color
`2*nvec_1`.

Adding `--corpus-advisories` applies a separate, provisional screen mined from three
ensembles: warn below `coarsest_global_volume = 10000` sites or above coarsest-cell aspect
1.5 — both fitted at four levels, and the tool declines to evaluate them at any other level
count ([level naming](#level-naming)). Those warnings are empirical tuning evidence, not
QUDA errors. The tool's source status remains
independent, and runtime `Transfer: using block size ...` output remains authoritative.

## Empirical tuning guidance

This page owns the current source and interface contract. The
[`calibration manifest`](staggered-multigrid/calibration.md) defines the population,
literal mass convention, advisory-specific exclusions, and meaning of “closely matched”
for the separately labelled `perlmutter-a100-staggered-mg-2024-2026` retrospective.
The following action leaves carry its guidance:

- [`staggered-multigrid/hierarchy-and-setup.md`](staggered-multigrid/hierarchy-and-setup.md)
  for global coarse geometry, `coarsest_vector_density`, and the level-1
  setup-tolerance knee;
- [`staggered-multigrid/coarse-deflation.md`](staggered-multigrid/coarse-deflation.md)
  for the fitted coarse-spectrum envelope, filter-window feedback, restart diagnostics,
  and workload-derived deflation schedules;
- [`staggered-multigrid/tuning.md`](staggered-multigrid/tuning.md) for the ordered tuning
  gates and stop rules; and
- [`staggered-multigrid/diagnostics.md`](staggered-multigrid/diagnostics.md) for setup,
  hierarchy, and eigensolver triage.

Their numerical bands are corpus advisories, not QUDA invariants or solver-global
defaults. The handbook intentionally withholds retrospective solver timing and crossover
values; derive those from matched target-workload measurements and the compatible-reuse
cost model.

## When to use it

Use this path when:

- the application intends a full-system staggered solve rather than an exposed
  single-parity normal equation;
- a legal hierarchy and compiled coarse-color set exist for the selected local geometry;
- the hierarchy can be reused or updated across enough compatible solves to justify
  setup and resident memory;
- a validated machine stack supports the selected precision, communication, MMA, and
  multi-source batch width; and
- setup, solve, true residual, and application correctness can all be measured.

MG is structurally suited to cases where eliminating slow error components through a
hierarchy is valuable across repeated solves. Source code alone does not determine the
mass, volume, solve count, or machine at which it beats CG or deflated CG.

## When not to use it

Do not use this path when:

- the build lacks any required QUDA/MILC capability or requested coarse-color
  instantiation;
- local dimensions cannot support the effective KD and aggregation hierarchy;
- an asqtad aggregation is too small for long links and dropping them is not an accepted
  approximation;
- the workflow requires a caller-provided nonzero initial guess—the observed interface
  marks MG initial-guess handling as broken because of its sign convention;
- the parameter file or represented operator changed but the static hierarchy cannot be
  safely destroyed and recreated or updated;
- one-off setup and memory cannot be amortized within the stated solve count; or
- only steady-state solve timing can be measured while the decision requires end-to-end
  cost.

Do not compare its outer iteration count numerically with parity CG iterations. The
operators, recurrence, and work per iteration differ.

## Tunables and hard invariants

The major hierarchy controls are level count, KD transfer type, aggregation blocks,
near-null counts, setup solver and iteration cap, null/coarse precision, pre/post
smoothing, coarse solver/tolerance/cap, coarsest deflation, vector I/O, MMA use,
long-link truncation, rebuild type, GCR basis, and right-hand-side batch size.

The current interface also fixes behavior that should not be mistaken for a tuned input:

- outer solver: GCR;
- outer system: full `M`, direct solve;
- outer sloppy precision: single precision;
- outer GCR basis in the solve wrapper: 15;
- top-level spin blocking: zero for staggered chirality mapping; and
- initial guess: effectively unsupported in the MILC MG wrapper.

The interface flips the mass sign on entry to match the full-parity convention and flips
the solution sign on return. These are current compatibility workarounds, not user
tunables.

### `verify_results` is a correctness gate on the transfer, and it costs memory and time

MILC's `verify_results` sets QUDA's `run_verify`. `[source]` at QUDA `c1224c588`. When it is
true, `MG::verify` runs at every level except the coarsest, **after** that level's sub-hierarchy
exists — so the level-1 pass runs **last** in setup — and again on every full update. It checks
that restriction then prolongation reproduces the near-null vectors, that a random coarse vector
survives prolongation then restriction, that the native coarse operator matches the emulated
`P^dagger D P`, and that the even and odd halves of the preconditioned operator agree, and it
**aborts the run** on any deviation above a precision-dependent tolerance. It changes nothing
about the solve: it is a gate on the transfer and coarse operators, and a passing gate is what a
hierarchy built by the same code will pass again.

**What it costs.** `Nvec` fine temporaries at the sloppy precision and `Nvec` coarse temporaries,
allocated for the duration of the level's checks and returned to the pool as `Nvec` separate
blocks. At the level above the fine grid that is the same size as the level-1 near-null set
itself, and because that pass runs last in setup it can set the run's pre-solve peak while
leaving the pool full of near-null-sized blocks that a later larger request cannot use
([`../internals/device-memory-pool.md`](../internals/device-memory-pool.md)). The time is the
checks themselves, on every level, on every setup and full update. Neither appears in a
production run, which never allocates the temporaries.

**Actionable consequence.** Treat `verify_results true` as a debugging setting: turn it on for a
new hierarchy, a new build or a new placement, and **off** for any run whose device margin or
setup timing matters. Setup figures taken with it on are a different population from figures
taken with it off — the same warm-state discipline as a tunecache change — so hold it fixed
across any pair being compared. Pricing is in
[`staggered-memory.md`](staggered-memory.md).

### A misspelled solver name is not rejected when the file is read

`[source]` at QUDA `c1224c588`. The MILC-interface parser maps `setup_inv`, `coarse_solver` and
`smoother` names through one lookup (`milc_interface_internal.cpp:55-87`) whose final branch
returns `QUDA_INVALID_INVERTER` for any string it does not know, with no message
(`milc_interface_internal.hpp:273-294`). A misspelled name therefore leaves the parse silently;
what the setup then does with an invalid type is not established here. **Actionable
consequence:** check every solver name against the accepted list in that lookup before a run,
and confirm from QUDA's per-level solver report in the log that each level runs the solver
the file names.

### A CA coarse solver's `maxiter` and basis size jointly select its execution mode

`coarse_solver_maxiter` and `coarse_solver_ca_basis_size` are not independent knobs. For a coarse CA
solver, QUDA sets `fixed_iteration` when `param.sloppy_converge && n_krylov == param.maxiter &&
!param.compute_true_res`, where the local `n_krylov` comes from the solver parameter field
`Nkrylov`. The multigrid setup already forces `sloppy_converge` true and `compute_true_res` false
for **every** coarse solver (from merge `c1224c588` the test reads the solver's own copy of
`compute_true_res`, taken from the parameters when the solver is constructed, to the same effect),
so the condition reduces to **`Nkrylov == maxiter`** — and at level `l` the multigrid setup assigns
`Nkrylov` from the MILC key `coarse_solver_ca_basis_size` and `maxiter` from
`coarse_solver_maxiter`.

Under `fixed_iteration` the solver stops being a restarted convergent solver and becomes a
**fixed-degree polynomial preconditioner**: it computes no residual norm and applies no
stopping test. `b2` is forced to `1.0` and the stopping value to `0`, so the run prints

```text
iterated = 1.000000e+00 (requested = 0.000000e+00)
```

**That line is the mode's signature, and it is easily misread as a failed solve.** The mode
is also invisible in a parameter-file diff, because neither parameter looks unusual alone.

**A second, related trap in the MILC interface.** It clamps `ca_basis_size` to `maxiter`,
then selects a power basis at `<= 8` and a Chebyshev basis above it, with the Chebyshev
lower bound hard-coded to zero. A single parameter-file line therefore changes the basis
type, and a solver-name change alone can silently change it too. QUDA emits an
approximate-lambda-max line only on the Chebyshev branch, so the **absence** of that line
is how to confirm the power branch actually executed.

**The smoother has the same switch on a different key.** `[source]` at QUDA `c1224c588`: a
`ca-gcr` smoother gets a power basis only while both `nu_pre` and `nu_post` are at most `8`,
and a Chebyshev basis with its lower bound fixed at zero otherwise
(`milc_interface_internal.cpp:402-414`). Raising one level's `nu_pre` or `nu_post` past `8`
therefore changes the smoother's basis as well as its sweep count, which is not visible in a
parameter-file diff; attribute such a change to the pair.

**Actionable consequence.** When configuring or diagnosing a CA coarse solver, record
`Nkrylov` and `maxiter` together and state which mode they select. Do not judge a terminal
that misses its requested tolerance as unhealthy before checking the mode.

## Memory model

MG residency combines several classes of device allocation:

- precise, sloppy/refinement, and preconditioner fat/long gauge fields;
- fine-level full spinors and the outer GCR basis and matrix images;
- near-null vectors and transfer fields on each generated level;
- coarse link fields whose storage grows with coarse color squared and coarse volume;
- smoother and coarse-solver workspaces at every active level;
- residual, correction, restriction, and prolongation temporaries;
- optional coarsest-level eigenvectors and eigensolver search space;
- with `verify_results true`, `Nvec` fine temporaries at the sloppy precision plus `Nvec`
  coarse temporaries per verified level, held for the duration of that level's checks; and
- multi-source batches and communication/halo buffers.

Setup peak can exceed steady-state solve memory because null-vector generation,
orthogonalization, coarse construction, and optional eigensolver work coexist with the
partially built hierarchy. A model based only on fine-volume spinors or retained null
vectors will undercount that peak.

Memory depends on local geometry at every level, effective block sizes after QUDA's
validation/halving, `nvec`, coarse precision, compiled kernel shapes, GCR basis,
right-hand-side batch size, gauge representation, communication backend, and allocator
pool state. [`staggered-memory.md`](staggered-memory.md) separates source-exact object
sizes from the calibrated four-level Perlmutter A100 model, loudly warned two-/three-level
extrapolations, integrated geometry checks, and machine-scoped capacity advice.
The text gives only the operational caveat; detailed fit populations, errors, and
historical changes live in the companion calculator. Use the model only inside its
declared scope and measure setup and solve high-water on the target stack.

## Runtime confirmation and correctness

Confirm all of the following from output or returned state:

1. MILC reports `setting up the MG inverter` and `MG inverter setup complete` for a new
   hierarchy, or clearly reports reuse. The first line alone is printed on every fresh-link
   event; reuse follows it with `MG inverter already set up.  Skipping.`
2. QUDA reports the configured level count, effective transfer block sizes, near-null
   generation/load, coarse construction, and any coarsest eigensolve.
3. An invalidation reports `Performing a full MG solver update` or `Performing a thin MG
   solver update` as intended. Through MILC `6b9b8a06` the first solve after creation always
   reported one of them; from `db6adc7d` it reports neither, and MILC prints `fresh-link signal
   consumed by hierarchy creation; no first-solve MG update`. A `full` line where `THIN` was requested means the request never reached the
   interface, which is the set-type rule above, not a QUDA decision.
4. The outer path identifies GCR with an MG preconditioner, and MILC timing shows
   `fn_QUDA_MG` for single-source MG solves. Block MG solves print `fn_QUDA ... srcs = <n>`,
   one line per block, as block CG does; confirm those from the `mat_invert_block_mg:` lines
   and the absence of the CG/UML fallback warning.
5. The parameter file, build cache, local lattice, rank/GPU geometry, effective
   aggregation blocks, `nvec`, precisions, source count, batch size, and rebuild choice
   are recorded.
6. Returned true residuals and MILC convergence state satisfy the request, followed by
   an application-level residual or solution comparison.

The observed multi-source wrapper reports the last source's residual fields and QUDA's
block iteration convention. Diagnose per-source failures from QUDA summaries rather
than assuming the returned scalar describes every right-hand side.

<a id="batched-gcr"></a>
**A batched GCR iterates until its slowest right-hand side converges, at every level.** `[source]` at QUDA
`c1224c588`: `Solver::convergence` returns false while any right-hand side is above its
tolerance (`lib/solver.cpp:403-425`), GCR iterates on that test (`lib/inv_gcr_quda.cpp:307`), and its solution-update
and restart decisions read the first system only through `2e7dd818` (now `:348-351`). From merge `c1224c588`
(PR #1540) the convergence half
of that update test compares the whole residual vector with the whole target vector, and only the reliable-update
half, the `delta` ratio, still reads the first system. The coarse GCR solves inside a blocked outer solve are
batched the same way, so every right-hand side is solved to at least its `coarse_solver_tol` and all but the slowest
past it: a batched coarse call prints one iteration count for every `n = <j>`, with different reached residuals. A
blocked solve's preconditioner is therefore slightly stronger than the one-RHS one. `[observed]` once, on a four-level
hierarchy at width 6: each right-hand side's blocked outer residual matched its one-RHS trace for the first iterations
and then ran a near-constant factor below it, which removed a whole outer iteration only where the one-RHS solve
finished just above the tolerance. **Actionable consequence:** when comparing a blocked solve with one-RHS solves,
report the per-iteration ratio beside the per-solve one, and do not carry an outer-iteration saving to another
tolerance, source set or gauge configuration. The extra inner work is real and belongs in the blocked time.

The `CG` MG-rebuild label in MILC is a bypass: it executes the UML fallback, not this MG
path and not necessarily the high-level `CG` algorithm. Confirm that no fallback warning
was printed.

## Limitations and version sensitivity

The following are exact-current limitations or workarounds in the observed interface:

- fixed full-system outer GCR rather than a selectable Schur solve;
- fixed single outer sloppy precision;
- broken nonzero initial-guess handling;
- mass and returned-solution sign flips for MILC/QUDA convention compatibility;
- a static hierarchy that does not notice a changed parameter-file path;
- terminal cleanup that destroys but does not null the static MILC pointer; and
- true-residual/iteration return values that summarize the last member of a
  multi-source call.

Recheck the interface, transfer validation, compiled `nvec` lists, and update semantics
when upgrading QUDA or MILC. This source-backed overview deliberately does not publish a
universal hierarchy, setup amortization threshold, timing crossover, or fitted memory
constant.
