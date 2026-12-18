---
title: MILC ks_measure application guide
summary: Source-backed input, observable, completion, and timing structure for the MILC ks_measure family.
scope: [software:milc]
load_when: Compiling, preparing, tuning, benchmarking, or interpreting a ks_measure-family run.
evidence: source
sources:
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_measure/Make_template
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_measure/setup.c#L59-L628
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_measure/control.c#L39-L320
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_measure/ks_measure_includes.h#L25-L31
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_measure/test/ks_measure_hisq.2.sample-in
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_measure/test/ks_measure_hisq.2.sample-out
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_measure/setup.c#L184-L200
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_measure/setup.c#L205-L262
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_measure/setup.c#L375-L460
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_measure/control.c#L82-L170
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic_ks/eigen_stuff_QUDA.c#L131-L134
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic/io_helpers.c#L565-L665
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/generic_ks/f_meas_current.c#L1577-L1905
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/generic_ks/f_meas_current.c#L2035-L2065
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/generic_ks/f_meas_current.c#L2199-L2209
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/ks_measure/setup.c#L12-L17
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/include/io_scidac.h#L1-L5
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/generic_ks/f_meas_current.c#L304-L364
observed: "2026-10-09"
observed_on:
  software:
    milc:
      commit: 75ae2b128ded1f128dc3d4ceb0c34b95216b70e6
      branch: develop
---

# MILC `ks_measure` application guide

`ks_measure` measures staggered-fermion observables on a gauge field. Its input and output are
not reduced forms of `ks_spectrum`; use this guide and `../timing.md` rather than applying a
spectroscopy parser.

## Portable build recipe

The application directory is `ks_measure`, and its upstream targets are defined in
`ks_measure/Make_template`. Basic action targets are `ks_measure_hisq` and
`ks_measure_asqtad`; distinct targets add eigCG, equation-of-state, susceptibility,
chemical-potential, disconnected-current, or U(1) paths. Resolve the shared invocation in
`../build.md` only after selecting the variant required by the input and observables.

The handbook does not yet contain a named `ks_measure` build profile. The source-backed target
map is therefore routing knowledge, not a claim that another application's option set is valid.
A reusable build must first resolve or propose a named profile for the requested target and
backend; do not borrow `ks-spectrum-hisq-quda` merely because both applications use HISQ.

## Input structure

The application reads a global preamble containing prompt mode, lattice dimensions, random seed,
job identifier, and any compiled geometry. It then loops over ordered input sets.

At the observed revision, an input set describes:

1. starting and ending gauge-field handling, the tadpole factor `u0`, smearing, coordinate
   origin, and temporal boundary condition. From `d17e9559` (PR #99, 2026-10-06) a QIO build reads two more directives after
   the APE smearing parameters: a fat-link file command (`fresh_fat`, `continue_fat`,
   `reload_serial_fat`, or `reload_parallel_fat`, the reload forms followed by a file name) and
   the `_long` equivalents; the reload forms overwrite the links just built from the gauge field;
2. optional eigenpair input, calculation, and output. A build with the accelerated eigensolver
   and the accelerated CG also reads `tol_restart`, and on reload `file_number_of_eigenpairs`.
   From `d17e9559` a build with the accelerated eigensolver and the current path reads them
   too, and every such build reads a new `eigensolver_prec` after `file_number_of_eigenpairs`;
3. `number_of_sets` observable sets; and
4. for each observable set, repetition count, solver limits, precision, mass count, and the mass,
   Naik correction, absolute residual, and relative residual for every member. From `d17e9559`,
   when eigenpairs are requested, every mass member also reads `deflate` between its Naik
   correction and its residuals. Only the value `yes` enables deflation; any other word is
   taken as no, with no error. Before that merge every solve deflated whenever eigenvectors
   existed.

Compile-time features can add current, susceptibility, chemical-potential, eigenvector, U(1), or
other controls. Use the current `setup.c` and executable's printed options to establish the
actual grammar. Count fields delimit repeated records; comments and sample-file layout do not.

When `WANT_SHIFT_GPU` or `WANT_SPIN_TASTE_GPU` is enabled, load
`../../quda/internals/milc-shift-interface.md` before treating current or spin-taste observables
as validated. These switches select separate interface paths with selector and resident-gauge
contracts beyond ordinary solver validation.

From `d17e9559`, a build with `WANT_CURRENT_GPU` computes the exact low-mode current through
`qudaExactCurrent` and projects the low modes out of stochastic sources through `qudaProject`,
both from a deflation space of both parities that the application loads at mass zero in every
input set that requests eigenpairs; with the accelerated eigensolver as well, the host
eigenvector arrays stay empty.
The same merge makes the five-mass current writers emit a separate strange-mass record in both
the low-mode and the high-mode output, so the expected record count changes across it. The
`jdotA` writers of the `_u1_loop` target did not change and still write three records. Each
input set reloads the space through QUDA, and through `a5f8f9fa` QUDA restores a space it
already holds without checking that the links changed, so at those revisions hold one gauge
configuration per process. Measured at `a5f8f9fa`: on the second gauge configuration of a
process the exact current came out wrong by orders of magnitude and a block of deflated
stochastic solves diverged, while the run reported `RUNNING COMPLETED` and exited 0. From
`ab5011f5` (PR #102) `load_evecs_quda` clears the preserved space at the start of every call,
and the same two-set run then converged every solve. Mechanism and measurements are in
[`../../quda/internals/milc-deflation-space.md`](../../quda/internals/milc-deflation-space.md).

**From `57a1782c` (2026-10-10) through `75ae2b12`, the current targets compile only with
`WANTQUDA` and `WANT_CURRENT_GPU`, and only under GNU Make.** The CMake build defines
`USE_CURRENT_GPU` nowhere, so there these targets cannot compile at all `[source]`. That commit
added a guard to the host `project_out` in `generic_ks/f_meas_current.c`. It was meant to
terminate at run time when that routine is reached in a build with `WANT_EIG_GPU` and without
`WANT_CURRENT_GPU`; with `WANT_FN_CG_GPU` as well, the host eigenvector arrays it projects with
are never allocated. The
guard's `#if` line has an unbalanced parenthesis, and its `terminate(1)` has no semicolon. The
host `project_out` is compiled whenever `HAVE_QUDA` and `USE_CURRENT_GPU` are not both defined, so
every such build of a target that compiles this file stops in the preprocessor with
`missing '(' in expression`, CPU builds included. The targets are `ks_measure_current_hisq`,
`ks_measure_current_eigcg_hisq`, `ks_measure_current_hisq_u1` and
`ks_measure_current_hisq_u1_loop`. `[observed]` by preprocessing the file with the flags of a
default CPU `ks_measure_current_hisq` build at `75ae2b12`; a full build was not completed.
`ab5011f5` does not contain the guard. With both switches set, the QUDA `project_out` is compiled
in its place and the guard is never read.
The exact current also needs a QUDA built with `QUDA_DIRAC_COVDEV`, which the QUDA `milc-cg`
profile leaves off; against such a build it stops at run time, not at link time.

**No `ks_measure` target compiles without QIO at `75ae2b12`.** `ks_measure/setup.c` includes
`include/io_scidac.h` outside its `HAVE_QIO` guard, and that header includes `qio.h`
unconditionally; the include dates from `e7b4231e` (2025-05-08). A default CPU
`ks_measure_current_hisq` build with `WANTQIO` unset stopped there with
`qio.h: No such file or directory` `[observed]`, one build. `setup.o` is in every target's
object list, so the others are expected to stop the same way `[inferred]`. Build `ks_measure`
with `WANTQIO=true`.

### Proofread the input before submitting, not at run time

This application acts on `prompt 2`, which MILC's own source calls **proofreading**: it
parses the complete input set and performs no physics. `setup()` returns before
`setup_layout()`, so no lattice is allocated, no gauge file is opened — the starting-lattice
reader takes the filename as a string and never touches it — and no accelerator is
initialised. One rank is enough; the input's `node_geometry` is read but never acted on.

Run it with `tools/milc-proofread-input.sh`, **when the input and batch script are written**.
Running it inside the job saves nothing: this application already parses its whole input
before computing, so a bad input fails the run seconds in, after the queue wait and the
submission have been spent.

**Judge by the log, never by the exit code.** On an input error MILC sets a stop flag, the
work loop is never entered, and it reaches `normal_exit(0)` — a rejected input and a clean
run both exit `0`. An error in the preamble instead calls `terminate(1)`. A clean proofread
ends with `ask_starting_lattice(0): EOF on input.`, which is the reader of the next set's first
directive reaching the end of the file; require that line positively rather than only checking
for errors. The same words under any other reader name, such as `get_i(0): EOF on input.`, mean
an input set was cut short.

Errors are printed in several shapes: an uppercase `ERROR IN INPUT:` and a trailing
`INPUT ERROR.` from the shared reader, and free-form lines from this application's own setup
that carry no common marker, such as `Expecting 'periodic' or 'antiperiodic'`,
`num_set = ... must be <= ...`, `Unrecognized response` and `Source spacing must be at least 2`.
Matching error strings is therefore not exhaustive; the end marker above is the test.

**What it covers:** the whole input grammar — keyword order, malformed or missing fields,
unknown keyword values, and every position where a comment is illegal. MILC strips `#`
comments in `get_next_tag`, and in `get_prompt` ahead of the `prompt` line; keywords read by a bare `scanf` do not
tolerate a preceding comment line, and a comment placed above one is consumed **as** that
keyword's value. Count those positions in this application's own parameter
reader before assuming a comment is safe anywhere; the starting-lattice filename is one of
them in every application.

The tool also checks, before parsing, that every `node_geometry` extent is divisible by the
matching `ionode_geometry` extent — a layout rule the parse returns before reaching; see
the proofread section of [`ks-spectrum.md`](ks-spectrum.md).

**What it does not cover:** semantics. A wrong tadpole factor, a wrong `node_geometry`, a
gauge file that does not exist, an unsubstituted template placeholder, a wrong mass — none
are caught. It complements a launcher's assertions; it does not replace them.

## Output and work-unit boundaries

Each successful input set emits observable records such as `PBP` and `FACTION`, followed by
`RUNNING COMPLETED`, a top-level `Time = ... seconds`, and `total_iters`. Enabled features can
emit additional observable and eigenpair sections.

At the observed revision, the top-level interval starts immediately before `readin()` for each
input set. It excludes global setup but includes parameter input, the requested calculations,
and an ending-lattice save performed by the application before the completion marker. This
boundary differs from both `ks_spectrum` and `ks_imp_rhmc`; cleanup after the completion record
is outside this application interval.

With `PRTIME`, this application uses `Time to ...` rather than `Aggregate time to ...` for its
phase records. Source-backed phases include setup, input, eigenpairs, the combined observable
calculation, lattice output, and optional eigenvector work. `CGTIME` and backend records are
needed when solve-level attribution is required; the combined observable phase alone does not
separate masses or repetitions. From `d17e9559` the current paths add unconditional
`Time to ...` lines of their own: deflation-space loading, other-parity reconstruction, source
collection, the one-link dslash, and one measurement step per block of random sources. The two
deflation-space lines come from `load_evecs_quda` and so appear in any QUDA build with
`WANT_FN_CG_GPU` or `WANT_CURRENT_GPU` when eigenpairs are requested. The one-link line appears
only in the u/d and l/s difference path. `Time to project out low modes` needs `CGTIME`.

## Tuning and benchmarking interpretation

Define the production unit from the input contract: commonly one observable workload on one
gauge configuration, but possibly multiple input sets, charges, mass sets, repetitions, or
enabled observable families. Record all of those dimensions before comparing runs.

For component measurements, group solve records by executed backend, precision, mass set,
residual contract, repetition, source/noise construction, and any enabled low-mode or current
path. For workflow costing, retain gauge-field I/O, eigenpair work, observable calculation,
ending-lattice output, application total, and scheduler total as distinct layers.

Do not infer output completeness from `RUNNING COMPLETED` alone. Check that each declared
observable set produced the expected records for every mass and repetition, that numerical
checks passed, and that any required files were written.

## Completion checks

A measurement block is acceptable benchmark evidence only when:

- the intended gauge field and all declared measurement sets were read;
- the expected observable cardinality is present;
- required solves converged under the frozen residual contract;
- optional eigenpair/current/chemical-potential paths requested by the input are present;
- required ending-lattice or observable files exist; and
- both application and scheduler exit states are successful.

## Coverage

This is a source- and upstream-sample-backed structural guide. It has not yet been confirmed
against a representative production-shaped `ks_measure` tuning or benchmark corpus. Before
publishing a production cost model, inspect a complete timing-enabled run, its scheduler output,
and a failed or truncated case; then confirm the recurrence and aggregation semantics of every
timer used.
