---
title: MILC quark-source types and parity
summary: All base-source keywords accepted by MILC's generic parser, their construction and support status, subset behavior, and staggered parity.
scope: [software:milc]
load_when: Constructing or debugging a MILC base quark source, determining its staggered parity, selecting an inverter for it, or comparing random-source correlators with output from older MILC builds.
evidence: source
sources:
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/include/generic_quark_types.h#L25-L86
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/generic/quark_source.c
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/libraries/gaussrand.c
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/generic/ranstuff.c
  - https://github.com/milc-qcd/milc_qcd/commit/9683296ca73334d0805bc3f2ba0feec22594e0bd
  - https://github.com/milc-qcd/milc_qcd/blob/a5f8f9fa2b473abb2cf2b4465a34ae4b71c5e785/libraries/gaussrand.c#L43-L105
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/generic/quark_source.c#L458-L476
  - https://github.com/milc-qcd/milc_qcd/commit/5c6ab6ee
  - operator's comparison against archived pre-2011-11 output
  - https://github.com/milc-qcd/milc_qcd/commit/c05e59dd
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/Makefile#L1033
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/Makefile#L1262-L1264
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/ks_spectrum/Make_template#L280-L284
  - https://github.com/milc-qcd/milc_qcd/blob/ab5011f5722dd423c9c459dea312ad0b6d565f45/libraries/Make_vanilla#L54
  - https://github.com/milc-qcd/milc_qcd/blob/6b9b8a06eec5746187bbfd197eac2629ab8d8e72/libraries/rand_ahmat.c#L15
  - operator's old-generator reproduction build
observed: "2026-10-09"
observed_on:
  software:
    milc:
      commit: 75ae2b128ded1f128dc3d4ceb0c34b95216b70e6
      branch: develop
---

# MILC quark-source types and parity

This page covers base-source keywords accepted by MILC's generic
`ask_quark_source` parser. The larger `enum source_type` also includes source and
sink operators; those are not additional base-source input choices.

For staggered fields, site parity is

```text
p = (x + y + z + t) mod 2
```

A source is **even** or **odd** only when every nonzero site has that parity.
Otherwise it is **mixed**. File-backed and multi-point sources are
data-dependent unless their contents are inspected.

## Analytic and complex-field sources

| Input keyword | Construction | Parity at fixed `t0` |
| --- | --- | --- |
| `point` | Unit complex field at one requested four-coordinate, replicated into the requested source color/spin. | `(x0+y0+z0+t0) mod 2` |
| `multi_point` | Equal-weight sum of `num_points` requested four-coordinate delta functions. | Pure only if every point has the same parity; otherwise mixed. |
| `corner_wall` or `corner_wall_0` | Unit field where `x`, `y`, and `z` are all even on the selected time slice. | `t0 mod 2` |
| `corner_wall_x` | Unit field with spatial residue bits `100`. | `(t0+1) mod 2` |
| `corner_wall_y` | Unit field with spatial residue bits `010`. | `(t0+1) mod 2` |
| `corner_wall_xy` | Unit field with spatial residue bits `110`. | `t0 mod 2` |
| `corner_wall_z` | Unit field with spatial residue bits `001`. | `(t0+1) mod 2` |
| `corner_wall_zx` | Unit field with spatial residue bits `101`. | `t0 mod 2` |
| `corner_wall_yz` | Unit field with spatial residue bits `011`. | `t0 mod 2` |
| `corner_wall_xyz` | Unit field with spatial residue bits `111`. | `(t0+1) mod 2` |
| `even_wall` | `+1` on every even site of the selected time slice and zero elsewhere. | Even |
| `evenandodd_wall` | `+1` on every site of the selected time slice. | Mixed |
| `evenminusodd_wall` | `+1` on even sites and `-1` on odd sites. | Mixed |
| `gaussian` | Deterministic spatial field `exp(-(r/r0)^2)` centered at the requested origin. | With `subset full`, mixed on an ordinary time slice. With `subset corner`, parity is `t0 mod 2`. |
| `random_complex_wall` | Independent complex Gaussian values on the time slice, each normalized to unit modulus. | With `subset full`, mixed. With `subset corner`, parity is `t0 mod 2`. |
| `wavefunction` | ASCII wavefunction interpolated using the requested lattice spacing and origin. | Data-dependent with `subset full`; `t0 mod 2` with `subset corner`. |
| `complex_field` | QIO complex field, reused for each source color/spin and optionally momentum phased. | File-data-dependent. |
| `complex_field_fm` | FNAL-format complex field, reused for each source color/spin and optionally momentum phased. | File-data-dependent. |

For a corner wall, the suffix names which spatial residue bits are odd. If
`t0 == ALL_T_SLICES`, time varies and the corner-wall source is mixed. An
`even_wall` remains even because its test uses full four-dimensional parity.

The generic interactive prompt does not list `multi_point` or the specialized
corner-wall keywords, but the parser accepts them at the observed revision.

## Color-vector and propagator sources

| Input keyword | Construction and support | Parity |
| --- | --- | --- |
| `random_color_wall` | Normalized random three-component color vector at each selected site. | Mixed with `subset full`; `t0 mod 2` with `subset corner`. |
| `vector_field` | QIO sequence of color-vector fields with requested `ncolor`. Requires QIO support. | File-data-dependent. |
| `vector_field_fm` | Accepted by the parser, but its FNAL reader branch is commented out at the observed revision. Do not treat it as a working source path. | Not applicable until the reader is implemented and validated. |
| `vector_propagator_file` | Takes immutable source records from the QIO KS propagator being reloaded rather than constructing a new source. | Embedded-source-dependent. |

Complex-field sources are diagonal in source color and spin. A color-vector
source carries its own color components instead of replicating one complex
field.

## Dirac-field sources

| Input keyword | Construction and support | Parity |
| --- | --- | --- |
| `dirac_field` | QIO series of Dirac fields through the Dirac-source entry point. The KS base-source input entry point rejects it. | File-data-dependent. |
| `dirac_field_fm` | Accepted by the parser, but its FNAL reader branch is commented out at the observed revision. Do not treat it as a working source path. | Not applicable until the reader is implemented and validated. |
| `dirac_propagator_file` | Takes immutable source records from the QIO Dirac propagator being reloaded. | Embedded-source-dependent. |

Parser recognition, application support, and a functioning constructor are
separate conditions. In particular, the two `_fm` field keywords above remain
visible in input parsing even though their construction code is disabled.

## `subset` behavior for staggered sources

The accepted values are:

- `full`: do not apply a spatial residue mask; and
- `corner`: retain only sites with even `x`, `y`, and `z`.

For the KS color-vector construction path, the `corner` mask is applied during
construction of `gaussian`, `random_complex_wall`, `wavefunction`, and
`random_color_wall`. At fixed `t0`, these masked sources have parity
`t0 mod 2`.

The field is parsed for all source records, but the KS construction path does
not apply this generic mask to point sources, explicit corner/even wall
sources, or loaded complex/vector fields. Do not infer their parity from the
`subset` input token.

Momentum insertion multiplies existing source values by phases and does not
change which sites are nonzero, so it does not change parity support.

## Random-color-wall normalization before 2011-11

Since `generic/quark_source.c` entered the public history (`5c6ab6ee`, 2011-11-29),
`random_color_wall` scales the color vector at each selected site to unit length, so
`|η|² = 1` per site; the routine is unchanged in this respect at the observed revision. Builds
from before that import — the `v7.7.2` development series — gave the same source twice that
amplitude, `|η|² = 4` per site. The line that did so is not in the public history.

A stochastic-wall bilinear is quadratic in its source, so a random-color-wall correlator from
such a build is exactly 4 times one from current code given the same input and random numbers;
masses are unaffected. Divide the older amplitudes by 4 before comparing them with current
output. This rests on one comparison against archived output from two builds of that series,
which agreed with each other. Those builds print each solve's `source_norm`, the squared norm
of the source on one parity, and a random color wall was 4 times an even-and-odd wall on the
same time slice. A current build made to reproduce the older random numbers then gave every
random-wall correlator record as exactly one quarter of the archived one.

To check any build, compare the `source_norm` of a random-color-wall solve with that of an
even-and-odd wall on the same time slice: their ratio is `|η|²`.

## Gaussian-origin defect, fixed for the complex routine at `d17e9559`

The deterministic `gaussian` source does not use the Gaussian random-number
routine and is not affected by this defect.

`random_complex_wall` and `random_color_wall` call
`complex_gaussian_rand_no`. Through `develop` `6b9b8a06`, its polar
transformation rejects only `r >= 1`:

```c
do {
  v1 = 2.0 * myrand(prn_pt) - 1.0;
  v2 = 2.0 * myrand(prn_pt) - 1.0;
  r = v1*v1 + v2*v2;
} while (r >= 1.0);
fac = sqrt(-log((double)r)/(double)r);
```

`myrand` returns values on a 24-bit grid that includes exactly `0.5`. If both
draws are `0.5`, then `v1 == v2 == 0` and `r == 0`. The accepted origin makes
the scale singular and can put a NaN into the MILC source before any inverter
or QUDA call.

Upstream commit `9683296ca73334d0805bc3f2ba0feec22594e0bd` adds the missing
`r == 0.0` rejection to the active complex routine. It reached `develop` in
PR #99 (merge `d17e9559`, 2026-10-06), so every `develop` checkout from there
on has the guard in `complex_gaussian_rand_no`; the validated `ks_spectrum`
stacks at `6b9b8a06` do not. The scalar `gaussian_rand_no` still omits the origin
guard at `75ae2b12` in both branches: the current one, and the `OLD_GAUSSRAND`
one, which the old complex routine calls twice.

A second NaN route is read from source and has not been run. In
`random_complex_wall` the unit-modulus normalization sits outside the time-slice
test, so for a single `t0` every off-slice entry of the zeroed complex source
field evaluates 0 × (1/0) `[source]`; the code has stood since 2014.
`random_color_wall` normalizes inside the test and is unaffected. Before using
`random_complex_wall` on a single time slice, check the constructed source for
NaN.

For a checkout without the merge, or for the scalar and legacy routines:

1. inspect the Gaussian rejection loop rather than assuming a branch name
   contains the fix;
2. require both `r >= 1.0` and `r == 0.0` to be rejected;
3. when debugging a random-wall NaN, check the source immediately after MILC
   constructs it, before investigating solver kernels; and
4. do not claim all Gaussian variants are fixed merely because the complex
   routine's patch is present.

## Reproducing the pre-2016 random-number generator

MILC replaced its uniform and Gaussian generators in `c05e59dd` (2016-02-15). The old ones
survive behind `#ifdef OLD_GAUSSRAND`, in files built by two different makefiles:

- `generic/ranstuff.c`, the uniform generator and its seeding, is compiled with the
  application's flags, so the define goes into the top-level `Makefile`'s `CCOMPAT`, where a
  commented-out line for it already exists; and
- `libraries/gaussrand.c`, the Gaussian pairing, and `libraries/rand_ahmat.c` go into the `su3`
  library, which the application's `libmake` rule builds passing only the compiler,
  `PRECISION`, `ARCH` and `COMPILER` — not `CCOMPAT`. The define must also go into
  `libraries/Make_vanilla`'s `OCFLAGS`, again present as a commented-out line.

`double_prn` has the same layout either way, so a define set in only one of the two places
builds and runs without complaint and draws from a mixed generator that matches neither. Set
both, rebuild the libraries from clean — make does not rebuild an existing library archive when
only flags change — and confirm the define on the `ranstuff.c` and `gaussrand.c` compile lines
of the build log. With both set, a current build reproduced archived pre-2016 random-color-wall
correlators record by record in one comparison, provided the other paths that changed since,
such as accelerated gauge fixing, were also matched. The old Gaussian loop carries the
origin-guard omission described above. Treat such a build as a validation build.

## Inverter consequence

A fresh parity-pure source can allow `CGZ` to skip the absent parity exactly.
Mixed sources require both CGZ parity systems. Other inverter types transform
or reconstruct the source differently, so source parity alone does not predict
their complete solve cost. See
[`staggered-inverter-types.md`](staggered-inverter-types.md).
