---
title: QUDA autotuning and tunecache reuse
summary: How QUDA identifies, selects, stores, and reuses tuned launch and communication-policy parameters.
scope: [software:quda]
load_when: Reusing, migrating, or validating a QUDA tunecache for tuning or benchmarking, or reading one to establish cache warmth or the build revision while interpreting a GPU profile.
evidence: source
sources:
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/README.md
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/NEWS
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/CMakeLists.txt
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/CMakeLists.txt
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/targets/cuda/target_cuda.cmake
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/targets/hip/target_hip.cmake
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/targets/hip/target_hip.cmake#L102-L112
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/coarse_op.cuh#L792-L820
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/tune_key.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/tune_quda.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/targets/cuda/tunable_kernel.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/color_spinor_field.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/gauge_field.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/communicator_quda.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/util_quda.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/tune.cpp
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/dslash.h
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/dslash_policy.hpp
  - https://github.com/lattice/quda/commit/d96a56f4e04cfe7158a923e06cc706af4e8a36cf
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/tune.cpp#L397-L437
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/tune.cpp#L1206-L1218
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/tune.cpp#L1039
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/lattice_field.cpp#L720-L751
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/lattice_field.h#L804-L814
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/communicator_quda.h#L722-L761
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/multigrid.cpp#L237-L242
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/milc_interface_internal.hpp#L351-L366
  - https://github.com/milc-qcd/milc_qcd/blob/75ae2b128ded1f128dc3d4ceb0c34b95216b70e6/generic/milc_to_quda_utilities.c#L14-L25
observed: "2026-10-07"
observed_on:
  software:
    quda:
      commit: 1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1
      branch: develop
---

# QUDA autotuning and tunecache reuse

For a benchmark, reuse a tunecache across a source, build, or runtime change only when every
tuning problem exercised by the measured workload is demonstrably unchanged. Treat QUDA's
Git-version rejection as a conservative screen, not as proof that retuning is necessary. If an
affected entry cannot be ruled out or safely replaced, populate a fresh cache before measurement.

This rule is deliberately asymmetric. Avoiding an unnecessary tuning pass saves setup cost;
silently reusing a no-longer-optimal launch or communication policy can bias the benchmark the
cache was meant to support.

## What the autotuner does

Most performance-critical QUDA operations derive a `TuneKey` and ask `tuneLaunch` for a
`TuneParam`. A cache hit returns the stored parameter after launch-validity checks; it does not
remeasure the alternatives or establish that the stored choice is still optimal. A miss explores
the tunable's candidate space, times candidates on the device, retimes the best first-stage
candidates, and stores the fastest surviving choice.

The generic candidate space can include block and grid dimensions, dynamic shared-memory
over-allocation, shared-memory carveout, and four operation-defined auxiliary integers. Some
policies use those auxiliary values to select algorithms. In particular, multi-GPU dslash policy
tuning can choose communication and overlap strategies as well as kernel launch parameters.

## The cache has three distinct identities

| Layer | Stored content | What it establishes |
| --- | --- | --- |
| file header | QUDA semantic version, Git descriptor, and `QUDA_HASH` build descriptor | whether QUDA's coarse whole-file gate accepts the cache |
| `TuneKey` | `volume`, `name`, and `aux` strings | which stored row a tunable looks up |
| `TuneParam` | block and grid dimensions, shared-memory settings, four auxiliary values, tuning time, and comment | the launch or policy choice reused on a hit |

At the observed revision, CUDA's `QUDA_HASH` contains only CPU architecture, configured GPU
architecture, and CUDA compiler version; HIP has the analogous HIP compiler descriptor. It is
not a content hash and does not cover the full CMake configuration, flags, host compiler,
driver/runtime, communication libraries, or source. The Git descriptor comes from `git describe`
during CMake configuration. Consequently, a header mismatch can reject a harmless comment-only
commit, while a matching header cannot prove tuning equivalence after an unrecorded build or
runtime change. From `8c9321ed2` (PR #1648, 2026-08-21) a HIP build for several architectures
writes the whole list, joined by `+`, into both the `gpu_arch` field and the Git descriptor, so
its header differs from a single-architecture build's even on the same device, and a cache
tuned by one is rejected by the other unless the version check below is disabled. Read from
source.

Setting `QUDA_TUNE_VERSION_CHECK=0` disables all three header comparisons together: semantic
version, Git descriptor, and build descriptor. It does not weaken only the Git check. Use this
override only as the final mechanical step after the compatibility audit below, and record it as
part of the benchmark environment.

## What a `TuneKey` captures

Key construction is distributed among the tunable implementations rather than enforced by one
complete schema. Representative keys encode local field dimensions, operation or functor type,
precision, field order, spin and color, vector layout, right-hand-side count and tiling, dslash
subtype, dagger and xpay state, and selected compile-time policies. Multi-GPU dslash policy keys
also append partition topology, visible-device ordering, P2P/GDR/NVSHMEM state, and the enabled
policy set. From merge `8a9f5ead7` (PR #1668) that state includes `p2p_force=`, so every key that
carries it, the fine dslash policy keys and the coarse dslash keys alike, changed text at that merge
and matches no row tuned by an earlier build. That `p2p=`/`gdr=` suffix is also the only reliable
witness of the GDR setting under the QMP communicator backend, where QUDA's announcement line cannot
print — see [`../runtime-environment.md`](../runtime-environment.md).

These are strong distinctions, but they are not a proof that every performance-relevant input is
encoded. For example, `QUDA_ENABLE_TUNING_SHARED` can change generic shared-memory candidate
enumeration without being appended to the generic key. A changed key naturally misses and tunes a
new row. The dangerous case is changed generated code, candidate enumeration, parameter meaning,
or execution environment under an unchanged key: QUDA silently returns the old row and checks
basic launch validity, not current optimality.

## An `aux` field is evidence about the cache, not about the run

Auxiliary strings are printed as part of a tuning event, and a tuning event happens only on
the **first** execution of each distinct kernel shape. Reading them as a record of what the
run did is a live inference error.

The concrete case: QUDA's `parity=` field appears inside autotuning `aux` strings. **The
absence of `parity=0` from a log is evidence about the tunecache, not about which parities
executed** — a warm cache simply does not re-tune, and so does not re-print. Determine
parity behaviour from the calling application's inverter semantics
([`MILC staggered inverter types`](../../milc/internals/staggered-inverter-types.md)),
never from which kernel tags happen to appear.

The general rule: an `aux` field tells you a key was tuned at that moment. It does not tell
you how often the operation ran, and its absence does not tell you the operation did not run.

## Cache warmth is per shape, not per parameter name

A cache is warm for the exact keys it holds. Changing a parameter that alters a kernel's
**shape** produces new keys and a fresh round of tuning, even when the surrounding
build looks unchanged and the geometry is identical.

For staggered multigrid this bites on coarse colour specifically: changing a near-null
count at an unchanged coarsest volume still pays a full coarse-operator retune, because the
coarse-operator kernels are instantiated per coarse colour. **Treat warmth as per terminal
shape *and* colour.** Budget a cold retune whenever either moves, and do not carry a warm
measurement across such a change without re-warming.

**Gauge reconstruct is the same mechanism and is easier to miss, because it is set in the
environment rather than in any input file.** Reconstruct is a template parameter, so each type
is a separate kernel specialisation: changing it produces new keys for the kernels that read or
copy the long links, and the memory operations keyed by their size, while every other entry still
hits. A run seeded from a cache built at
another reconstruct is therefore **partly** warm — neither the cold-start case nor the warm one —
and a timing taken from it has to say so. See
[`milc-gauge-reconstruct.md`](milc-gauge-reconstruct.md) for the variables and their defaults.

## Rank placement inside a node is not encoded in any key

The tunecache is keyed on the tuning *question*. Where a change moves the right *answer* without
moving the question, every entry is reused and QUDA answers the new situation from memory. **Rank
placement within a node is the one such change identified so far, and it is invisible.**

Which ranks share a node decides how much of a halo exchange crosses the intra-node interconnect
rather than the fabric, which is exactly what a dslash *policy* tuner times its candidates against.
Four fields in a policy key look as though they carry placement, and none does:

| field | what it actually is | moves with placement? |
| --- | --- | --- |
| partition topology | the **logical** rank grid, global dims divided by the partitioning | no |
| device ordering | the visible-device list as each rank sees it | no |
| partitioned-dimension mask | which dimensions are partitioned at all | no |
| `p2p=` | see below | **no** |

`p2p=` is the decisive-looking one. It is built from a count of peer-to-peer-enabled directions that
is **globally reduced across the job and then collapsed to a boolean**, multiplied by the run-time
peer-to-peer mask: the `QUDA_ENABLE_P2P` value, `3` when unset, plus `4` when GDR is on in a build
through `200cc07d5` and never from merge `8a9f5ead7`. It therefore decodes as *"peer-to-peer exists
somewhere in this job, and all its features are enabled"*, and takes the same value under any
placement that co-locates ranks at all. **The key string is byte-identical across two placements
whose tuned answers differ.** `[source]` In a `-DQUDA_MNNVL=ON` build, from merge `200cc07d5`, every
neighbour rank is a peer-to-peer candidate whatever its host, so there `p2p=` does not record even
co-location; see [`rank-placement.md`](rank-placement.md).

Every other knob in a staggered campaign — geometry, partitioning, right-hand-side count — changes
a local volume, a communication dimension, or the RHS count, so the cache misses and retunes
unprompted. Placement is the exception, which is why it goes unnoticed.

**The stake is concentrated, not diffuse.** In one measured cache of roughly eight hundred entries,
exactly thirty-two carried `p2p=` and all thirty-two were `Staggered` dslash *policy* entries — one
per exercised sub-grid volume and precision. In the run of interest those two policy entries were
the top two lines of the profile at over ninety percent cumulative. Note that entries merely
*mentioning* a policy in their auxiliary string are a much larger and different set: the majority
tune launch parameters for one kernel and carry no placement content at all. Select on the
`p2p=` field, not on the word.

**The remedy, as validated:** seed a fresh cache from the existing one with the `p2p=`-carrying rows
removed. In the recorded case exactly the stripped entries retuned and nothing else, all of it
inside the discarded first solve, costing one warm-up solve rather than a separate tuning pass.
What remains argued rather than measured is that those rows are the *complete* placement-sensitive
set; the stripped cache was never run against an unstripped one, so the evidence shows stripping
them is sufficient for a clean comparison, not that stripping fewer would have failed.

**The general rule this instantiates:** before reusing a cache across a change, ask not only which
keys the change moves but whether it moves any tuned *answer* while leaving its key fixed. A key
field that names a globally reduced or build-derived quantity is the shape to look for,
because such a field distinguishes builds and jobs while being constant across the placements,
orderings and assignments within one job.

## Counting tuning events: do not anchor the pattern

A tuning diagnostic is not always emitted at the start of a line. Where a solve runs on a
sub-partition, QUDA prefixes the line with a sub-grid and cycle tag, so the record does not begin
with `Tuned`. **Anchoring the count as `grep -c "^Tuned "` therefore undercounts precisely the
events that occur inside a timed solve** — which are the only ones that contaminate a measurement.
Recorded undercounts from one campaign: two reported against four actual, and fifty-five against
eighty-six.

Count unanchored, then compare line positions against the first solve marker:

```bash
grep -c "Tuned " <log>                      # total, unanchored
grep -n "Tuned " <log> | tail -1            # last tuning event
grep -n "<first solve marker>" <log> | head -1
```

**A `Tuned` line is printed only at `QUDA_VERBOSE` or above, so the count misses quiet tuning.**
`[source]` at `c1224c588`: the line is logged at `QUDA_VERBOSE`, judged against the verbosity in
force when the kernel tunes. Inside a multigrid level that is the level's `mg_verbosity`, pushed on
entry, where MILC's `true` means `QUDA_VERBOSE`. Everywhere else — CG, the outer solve, link
construction, BLAS outside a level — it is the verbosity MILC initialises QUDA with, which is
`QUDA_SUMMARIZE` unless MILC was built with `SET_QUDA_SILENT`, `SET_QUDA_VERBOSE` or
`SET_QUDA_DEBUG_VERBOSE`. So under MILC defaults a CG
invocation can tune with no `Tuned` line at all, and an MG invocation prints only the tuning that
happens inside a level. In one campaign an MG tuning invocation printed over a thousand `Tuned`
lines while a CG tuning invocation printed none and still added dozens of rows to the cache
`[observed]`.

**The cache records every tuning event, whatever the verbosity.** Each tuned row's comment ends
`, tuning took <s> seconds at <time>`, the time in the process's local time zone, and a row the
tuner did not tune is marked `# default`. So when a log is silent, count new rows from the cache's
growth, date each one by its comment against the invocation's timeline, and bound its cost by the
seconds it records. Prefer a `Tuned` line's log position where one exists, because it places the
event exactly against the solve records; a comment timestamp is only as precise as the timeline
it is compared with. `[observed]` once: a warm MG invocation gained a tuned BLAS row with no
`Tuned` line, and its comment placed it within the invocation.

**A nonzero count is not itself disqualifying.** What disqualifies a figure is a tuning event
*inside the measured region*. In one fourteen-leg run, eight legs had nonzero counts and zero
contaminated timings, because every event landed before the first solve completed; the count alone
would have condemned the run. This is the QUDA-specific detection procedure for the rule
[`measurement.md`](../../../conventions/measurement.md) states generally — locate the last tuning
event relative to the first retained sample, and label the figure `clean` or `contaminated`
accordingly.

**Budget a shape QUDA has never built as two submissions, not one.** The first execution of
a new coarsest shape pays its whole tuning cost at once, and that cost is of the same order
as a short-queue walltime — it can consume the allocation before the run reaches the stage
it was submitted for. Submit a **build stage** whose declared purpose is to tune and save
the cache, then a **warm stage** seeded from it.

In one measured scan every one of five first attempts timed out and every one of five warm
retries completed its setup, with new cache entries in the high hundreds on the first
execution against a few to a few hundred on the retry. The entry counts are properties of
that placement and shape; what transfers is that the cost is **one-time per shape** and
large enough to be scheduled around rather than absorbed.

Two of those build stages also completed and saved work beyond the cache — an eigensolve, in
that case — which turned the second submission into a cheap load. So the two-submission rule
bounds the first stage; it does not imply the second costs the same.

**A sweep over a key-bearing parameter introduces one new shape per value, so the tuning cost
scales with the sweep.** Where the parameter being varied is itself part of the tune key — a batch
or right-hand-side width is the common case, since kernels are instantiated per width — each new
value is a shape the cache has never held, and the rule above applies once per value rather than
once per rig. Budget it that way: count the distinct new shapes the rig will introduce, not the
number of submissions.

**The cost lands as wall clock, and it lands on the last legs.** A leg pays its tuning when it
first runs, so a multi-leg rig spends that cost leg by leg and arrives at its final legs with
whatever walltime is left. In one recorded fourteen-leg run about a quarter of the booked walltime
went to tuning six new widths, and the final leg was killed by the wall before reaching its first
solve.

**What earns this its own rule is that the measurement checks cannot catch it.** That same run's
timings were clean: its input structure kept every tuning event inside a discarded first solve, so
every retained figure was uncontaminated and both the first-solve and tuning-event checks passed.
The defect was in the *schedule*, not in the numbers — so a rig whose measurements are verified
correctly can still lose a leg this way, and only a walltime estimate that counts new shapes
prevents it.

**It also lands outside the solver, in phase timers that read like recurring cost.** An
application that builds its links through QUDA tunes the link-construction kernels on first use,
inside that phase. In a MILC `ks_spectrum` HISQ run, each of two cold-cache invocations logged 58
tuning events between the gauge reload and its `FLTIME` line — staple, link, unitarization and
long-link kernels — and its `FLTIME` was about forty times that of the twelve warm invocations,
which logged none `[reproduced ×2]`. A projection that takes a phase timer from a cold run as its
per-invocation cost overstates every warm invocation by the tuning; in the recorded case that was
most of the error in a walltime projection that overshot by more than half. Take phase timers
from a warm invocation, or locate the tuning events inside the phase first, as for a solve.

## An absent cache and an empty one are not the same file

QUDA cold-starts when the cache file is **missing** and **aborts** when it is present and
zero-byte. A run intended to start cold must therefore ship with the file **absent**, not
truncated, and a guard asserting cold state must test **absence**: a size test such as
`[[ -s FILE ]]` is satisfied by an empty file and passes exactly the case that aborts. One
recorded submission was lost to this.

**A cache whose header does not match the running library aborts as well; it is never a cold
start.** `[source]` at QUDA `c1224c588`, unchanged from `b6998853f`: `loadTuneCache`
compares the header's semantic version, Git descriptor and `QUDA_HASH` with the library's and calls
`errorQuda` on the first mismatch (`lib/tune.cpp`). Every "rejection" in this leaf is therefore a
failed process, not an ignored file. A cache copied forward across a rebuild — any new commit, the
comment-only case above included — costs the step it is loaded in unless it is removed, which
makes the run cold, or the version check is waived after the audit below. A launcher for a new
build should make its cold state explicit (the cache absent) and refuse an inherited
`QUDA_TUNE_VERSION_CHECK`, so the waiver is only ever a recorded decision.

The inverse guard, for a run seeded from a known cache, is the mirror image: require the seed to
be **present**, verify its checksum against the recorded value, refuse to overwrite an existing
working copy, and check the seeded entry count against a floor. Negative-test both an absent and a
corrupted seed before relying on either.

## Verifying reuse can cost as much as retuning, and cannot see the risk that matters

The controlled workflow below is sound, and it is not always the economical choice. It requires a
warm run followed by a second warm run demonstrating no tuning diagnostics and no new rows —
**about the same expenditure as simply populating a fresh cache** — while leaving in place the one
failure it cannot detect: a stale row returned under an unchanged key, since the loader validates
that a launch is *legal*, never that it is still *optimal*.

So when the compiled capability set changes, **default to a fresh cache and justify reuse, not the
reverse.** Reuse is worth verifying when the cache is large relative to the work and the changed
surface is genuinely narrow; it is poor value when much of the cache is invalidated anyway. A
worked case: after a rebuild that changed only the compiled coarse-colour set, roughly `70%` of
entries carried a coarse colour and could not survive the change, leaving only fine-level and
untagged policy keys able to hit at all.

## Benchmark-scoped compatibility test

Define the cache's scope by the exact workload and measured region, not by the QUDA repository as
a whole. For every `TuneKey` exercised there, establish all of the following:

1. The key still names the same operation and the stored `TuneParam` fields have the same meaning.
2. The generated device and communication code reachable from that operation is unchanged in any
   way that could alter the best candidate.
3. Candidate enumeration, launch construction, and policy availability are unchanged.
4. The performance-relevant environment is equivalent: accelerator model and partitioning,
   compiler and code-generation options, driver/runtime, communication stack and routing, rank
   placement, topology, tuning controls, and representative operating conditions.
5. Every changed path that is exercised but intentionally receives a new key is warmed and tuned
   before the measured series.

The test asks whether the tuning problem changed, not whether a fresh cache would be byte-for-byte
identical. Timing noise can select a different near-tied candidate even when the problem is
equivalent.

### Changes that can justify reuse

Reuse across a Git mismatch is justified when the audit closes every path above. Typical examples
are:

- comments or documentation that are not build or code-generation inputs and cannot affect
  source-location-dependent behavior;
- tests, examples, disabled features, or unbuilt files unreachable from the declared workload;
- formatting or refactoring for which the relevant generated code, key construction, candidate
  space, and launch semantics are shown to be unchanged;
- a change confined to a kernel family that the benchmark does not exercise; or
- a changed operation that provably receives new keys while all reused entries remain unchanged.

A host-only change is not automatically safe. Host code can select a different tunable, construct
its key or arguments, change overlap and ordering, or alter which kernels execute.

### Changes that require replacement or a fresh cache

Do not reuse an affected row after a change to any of the following unless equivalence is
independently demonstrated:

- a kernel, functor, template, inline helper, generated source, or device-code option on the
  measured path;
- `TuneKey`, `TuneParam`, cache serialization, tuning controls, candidate enumeration, launch
  construction, or policy-selection code;
- compiler, optimization or architecture flags, JIT configuration, relevant build options, or
  runtime/driver components that can change generated code;
- accelerator model, MIG or analogous partitioning, a materially different enforced clock or
  power policy, or another hardware condition that can change the optimum; or
- communication implementation, library, transport, topology, process placement, P2P, GDR, or
  NVSHMEM behavior relevant to a tuned policy.

Also use a fresh cache when the affected keys cannot be bounded with confidence. At the observed
revision, QUDA exposes a read-only cache map and no supported interface for deleting or retuning a
selected on-disk entry, so removing rows from the stored file is unsupported, format-sensitive, and
the caller's responsibility to validate. It is nonetheless the only mechanism available when the
affected set is small, identifiable by a key field, and expensive to retune wholesale — and it has
been done successfully once, by selecting on `p2p=` for a placement change (see *Rank placement
inside a node is not encoded in any key*). Where it is used, the obligations are the caller's:
identify the affected rows from the source rather than by pattern-matching prose, seed a copy and
preserve the original immutably, and **verify from the run that exactly the intended rows retuned
and nothing else** — a check the tuning-event count makes cheap. A naturally new key can be added
to a copied cache; an affected unchanged key otherwise requires a fresh cache unless a future QUDA
revision supplies a supported selective replacement mechanism.

## Controlled cross-build reuse workflow

1. Freeze the benchmark workload, measured region, correctness checks, and performance acceptance
   threshold. Preserve the source cache immutably with its header, checksum, producing software
   and build identity, machine and accelerator identity, runtime and communication environment,
   decomposition, and tuning controls.
2. Work from a copy in an isolated writable `QUDA_RESOURCE_PATH`. Do not let concurrent jobs write
   the same cache; QUDA's source notes that its exclusive lock-file method is not robust on Lustre
   without filesystem `flock` support.
3. Audit the old-to-new source and build difference against the key set and measured call path.
   Use `QUDA_ENABLE_TRACE=2` during a production-shaped diagnostic run when an execution inventory
   is needed: level 2 records every `tuneLaunch` call and its key. Disable trace for the measured
   series because tracing is diagnostic work.
4. If the header differs and the audit establishes equivalence, set
   `QUDA_TUNE_VERSION_CHECK=0`, record the waiver and its evidence, and run a complete
   production-shaped warmup with tuning enabled. Missing or intentionally new keys will tune and
   join the copied cache.
5. Run the same warmup again. Require no `Tuned ...` diagnostics, no new cache rows, and no
   correctness failure before starting the benchmark. Active multi-GPU tuning can perturb binary
   reproducibility, so complete the tuning run before the measured series.
6. Remove diagnostic tracing, freeze the warmed cache and environment, and verify that the
   measured series performs no autotuning. Keep tuning enabled: at the observed revision,
   `QUDA_ENABLE_TUNING=0` skips cache loading and uses default launch parameters rather than
   reusing a complete cache. Those defaults are not always legal: before `00c7ef33d` (PR
   #1651, 2026-09-04) the coarse-operator construction kernels that swap their coarse-colour
   grid into the launch's y dimension could exceed the device grid limit at a large coarse
   volume when untuned, and from that merge the default launch grows its block until the
   grid fits or fails with a message naming the limit. Read from source. Use application
   timers or a current-run profiler for benchmark evidence. If any compatibility question
   remains open, stop and build a fresh cache.

If a cross-build cache gains even one new row, QUDA writes the entire combined map with the
current header. Old rows then appear beneath the new build identity even though they were
not retuned. Preserve the immutable source cache and external provenance record so this
rewrite does not erase the cache's lineage.

## Tunecache timing is not current-run timing

Each stored row carries the time measured when that row was tuned. Cache hits increment a call
counter but do not update the stored time. QUDA's `profile*.tsv` reports are first-order estimates
formed from cached time multiplied by current call count, and full trace records likewise carry
the cached time. After cross-build reuse, these files can contain stale timing estimates even
when the selected parameters remain optimal.

**Per-call stability across trials that share a cache is a signature of that sharing, not of
measurement precision.** Two runs reporting the same per-call time for a key are reporting the
same stored number, and will do so however much their actual execution differed.

Use a level-2 trace as a key and execution-order inventory, not as proof of present performance.
Base a benchmark comparison on measurements made by the current run, with tunecache population
outside the measured region.

## Tuning backs up the fields a kernel overwrites

`[source]` Before a tunable's candidates are timed, the fields it overwrites are copied aside, and
they are restored after the last candidate, so one backup of each such field lives for the whole
tune of that tunable. Through `00c7ef33d` the copy is always pageable host memory. From merge
`bb4a95a60` (PR #1671), `QUDA_TUNE_BACKUP_MEMORY` chooses `host` (the default), `pinned` or `device`
for device fields; host fields always back up to host memory. A `device` backup is allocated
outside the device pool, so it adds the field's size to the device high-water of a cold run for
the length of that tune and is not reused afterwards; under `QUDA_ENABLE_MANAGED_MEMORY=1` it is
managed memory like any other device allocation. A `pinned` backup is drawn from the pinned pool.
The tunecache file and its keys are the same for all three. None of the three was run here, so the
effect on QUDA's printed memory counters is read from the allocation paths, not measured.
[`../runtime-environment.md`](../runtime-environment.md) owns the default.

## Evidence limits

This page is a source-level analysis of QUDA at the observed revision, not a runtime validation on
every supported accelerator and communication backend. Key examples are representative rather
than exhaustive because individual tunables construct their own auxiliary strings. Recheck the
implementation before relying on selective invalidation, cache-format details, or environment
variables in a later QUDA revision.
