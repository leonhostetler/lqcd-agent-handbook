---
title: MILC ks_spectrum application guide
summary: Input-set structure, output boundaries, artifact validation, timing records, and benchmark checks for the MILC ks_spectrum family.
scope: [software:milc]
load_when: Compiling, preparing, tuning, benchmarking, or interpreting a ks_spectrum-family run.
evidence: source
sources:
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_spectrum/Make_template
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/setup.c#L78-L264
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/setup.c#L993-L1389
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_spectrum/control.c#L76-L1134
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/make_prop.c#L72-L375
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/spectrum_ks.c#L644-L1252
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/spectrum_ks.c#L1357-L1662
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/ks_multicg.c#L760-L820
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/mat_invert.c#L222-L529
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic/layout_hyper_prime.c#L278-L314
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic/io_helpers.c#L664-L705
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/ks_spectrum_includes.h#L33-L40
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/test/ks_spectrum_hisq.fpi.2.sample-in
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/test/ks_spectrum_hisq.fpi.2.sample-out
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/setup.c#L121-L126
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic/io_helpers.c#L843-L868
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_spectrum/control.c#L131-L134
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic/quark_source.c#L462-L472
  - operator's screened cold- and warm-tunecache spectroscopy runs on Horizon (MILC a5f8f9fa) and DeltaAI (MILC 6bd16fce), 2026-10
  - https://github.com/milc-qcd/milc_qcd/commit/45e0ec0e
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/ks_action_paths_hisq.c#L106-L114
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/imp_actions/hisq/hisq_u3_action.h
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/d_congrad5_fn_quda.c#L130-L134
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/ks_multicg_offset_quda.c#L207-L211
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/dslash_fn.c#L333-L337
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic_ks/eigen_stuff_QUDA.c#L405-L448
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1015-L1048
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/gauge_field_order.h#L1069-L1080
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/gauge_field_order.h#L1306-L1377
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/gauge_field_order.h#L1537-L1609
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/gauge_field.cpp#L926-L951
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/setup.c#L1062-L1074
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/ks_meson_mom.c#L290-L356
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/ks_baryon.c#L219-L245
  - operator's campaign records (the pre-2024 gauge-fixing comparison)
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/ks_spectrum/spectrum_ks.c#L1218-L1249
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/ks_spectrum/spectrum_ks.c#L1236-L1245
  - https://github.com/milc-qcd/milc_qcd/commit/08b263db
  - https://github.com/milc-qcd/milc_qcd/commit/6bd16fce292a3bda9d65b426b3d263ee184d3a9a
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/setup.c#L748-L826
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/control.c#L280-L385
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/lattice.h#L143-L148
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_spectrum/control.c#L280-L387
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_spectrum/lattice.h#L143-L148
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic_ks/eigen_stuff_QUDA.c#L112-L260
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic_ks/eigen_stuff_PRIMME.c#L125
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic_ks/eigen_stuff_ARPACK.c#L761
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/include/imp_ferm_links.h#L402-L408
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/d_congrad5_fn_quda.c#L136-L220
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/ks_meson_mom_quda.c#L337-L385
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic_ks/ks_meson_mom_quda.c#L337-L369
  - operator's DeltaAI build and A/B records for the PR #102 branch
  - operator's rank-count comparison (the baryon normalization)
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic_ks/ks_meson_mom_quda.c#L306-L371
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L2140-L2179
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/interface_quda.cpp#L6287-L6377
  - operator's screened GPU-contraction trial and timer accounting (Horizon, 2026-10-09)
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/ks_spectrum/spectrum_ks.c#L1283-L1331
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/d_congrad5_fn_quda.c#L104
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic_ks/d_congrad5_fn_quda.c#L199
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/reliable_updates.h#L205-L230
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/check_params.h#L457-L458
  - operator's Horizon production spectroscopy records: correlator staging on node-local storage, its correlator comparison, and two solver early exits (2026-10-13 to 2026-10-16)
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic/io_lat_utils.c#L780-L789
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/generic/io_scidac_types.c#L501-L511
observed: "2026-10-09"
observed_on:
  software:
    milc:
      commit: 75ae2b128ded1f128dc3d4ceb0c34b95216b70e6
      branch: develop
    quda:
      commit: 1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1
      branch: develop
---

# MILC `ks_spectrum` application guide

This guide covers the `ks_spectrum` application family, including the HISQ executable variant
used by the handbook's current MILC build profile. It describes application semantics, not a
particular physics workflow. Build capabilities remain canonical in `../build-profiles.yaml`,
and shared instrumentation policy lives in `../timing.md`.

## Portable build recipe

The application directory is `ks_spectrum`, and its upstream targets are defined in
`ks_spectrum/Make_template`. The named profile `ks-spectrum-hisq-quda` covers two targets, each
building the executable of the same name: `ks_spectrum_hisq`, and
`ks_spectrum_hisq_gb_baryon_blind_no_sink_links`, whose own `Make_template` rule adds the
GB-baryon, memory-map, blinding, no-sink-links and `EIGEN_QIO` defines and the GB-baryon
objects. Resolve the shared
invocation in `../build.md` with:

```text
MILC_APPLICATION_DIR=ks_spectrum
MILC_MAKE_TARGET=ks_spectrum_hisq
MILC_BUILT_EXECUTABLE=ks_spectrum_hisq
profile=ks-spectrum-hisq-quda
```

For the GB-baryon executable, set `MILC_MAKE_TARGET` and `MILC_BUILT_EXECUTABLE` to
`ks_spectrum_hisq_gb_baryon_blind_no_sink_links`. This guide's output, timer and artifact rules
were established on `ks_spectrum_hisq`; it does not describe that target's GB-baryon correlator
records or timers, so establish those from source and representative output before treating them
as comparable evidence.

Other upstream targets select Asqtad, naive, eigCG, equation-of-state, chemical-potential, U(1),
or other specialized baryon variants. Select such a target from the physics and observable
request, then require a named profile that supplies its exact options before treating the recipe
as portable. Do not infer those options from the HISQ/QUDA profile merely because the
application directory is shared.

## Input structure

The application reads one global preamble and then loops over input sets until input ends.

The preamble establishes prompt mode, lattice dimensions, random seed, job identifier, and any
compiled fixed node or I/O geometry. Each subsequent input set is ordered. At the observed
revision its major sections are:

1. starting and ending gauge-field handling, tadpole factor, gauge fixing, smearing controls,
   coordinate origin, and temporal boundary condition.
   The reload keyword in this section is a correctness choice, not a performance one: of the
   three binary reload keywords only `reload_serial` and `reload_parallel` detect a SciDAC/LIME
   gauge configuration, and `reload_mpiio` reads it as MILC binary while the log reports the
   format correctly identified. See
   [`../internals/gauge-read-dispatch.md`](../internals/gauge-read-dispatch.md);
2. optional eigenpair and chiral-condensate measurements;
3. base sources and modified sources;
4. propagator sets, each with a set type, inverter controls, source reference, and one or more
   propagator definitions. In a multigrid build, which set types take a `rebuild_type` line,
   and where, changed at merge `db6adc7d` (2026-10-06): from there a `single` set with the `MG`
   inverter reads one per propagator, as `multimass` sets always did, and an older input
   without it fails to parse. [`../internals/staggered-inverter-types.md`](../internals/staggered-inverter-types.md)
   owns the rule and the echo line that confirms the choice in effect;
5. derived quarks and sink operators; and
6. meson pairs, baryon triplets, and build-dependent extended baryon requests.

Fields such as `number_of_base_sources`, `number_of_modified_sources`, `number_of_sets`,
`number_of_propagators`, `number_of_quarks`, `number_of_mesons`, and `number_of_baryons` delimit
the records that follow them. Parse those counts and references rather than comments, blank
lines, or assumptions about one familiar input generator.

A propagator set is an execution unit, not necessarily one solve. `set_type`, source parity and
color structure, mass count, and backend dispatch can turn one set into single, multimass,
multi-source, or batched solve calls. Derive the expected runtime calls from both the input and
the emitted solver records.

**Solver-dispatch heads-up:** at the observed revision, `set_type multimass` enters
`mat_invert_multi`, but that routine performs separate single-mass inversions when the set has
at most two masses or the run has a nonzero eigenvector count. `set_type multicolorsource`
instead enters a block inversion over all source colors. Confirm the executed path from the
emitted solver records, including mass and right-hand-side cardinality; the requested set type
alone is not sufficient evidence. Through QUDA multigrid, a block whose width pads up to an
MMA instantiation can stall; see
[the padded-batch stall](../../quda/solvers/staggered-multigrid/diagnostics.md#padded-batch-stall).

### Fields that parse cleanly and then do something else

Each of these is accepted by the parser, so a proofread passes, and each either has no effect or
an effect the input does not suggest. All are source facts at the observed revision unless
labelled otherwise.

- **`iseed` is a signed 32-bit integer, with no range check.** `setup.c` reads it with `get_i`,
  which parses `%d` into an `int`, and stores the result in an unsigned 32-bit field. A larger
  value is accepted and silently truncated — observed on glibc as the low 32 bits — so the seed
  that runs is not the one written, and seeds that differ only above bit 31 collide. Keep seeds
  at or below 2147483647, which a generator that concatenates a prefix with a gauge
  configuration number easily exceeds, and check the `iseed` the output echoes.
- **`coulomb_gauge_fix` on an input set that starts with `continue` is a no-op.** `control.c`
  gauge-fixes only when the set's start flag is not `continue`, so the field keeps the fixing
  done by the set that reloaded it. That condition arrived in upstream `45e0ec0e` (2024-08-13).
  Before it, every such set ran gauge fixing again on the already fixed field, which typically
  stops after one more over-relaxation step and still moves the field slightly. Output from
  older code therefore matches current output for the first set and differs for wall and
  corner sources in later sets of the same input, by an amount that grows set by set — observed
  once against archived pre-2024 output. An input meant to run under both
  should say `no_gauge_fix` on its `continue` sets.
- **The tadpole factor `u0` does not reach a HISQ solve on the QUDA path, and `1.0` is the
  correct value there.** HISQ path coefficients are divided by `u0` only under
  `TADPOLE_IMPROVE` (`generic_ks/ks_action_paths_hisq.c`), which
  `generic_ks/imp_actions/hisq/hisq_u3_action.h`, the action header the `ks_spectrum_hisq`
  target builds with, does not define, so the long links MILC hands QUDA carry the Naik
  coefficient −(1+ε)/24 with no `u0`. The QUDA CG, multi-shift and Dslash calls pass
  `tadpole = 1.0` for HISQ and `u0` otherwise (`generic_ks/d_congrad5_fn_quda.c`,
  `ks_multicg_offset_quda.c`, `dslash_fn.c`). QUDA's MILC interface turns that value into the
  long-link scale −(1+ε)/(24·tadpole²), and QUDA's native compressed formats depend on it:
  reconstruct 13 and 9 rebuild the rows they drop using that scale, while the native
  reconstruct-18 format does not read it (`lib/milc_interface.cpp`,
  `include/gauge_field_order.h`). Passing `u0` for HISQ would therefore mis-scale the rebuilt
  rows of every long link whenever the long links are compressed; how that is selected is in
  [`milc-gauge-reconstruct.md`](../../quda/internals/milc-gauge-reconstruct.md). A wrong `u0`
  is inert for HISQ spectroscopy on this path. **One unguarded exception:**
  `ks_eigensolve_QUDA` (`generic_ks/eigen_stuff_QUDA.c`) sets the tadpole coefficient, and the
  long-link scale from it, to `u0` with no HISQ condition. A QUDA-deflation build has never
  called it from `ks_spectrum`: through `6b9b8a06` the call was compiled out for a build with
  `USE_CG_GPU` and `USE_EIG_GPU`, and from `d17e9559` that build loads the space through
  `load_evecs_quda`, which passes `1.0` for HISQ. The exception applies only to a fresh
  eigensolve in a build with `USE_EIG_GPU`
  and neither `USE_CG_GPU` nor `USE_CURRENT_GPU`. That function loads every link field with
  reconstruct 18, so read from source the mis-set scale reaches no solver arithmetic and the
  exception is latent: it would take effect if that load moved to a compressed reconstruct.
  The field still records `u0` as its tadpole, which QUDA compares only when checking one
  gauge field against another. It has not been run with `u0 ≠ 1`.
- **From `d17e9559` through `a5f8f9fa`, one gauge configuration per process when eigenvectors
  are QUDA-resident.** Each input set reloads or recomputes the deflation space through QUDA, and
  QUDA restores the space it already holds without checking that the links changed, so a later
  input set deflates with the earlier gauge configuration's eigenvectors. Measured at
  `a5f8f9fa`, the later set ran no eigensolve and half its deflated solves stalled far above
  tolerance while the run still reported `RUNNING COMPLETED` and exited 0, so its correlators
  were wrong. The host-eigenvector mode of a build without `USE_EIG_GPU` is exposed as well
  once it compiles, and there the later set's solves diverged. **From `ab5011f5` (PR #102)
  `load_evecs_quda` clears QUDA's preserved space at the start of every call**, so each input
  set computes or loads its own; measured, every later-set solve then converged and first-set
  correlators were unchanged. A `continue` input set that requests eigenpairs now pays a fresh
  eigensolve or load: the earlier reuse was accidental, and wrong whenever the set changed
  `time_bc` or `coordinate_origin`. Mechanism and measurements are in
  [`../../quda/internals/milc-deflation-space.md`](../../quda/internals/milc-deflation-space.md).
- **Through `a5f8f9fa` a single-precision build with host eigenvectors is type-mismatched.**
  From `d17e9559` `lattice.h` declares `eigVal` as `double *` and `eigVec` as double-precision
  vectors, while the eigensolver and residual-check routines take `Real *` and
  `su3_vector **`, which at `PRECISION=1` are single. GCC 14 and later reject the call; older
  compilers warn and then misread the eigenvalues. Compiled on DeltaAI with GCC 14.2 and no
  QUDA: 15 incompatible-pointer errors in `control.c` and 4 more in `generic_ks/mat_invert.c`,
  where the deflation projection reads `eigVec`; the same build at `PRECISION=2` compiles.
  **From `ab5011f5` the globals are declared at build precision again**, in `ks_measure` too.
  At `PRECISION=1` the CPU `ks_spectrum_hisq`, `ks_measure_hisq` and `ks_measure_current_hisq`
  then build, and so does `ks_spectrum_hisq` from the `ks-spectrum-hisq-quda` options with and
  without `WANT_EIG_GPU`; compiled, not run. No single-precision run with eigenpairs, and no
  single-precision QUDA deflation, has been run. The profiles here build `PRECISION=2`. Read
  from source and not compiled: the PRIMME and ARPACK eigensolvers define `double *eigVal`
  against the `Real *` prototype in `include/imp_ferm_links.h`, so a `PRECISION=1` build that
  selects either is still expected to fail.
- **Meson correlator normalization factors are echoed with `%g`.** The log shows six significant
  digits while the run uses the full value, so an input reconstructed from a log is not the
  input that ran. Take numeric values from the input file.
- **A meson pair and its reverse are not independent.** The first propagator of a pair becomes
  the antiquark (`generic_ks/ks_meson_mom.c`). For a local spin-taste sink, which multiplies by a
  real site sign, the site value is `su3_dot` of the signed first propagator with the second, so
  reversing the pair conjugates it site by site. At zero momentum the reversed correlator is
  therefore the complex conjugate; at nonzero momentum it is the conjugate at the opposite
  momentum (inferred from the Fourier phase). For these sinks, pairs with the first index at or
  below the second are complete. The point-split vector sinks apply operators to both
  propagators and are not covered.
- **A baryon triplet's order changes the value on each gauge configuration.** `ks_nucleon_nd`
  (`generic_ks/ks_baryon.c`) builds row r of the color matrix from quark r's propagator from
  source color r and sums its determinant over corner sites, so reordering a mixed-mass triplet
  changes which mass carries which source color. Each ordering is a separate estimator. That the
  orderings share an ensemble average, through a global color rotation of the source time
  slice, is an inference that has not been tested. One ordering per mass set gives one
  estimator and all orderings give more at contraction cost only; which is wanted is an analysis
  decision.

Input generators commonly rotate source times as `t0 = (k·n mod s) + j·s` over a gauge
configuration index `n`. That visits every offset only when `gcd(k, s) = 1`: with `k = 9` and
`s = 18`, only offsets 0 and 9 ever occur. Check the gcd, and make `n` an exact non-negative
integer for every gauge configuration run, since a negative `n` gives a negative remainder in C
and in shell arithmetic.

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
run both exit `0`. An error in the preamble (`prompt`, the dimensions, `iseed`, `job_id`)
instead calls `terminate(1)`: a `termination:` stamp and exit status 1. A clean proofread ends
with `ask_starting_lattice(0): EOF on input.`, which is the reader of the next set's first
directive reaching the end of the file; require that line positively rather than only checking
for errors. The same words under any other reader name, such as `get_i(0): EOF on input.`, mean
an input set was cut short, and that case prints no error line.

Errors are printed in several shapes and **inconsistent case** — a lowercase
`error in input:` from the application's own setup, an uppercase `ERROR IN INPUT:` and a
trailing `INPUT ERROR.` from the shared reader. Matching only one shape misses the others, and
many parser failures carry none of the three: `Format error reading value for`,
`Unrecognized ...`, `... must be <= ...`. Matching error strings is not exhaustive; the end
marker above is the test.

**What it covers:** the whole input grammar — keyword order, malformed or missing fields,
unknown keyword values, and every position where a comment is illegal. MILC strips `#`
comments in `get_next_tag`, and in `get_prompt` ahead of the `prompt` line; a keyword read by a
bare `scanf` does not tolerate a preceding comment line, and a comment placed above one is
consumed **as** that keyword's value. In `ks_spectrum`'s parameter reader the gauge-fixing
command is the one standalone keyword read that way, plus the starting-lattice filename. Nine
further bare `scanf` calls, seven without `GB_BARYON`, read the remaining fields of a line
already begun, so a `#` cannot appear inside a quark, `correlator` or momentum record.

**One layout rule is checked statically, because the parse returns before it.** Every
`node_geometry` extent must be divisible by the matching `ionode_geometry` extent;
otherwise MILC terminates every rank in layout initialisation with `ionode geometry ... is
incommensurate with node geometry ...` (`generic/layout_hyper_prime.c` `init_io_node`, the
same test in the other layouts) — after a proofread of the same input has passed. The
likely way to break it is a placement change: it forces `node_geometry` to be edited and
leaves an inherited `ionode_geometry` looking plausible. `tools/milc-proofread-input.sh`
compares the two lines before parsing, fails a non-dividing extent, and reports lines that
divide but differ. **Set `ionode_geometry` equal to `node_geometry`** unless a coarser I/O
partition is intended: equality is always legal, and a launcher guard on placement must
read both lines.

**What it does not cover:** semantics. A wrong tadpole factor, a wrong `node_geometry`, a
gauge file that does not exist, an unsubstituted template placeholder, a wrong mass — none
are caught. It complements a launcher's assertions; it does not replace them.

## Output and work-unit boundaries

One normally exiting process emits one `start: <date/time>` and `exit: <date/time>` pair
around the application run. Their difference is a whole-application wall-clock cross-check; it
is not scheduler allocation time and the `exit:` marker precedes final MPI finalization. See
`../timing.md` for its relationship to the application and component clocks.

One successful pass through `readin()` emits one `RUNNING COMPLETED` marker followed by a
top-level `Time = ... seconds` record and `total_iters`. A file may contain many such blocks.
One block is an **input set**, not automatically one gauge configuration: a workflow may split
different sources or source times for the same gauge configuration across several input sets.

At the observed revision, the first top-level interval begins before global `setup()`. Later
intervals begin at the preceding input set's reported end and can include cleanup performed after
that preceding `Time` record. The first and later `Time` records therefore do not have identical
setup or ownership scope. Treat scheduler elapsed time as the allocation-cost clock and record
how input sets compose the declared production work unit.

With `PRTIME`, application phases use `Aggregate time to ...` records. Common phases include
parameter and gauge-field input, gauge fixing, fermion links, eigenpairs, measurements, source
construction, propagators, sink operators, and correlator construction. Optional code paths add
or omit phases, so absence is not evidence of zero cost.

With the corresponding component instrumentation:

- `CONGRAD5` records identify the executed inverter family and report implementation-dependent
  time, iteration, mass, right-hand-side, precision, and throughput fields;
- backend convergence and true-residual records establish whether the requested numerical path
  completed. `tools/extract-milc-timings.py solves`, run through `tools/run-extract-milc-timings`,
  accounts for them per input set and parity: it
  judges each right-hand side by its true residual and by MILC's status line, reports any
  disagreement between the two, and excludes the zero-iteration dummy inversion of each
  deflation-space load. Where a heavy-quark residual was requested, it applies QUDA's own rule:
  both residuals met, or the heavy-quark residual alone once the L2 norm has stalled at its
  precision floor, which it counts separately;
- meson, baryon, smearing, link, and I/O timers provide child costs inside application phases;
  and
- backend tuning and memory records describe accelerator state, not `ks_spectrum` work units.

From `d17e9559` a QUDA-accelerated build also emits `srcs = <n>` on every `CONGRAD5` line from
the QUDA CG path, including single-source solves, because that entry now wraps the multi-source
one; one `Solving for <n> source(s) with|without deflation for parity <p>` line per QUDA CG
solve, whether or not eigenpairs are requested; and, when they are, `Loading deflation spaces
into QUDA` and `Time to load deflation space = ...` once per input set. Those are observed at
`a5f8f9fa`; the rest of this
paragraph is read from source: QIO debug-level output during the eigenvector load, which
the application switches on just before it and the next MILC SciDAC open resets; and,
through `a5f8f9fa`, in a `WANT_KS_CONT_GPU` build, several lines from every rank around each
contraction call, which `ab5011f5` removes. Saved eigenvector files from a build with
`USE_EIG_GPU` are written at `eigensolver_prec` (single unless it is 2), not at the build
precision.

Do not add `Aggregate time to compute propagators` to its constituent `CONGRAD5` times. Use the
parent for workflow accounting and the child records for solver attribution, then report any
compatible residual against the top-level or scheduler clock.

## Aligning application phases with a GPU profile

The phase structure above lives in **application output, not in the trace**. A profiler records
launches, transfers and durations; it does not record that a given interval was gauge fixing or
propagator construction. So a profiled `ks_spectrum` run carries its phase names in stdout and
its phase *costs* in the profile, and the two have to be joined before either is interpreted.

Joining them needs a shared time base, and whether one exists is a property of the capture
format rather than of this application — see
[`conventions/profile-capture.md`](../../../conventions/profile-capture.md), which is canonical
for it. Where the format records a wall-clock origin, place the `Aggregate time to ...` records
on the trace timeline directly. Where it does not, the anchor has to have been written by the
capture itself; failing that, align **structurally** — by the order of the phases listed above
and their relative durations — and say that the alignment is structural, because a structural
match to a repeating sequence is weaker evidence than a timestamp.

Two cautions specific to this application:

- **Inferred phases and application phases are different objects.** A profile-side segmentation
  derives boundaries from kernel activity; it will happily split one `Aggregate time to ...`
  interval across several segments, or merge two. Report them as two alignments, never as one
  phase list.
- **Check which level any annotation sits at before treating it as a phase boundary.** Marker
  ranges in a profiled run may come from the solver library rather than from the application,
  in which case they name internal operations and not physics stages. Annotation depth is a
  build-time property; establish it for the build in hand rather than assuming the ranges mark
  the stages named above.

## Artifact prediction and exact validation

Derive the expected artifacts from the final generated input submitted to `ks_spectrum`, not
only from the input generator or a previous run. Walk every input set using its count fields,
record every active output directive, and resolve relative destinations against the captured
application working directory. For the single-file correlator output described below, the
expected file set is the set of unique resolved destinations; the manifest must separately
retain every contribution expected within each destination.

For meson, baryon, and build-enabled extended-baryon correlators:

- `forget_corr` requests inline correlator records delimited by `STARTPROP` and `ENDPROP`; it does
  not declare an external correlator-file artifact;
- `save_corr_fnal <path>` declares an external FNAL-format correlator destination; and
- several pairs, triplets, input sets, or correlator requests may name the same destination, so
  neither the save-directive count nor `number_of_correlators` is the external file count.

Within a meson pair, repeated input lines with the same correlator-label/momentum-label pair are
combined into one reported correlator. Predict the persisted record multiset with that grouping
rule rather than treating every input line as a distinct record. Baryon and optional extended-
baryon sections have their own count fields and record identities; do not reuse the meson rule
without checking the enabled application path.

At the observed revision, external FNAL meson, baryon, and build-enabled extended-baryon writers
open their destinations in append mode. Each reported correlator contains delimited metadata, a
correlator identity, and `nt` indexed real/imaginary samples. Therefore:

1. create a new run-owned correlator root, or verify before launch that every planned target is
   absent;
2. compare the unique resolved target paths with the observed files in both directions;
3. parse every expected file and verify the frozen input `JobID`, lattice dimensions, expected
   correlator identities and multiplicities, complete time-index coverage, and finite numeric
   fields; and
4. reject stale appended records, missing records, and unexpected records even when the file
   count is correct.

Do not use nonzero values as a structural criterion: symmetry channels or individual components
may legitimately vanish. Structural validation establishes that the requested records were
written; numerical comparison and scientific approval remain separate checks.

If an external FNAL file cannot be opened, the observed implementation prints an error, switches
that correlator path to the inline `forget_corr` behavior, and can continue. A normal `exit:`, a
`RUNNING COMPLETED` marker, or the presence of inline correlators therefore does not prove that a
requested external artifact was created. Require the requested output route, absence of writer
errors, and the exact manifest checks above.

**Rank 0 reopens a destination for every pair.** At the observed revision each meson pair,
baryon triplet and extended-baryon triplet opens its `save_corr_fnal` destination on rank 0 in
append mode, writes all of its reported correlators, and closes it again
(`open_fnal_meson_file`, `close_fnal_meson_file` and their baryon counterparts in
`spectrum_ks.c`). An input with thousands of pairs therefore opens and closes its few
destinations thousands of times per gauge configuration, serially on one rank; the other ranks wait
for it at their next collective `[inferred]`. The cost lands in `Time for printing
correlator` (`Time for printing gb correlator` on the `GB_BARYON` path), both `PRTIME`
records, so when a shared filesystem's per-open latency rises that phase grows while the
solves and contractions stay normal. In one campaign it went from seconds to most of a
gauge configuration's walltime during a filesystem slow period `[observed]`. Where that exposure
matters, point the destinations at node-local storage in the submitted input and copy the
finished files to shared storage after the run. Only the paths change: the staged run's
correlators were byte-identical to an unstaged run's apart from their `date:` lines
`[observed]`. The expected-artifact set is then the copied files at the canonical input's
paths, and the checks above apply to the copies.

`tools/milc-compare-fnal-correlators.py` executes the file checks of step 3 and the duplicate
check of step 4 for FNAL correlator files, and compares several files record by record against
the first, relative to each correlator's own scale. Use it rather than reading the files by eye:
a stale appended record or a short time range looks complete. It does not know the expected
correlator identities, so compare its reported key set with the input's requests, and it
reports numerical differences without judging them unless given `--max-relative-difference`.
Files from different runs carry different `JobID`s — a tested run against its reference
always does — so give `--job-id` one value per file, in file order, rather than editing the
files to agree.

**Baryon amplitudes scale with the rank count before `6bd16fc`.** Up to that commit,
`spectrum_ks_print_baryon` sums each `NUCLEON` and `DELTA` correlator over ranks twice — once
as a vector, then again per time slice — so the printed and FNAL-written values are the MPI rank
count times the true sum. The factor is exact, so effective masses are unaffected, but
amplitudes from runs with different rank counts disagree. Mesons and the `GB_BARYON` path reduce
once and are unaffected. The second sum arrived with merge `08b263db` (2023-08-23); it is present
at `6b9b8a0`, the tested commit of the validated `ks_spectrum`
stacks, and absent at the observed revision: `6bd16fc` removes it, and that commit reached `develop` as PR #101 (merge `bcab3de7`,
2026-10-06), so every `develop` checkout from there on is free of it. For a build without that
commit, divide the
baryon correlators by the run's rank count, or confirm with a one-rank and a two-rank run of the
same input: the baryon ratio is exactly 2 and the mesons agree. Reproduced at one, two and four
ranks on one input.

Apply the same manifest discipline to any other active `ks_spectrum` save directives, including
saved gauge fields, eigenvectors, sources, propagators, or derived quarks. Their format-specific
structure is outside this correlator section and must be validated with the corresponding MILC
I/O semantics rather than inferred from the FNAL correlator format.

## Tuning and benchmarking interpretation

For a solver or component comparison, classify occurrences by the executed backend and solver,
precision, set type, masses, right-hand-side shape, source parity/color structure, tolerance,
and decomposition. A later occurrence can be the first use of a new kernel family even when it
is not literally the first solve in the file. Exclude or include first-use cost according to the
declared warm-state contract in benchmarking mode.

**First-use autotuning lands mostly outside the solves.** With a QUDA build starting from an
empty tunecache, a cold run's extra time sat mainly in `Aggregate time to create fermion links`
and `Aggregate time to gauge fix`, with a smaller share in `compute propagators`. A warm run of
the same workflow carried almost none of it `[reproduced ×6]`: cold and warm runs of three
spectroscopy workflows on each of two machines. QUDA tuning its link-fattening and
gauge-fixing kernels on their first calls would explain this `[inferred]`. So a cold-versus-warm
comparison, or a warm-state accounting, examines those phases rather than assuming the cost
lands on the first solve. The `CONGRAD5` records alone understate it.

**Solver-work heads-up:** treat single-right-hand-side and block or multi-right-hand-side paths
as different warm-state classes unless runtime and tunecache evidence establishes otherwise. At
the observed revision, CGZ solves the even and odd parity systems independently from zero initial
guesses, while UML solves the even system, reconstructs the odd solution, and then polishes it.
Solver-call count is therefore not a comparable work metric by itself; compare elapsed time,
total iterations, convergence, and correctness evidence.

For workflow-cost estimation:

- define how many input sets constitute one gauge-configuration workload;
- freeze and verify the exact expected source, propagator, quark, correlator-record, and output-
  file sets from the final generated input;
- separate gauge-field I/O, setup, solves, sink operations, contractions, and output;
- normalize elapsed time and resource cost by the declared production unit rather than by the
  number of `RUNNING COMPLETED` markers; and
- retain scheduler elapsed time, because application timers need not cover process launch,
  backend initialization/finalization, monitoring, or all output activity.

If gauge-field loading is a non-negligible fraction of the production-shaped workflow, treat the
gauge reload method, file format, and storage path as candidate tuning dimensions and measure the
gauge-load phase separately.

### Host memory is held per input set, and a separable set can be split

At the observed revision, in a build without the compile-time `KS_LEAN` path, an input set's
propagator and quark fields are host-resident together, and they are the part of host memory a
workflow can restructure. `control.c` allocates and solves every propagator of every set before
any sink operator runs. Each quark is a new field, and a propagator is freed only once no later
quark derives from it. Every quark then stays resident through the meson and baryon phases and is
freed only after `RUNNING COMPLETED`. Between input sets only the lattice and gauge field
survive on the host; the fermion links and APE links are destroyed and rebuilt in every input
set, a `continue` set included. A propagator or quark with `nc` colours holds `nc` colour vectors per site: 144
bytes per site for three colours in a double-precision build.

**A host-memory limit that forces extra nodes can sometimes be met by splitting an input set
instead.** An input set can be divided into several for the same gauge configuration, with no
solve repeated, exactly when its meson pairs and baryon triplets partition into groups whose
quarks derive from disjoint propagators. Each group becomes its own input set starting from
`continue`. A request that combines quarks from two groups forces both groups' propagators into
one set; splitting it anyway means re-solving, or saving and rereading propagators. Before
adopting a split:

- **Keep random sources identical.** A random source such as `random_color_wall` draws from the
  per-site generator when it is created, and deterministic walls draw nothing. So the split must
  create the generator-consuming sources in their original order. Otherwise every random source,
  and every correlator built on one, changes.
- **Expect less than the field ratio.** Gauge and link fields and an accelerated backend's
  page-locked host buffers are held per rank and do not shrink with the split `[inferred]`.
  Measure the per-set peak on the target rather than scaling the old one.
- **Expect the same work, not less.** Solves and contractions are unchanged, so a split mainly
  buys a smaller node count. Whether that saves node-hours depends on how the solve and host
  phases scale on fewer ranks `[inferred]`.
- **Check what consumes the output.** Records that shared a correlator file arrive in a different
  order.

The `KS_LEAN` path, which the Makefile build does not define, takes the other route. It frees a
propagator or quark whose save flag is not `forget` and rereads it from file when needed, trading
host memory for file I/O. Multi-rank single-file writes on NFS-mounted filesystems are unsafe; see
[`../../qio/parallel-singlefile-writes.md`](../../qio/parallel-singlefile-writes.md).

### The QUDA meson-contraction path pays per call, not per byte

A `WANT_KS_CONT_GPU` build replaces the CPU contraction with `ks_meson_mom_quda.c`. Its cost
structure differs from what moving a contraction to the GPU suggests. At the observed revisions,
for every sink spin-taste group of every source colour of every meson pair, it:

- allocates a fresh host colour-vector field;
- applies the sink operator to it on the host, as the CPU path also does;
- calls QUDA's `qudaContractFT` once per field combination. Each call uploads **both** quark
  fields again, even one unchanged since the previous group, and ends in a blocking global sum.
- through `a5f8f9fa`, prints and flushes several lines from every rank around every call;
  `ab5011f5` removes them.

The kernel and the uploads are the small part. In one Horizon spectroscopy run at `a5f8f9fa`
they were a small fraction of the phase; the rest was host-side work and waiting at the
per-call sum `[observed]`. So the path can be slower than the CPU contraction it replaces. It
was, for a workload dominated by vector-current (`rho`) sink operators, and modestly faster for
one with only `pion5` sinks `[observed, one run each]`. Measure the contraction phase against
the CPU build on the same gauge configuration before adopting it.
[`../../quda/profiling.md`](../../quda/profiling.md) explains how to read QUDA's own timer for
these calls.

Requested input labels are not runtime evidence. Confirm the emitted solver/backend token,
batch or mass cardinality, precision, iterations, convergence, and residuals. At the observed
MILC revision, `total_iters` is not an acceptance signal for the current `ks_spectrum_hisq` QUDA
path: `solve_ksprop` initializes that local counter to zero and returns it without incrementing
it, while QUDA reports the actual iterations for each solve. Judge that path by its QUDA
convergence and true-residual records, and record wrapper and payload exit states separately.

## Completion checks

Accept an output block for performance analysis only when:

- its input was parsed without error and the intended gauge field was loaded;
- the expected `RUNNING COMPLETED` count is present;
- all required solves report convergence under the frozen correctness contract;
- executed solver, batching, precision, and backend records match the intended candidate;
- the requested output route was used, no artifact-writer error occurred, and the exact expected
  artifact paths and internal records pass structural validation with no unresolved missing or
  unexpected entries; and
- a normal `exit:` marker is present and the application and scheduler exit states are
  successful.

**What "the intended gauge field was loaded" looks like depends on the reader.** `[source]` at
`a5f8f9fa`. The MILC-format reader (`reload_serial`, `reload_parallel` and `reload_mpiio` of a
MILC v5 file) compares the file's `sum29 sum31` and prints `Checksums <a> <b> OK`, or
`Checksum violation` with the computed and read pairs — and then **continues**. The SciDAC
reader (QIO) prints `Checksums <a> <b>` with no verdict word, and prints it only after
`QIO_read` has returned success; a QIO checksum mismatch stops the read first. So a check written as
"the checksum line ends in `OK`" rejects every good SciDAC read, and one written as "a `Checksums`
line exists" accepts a damaged MILC-format read. Name the reader format the check expects, require
`OK` for a MILC-format file, and for a SciDAC file require the line and compare its pair with the
file's own `scidac-checksum` record.

**`CHECK PLAQ` is not bit-reproducible between invocations.** On one stack (MILC `a5f8f9fa`, QUDA
`ba501e4f`, GB200) the same input on the same rank count printed values about one ulp apart, and
different rank counts or different inputs on the same gauge configuration differed by one or two ulp
`[reproduced ×2]` (two campaigns, several gauge configurations). The mechanism is not established; a
reduction whose order varies between runs would produce it. Compare plaquettes to a relative
tolerance — 1e-14 has held — never by string equality.

**A normal exit does not mean every solve converged.** QUDA's CG stops a solve that has no
heavy-quark target once its reliable-update residual has risen more than `max_res_increase`
times in a row or `max_res_increase_total` times in all, logging `solver exiting due to too many
true residual norm increases` (`reliable_break` in `include/reliable_updates.h`). The defaults
are 1 and 10 (`lib/check_params.h`), and the MILC interface does not set either. MILC then
flags the solve as not converged and does not restart it, since QUDA owns the restart budget
(`d_congrad5_fn_quda.c`), and the run continues to a normal `exit:`. In production this left
one solve of a gauge configuration slightly above its L2 target, rarely but more than once
`[reproduced ×2]`. So check convergence per solve, as `tools/extract-milc-timings.py solves`
does, and decide each such gauge configuration explicitly. Do not expect an unchanged rerun to
differ: with the same input and warm tunecache, a comparison run repeated iteration counts
exactly `[inferred]`.

A truncated output, missing artifact, nonconverged solve, or automatically substituted runtime
path remains useful debugging or tuning evidence, but it is not a valid confirmatory benchmark.

## Coverage

The detailed operational interpretation is strongest for timing-enabled HISQ spectroscopy with
QUDA-accelerated staggered solves and source/propagator/correlator workflows. It does not imply
the same input grammar, timing boundaries, or production work unit for `ks_measure`,
`ks_imp_rhmc`, every compile-time `ks_spectrum` feature, or a different MILC revision. Reconcile
the guide with the current source and build profile before constructing an automated parser.
