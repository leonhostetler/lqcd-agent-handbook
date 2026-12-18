---
title: QUDA's layers, and where a MILC-facing change belongs
summary: QUDA core, the public C API, and the MILC adapter each own different things; anything that reads, writes, or accumulates data in QUDA's own field storage belongs in the core behind a public entry point, and the adapter only translates MILC's host conventions.
scope: [software:quda, software:milc]
load_when: Adding or changing a MILC-to-QUDA call, a QUDA MILC-interface entry point, or a public QUDA API function, or reviewing code in lib/milc_interface.cpp.
evidence: source
sources:
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda.h#L1-L33
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/check_params.h#L51-L52
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/interface_quda.cpp#L6287-L6348
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda_milc_interface.h#L40-L97
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1-L80
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1200
  - https://github.com/lattice/quda/blob/00c7ef33dacadfb94860e3ca1cc06862926182dc/lib/milc_interface.cpp#L1558-L1762
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1602-L1675
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/exact_current.cpp#L14-L116
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/interface_quda.cpp#L6424-L6486
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/interface_quda.cpp#L1640-L1656
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda.h#L1866-L1870
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1677
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L1891-L1892
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/CMakeLists.txt#L96
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/CMakeLists.txt#L968-L970
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/instantiate.h#L52-L58
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/include/generic_quda.h#L7-L12
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/generic/milc_to_quda_utilities.c#L13-L48
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/generic_ks/d_congrad5_fn_quda.c#L115-L150
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/Makefile#L591-L629
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/generic_ks/f_meas_current.c#L1577-L1635
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/ks_imp_rhmc/update_fg.c#L66-L89
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/Makefile#L604-L619
  - upstream QUDA maintainer guidance on the interface boundary, relayed by the operator
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda_milc_interface.h#L1128-L1164
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/include/quda.h#L1424-L1454
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/interface_quda.cpp#L4280-L4322
  - https://github.com/lattice/quda/blob/1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1/lib/milc_interface.cpp#L535-L577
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

# QUDA's layers, and where a MILC-facing change belongs

A MILC call into QUDA crosses three layers, and each owns something different. A change put in
the wrong layer can compile, pass a typical-value test, and still be wrong, because the layer it
landed in makes assumptions only another layer is entitled to make.

## The three layers

| Layer | Files | Owns |
|---|---|---|
| **Core** (QUDA proper) | `lib/*.cu`, `lib/*.cpp` other than the adapters; internal headers such as `color_spinor_field.h`, `gauge_field.h`, `blas_quda.h`, `dirac_quda.h`, `contract_quda.h` | field storage: precision, field order, fixed-point norms, ghost zones, and the conversion between QUDA storage and every host order it accepts |
| **Public API** | `include/quda.h`, implemented in `lib/interface_quda.cpp`; defaults and checks in `lib/check_params.h`; Fortran mirrors | an `extern "C"` surface of `*Quda` functions and parameter structs. It takes host pointers plus a struct that describes their layout and precision |
| **Application adapters** | MILC: `include/quda_milc_interface.h`, `lib/milc_interface.cpp`, and `milc_interface_internal.{hpp,cpp}` for the multigrid input struct. Also openQCD's adapter and `lib/interface/` | translating one application's conventions into public-API calls, and the application-level state kept between calls |

The public API is where host formats meet QUDA storage. A typical entry point wraps each host
pointer as a CPU-location *reference* field, assigns it to a device field, computes on the
device, and assigns back. The assignment between host and device fields is what converts order
and precision, so the caller only ever deals in host types. `contractFTQuda` is a short
example.

## The rule: anything that touches QUDA's own storage belongs in the core

The adapter speaks the application's host formats: IEEE `float` or `double` at the precision the
application was built with, in the application's site order. Code that must read, write,
accumulate, or reduce data **in QUDA's storage** belongs in the core, behind a public entry
point that accepts and returns host types. The adapter then only wraps that entry point.

This is upstream maintainer guidance, relayed by the operator. The mechanism behind it can be
read from source. How a device field stores its data depends on its precision and field order.
For half and quarter precision it also depends on a separate norm array. All of this is QUDA's
to change. Adapter code that copies a device buffer to the host and reinterprets it, choosing
`std::complex<float>` or `std::complex<double>` from `Precision()`, hard-codes an assumption
QUDA never promised. It stays correct only until the storage behind a given precision changes,
and then it misreads data with no error.

**At the observed revision the MILC adapter does not follow this rule throughout.** The
qualifier "at the observed revision" governs everything in this section:

- Most `qudaXxx` adapter functions are thin. They fill parameter structs and call one public
  entry point.
- `qudaProject`, `qudaGetDeflationSpace` and `qudaLoadDeflationSpace` instead construct QUDA
  fields, and in some cases operators and BLAS calls, inside the adapter.
- Through `35a8be707`, `qudaExactCurrent` was a fourth: it accumulated on the device, copied each
  accumulator into a host staging buffer and reinterpreted it by precision. Merge `016b02c97`
  (PR #1654) moved the computation into the core (`lib/exact_current.cpp`) behind the public
  `exactCurrentQuda`, and the copy-out into a core helper that knows the storage. The adapter
  now converts MILC's arguments and calls that entry point. That move is the rule applied, and
  the cause was the case the rule predicts: float-float storage made the by-precision
  reinterpretation read the wrong bytes.

**Treat these as existing debt, not as templates.** When QUDA's conversion lacks the shape or
order a feature needs, extend the conversion in the core. Do not decode the buffer in the
adapter.

## Where a new MILC-facing capability goes

1. **A public entry point already does it.** Add or extend an adapter function that fills the
   parameter structs and calls it. Nothing in the core changes.
2. **It needs new device work.** Implement it in the core. Expose it through a public `*Quda`
   entry point in `include/quda.h` and `lib/interface_quda.cpp`, taking and returning host
   types. Then add a thin adapter function declared in `quda_milc_interface.h`.
   [`development.md`](development.md) owns the obligations a `quda.h` change brings: the
   `check_params.h` entries and the Fortran mirrors. A host-reference test of the public entry
   point belongs in QUDA's own tests. A MILC run exercises only one caller of it.
3. **It needs a host order or field shape QUDA cannot convert.** Extend the core conversion. The
   MILC host gauge orders are themselves core code, compiled only when `QUDA_INTERFACE_MILC`
   defines `BUILD_MILC_INTERFACE`. That option does **not** decide whether the adapter source is
   compiled: `lib/milc_interface.cpp` is built either way.

## What crosses the boundary from MILC

- **Two precisions travel separately.** MILC passes `MILC_PRECISION`, the precision of its host
  `Real`, and a solver precision, as integers. Every host array and every scalar passed through a
  `void *` has MILC's `Real` type. The adapter must interpret it at the external precision, as
  `qudaExactCurrent` does for its mass array. A `double` read of a single-precision MILC buffer
  is the host-side twin of the storage bug above.
- **MILC reaches QUDA through one header and one initializer.** `include/generic_quda.h`,
  guarded by `HAVE_QUDA`, includes `quda_milc_interface.h`, and that header includes `quda.h`.
  `initialize_quda()` in `generic/milc_to_quda_utilities.c` is idempotent. `make_lattice()`
  calls it before pinning the site array, so every `HAVE_QUDA` build starts QUDA at lattice
  allocation; most QUDA-calling routines, not all, call it again. Makefile `WANT_*_GPU` switches become `USE_*_GPU`
  defines; `WANT_FN_CG_GPU`, for example, becomes `USE_CG_GPU`. Through MILC `6b9b8a06` enabling
  QUDA CG also forced the eigensolver switch on; from `d17e9559` the Makefile does not, and from
`ab5011f5` neither does CMake. The header's
  helpers, the pinned site lattice, and how the switches compose are in
  [`../milc/quda-host-helpers.md`](../milc/quda-host-helpers.md).
- **Some state is signalled in band.** MILC sets `num_iters = -1` before a solve to tell the
  adapter its links changed, and the adapter then invalidates the resident gauge field. Changing
  a solver call's argument handling can break that signal silently.
- **The adapter keeps state across calls.** File-scope statics in `milc_interface.cpp` track
  resident-gauge validity, the multigrid preconditioner, and the preserved deflation spaces.
  *Inferred from source, not tested:* a MILC call that goes straight to a public `quda.h`
  function and changes one of those resources leaves the adapter's flags stale. Prefer the
  adapter function when one manages the resource.

## The adapter signature is a contract between two repositories

A `qudaXxx` declaration in `quda_milc_interface.h` is compiled into both projects. Changing it
needs coordinated changes in QUDA and MILC, and a relink of every MILC executable. A MILC
executable binds the QUDA it was linked against; see
[`../milc/quda-linkage.md`](../milc/quda-linkage.md).

- **Prefer adding an entry point to changing one.** The adapter already keeps compatibility
  wrappers: `qudaInvert` remains as a wrapper around `qudaInvertDeflatable` for older MILC.
- **Size guards are partial.** The `quda.h` parameter structs carry `struct_size`, and
  `check_params.h` rejects a mismatch. In the MILC header, `QudaEigensolverArgs_t` carries one,
  but only some entry points check it, and `QudaInvertArgs_t` carries none. A member added to an
  unguarded struct that is passed by value goes undetected until results are wrong.
- **The two sides land at different times.** QUDA `develop` defined `qudaExactCurrent` for
  months before MILC `develop` had a caller: the caller, `ks_measure`'s current measurement
  under `USE_CURRENT_GPU`, lived on a MILC feature branch until PR #99 merged it
  (`d17e9559`, 2026-10-06). Check each side's branch separately before assuming an entry
  point is in use.
- **A feature macro lets MILC compile against either side.** `[source]` Merge `1739a0b6b`
  (PR #1680, 2026-12-18) adds four adapter entry points for force-gradient integrators,
  `qudaMomResidentSave`, `qudaMomResidentRestore`, `qudaGaugeResidentSave` and
  `qudaGaugeResidentRestore`, and defines `QUDA_MILC_HAVE_FG_RESIDENT` beside them so a MILC
  source can test for them. Each is a thin wrapper over a new public call
  (`saveResidentMomQuda`, `restoreResidentMomQuda`, `saveResidentGaugeQuda`,
  `restoreResidentGaugeQuda`), which is the layering this page asks for. MILC's caller is the
  force-gradient integrator in `ks_imp_rhmc/update_fg.c`, from MILC PR #112 (merge `75ae2b12`,
  2026-12-17); MILC `develop` through `155bf1f9` has none. Its use is described in
  [`../milc/applications/ks-imp-rhmc.md`](../milc/applications/ks-imp-rhmc.md). Three properties
  matter to a caller. A save cannot be
  nested: a second save before the restore stops in `errorQuda`, as does a momentum save with
  no resident momentum. The momentum save swaps in a scratch field that stays allocated on the
  device until `endQuda`, and the gauge save holds a full device copy of the resident gauge
  until its restore, so both add to device high-water. And the gauge pair never touches the
  host field: when nothing was resident at the save, the restore only drops whatever became
  resident since, and the caller must have put the host links back itself. Not run here.
