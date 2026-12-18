# LQCD Agent Handbook — Development Log

This file is the episode record: session narratives, defect forensics, measured figures and
acceptance evidence. It is developer-mode material and is **not** read at session start —
`ARCHITECTURE.md` §3.1 and `modes/developer.md` both say so. Open it by name when you need
the evidence behind a decision recorded in `ARCHITECTURE.md`, or behind a status recorded in
`ROADMAP.md`.

Entries are appended, never rewritten. Nothing here is a rule. A rule lives in
`ARCHITECTURE.md`, in a knowledge leaf, or in a control; an entry found to carry one has
been filed in the wrong place, and the fix is to move the rule, not to cite this file.

The sections below were moved verbatim from `ROADMAP.md` on 2026-09-16. Source order is
preserved rather than re-sorted by date, so the move is checkable byte for byte against the
commit that made it.

<a id="defect-repairs-and-imports"></a>
## Defect repairs and imports

**The capture gap is closed (2026-09-16).** `conventions/profile-capture.md` now carries the
planning-time recipe — what to request from Nsight Systems, rocprofv3 and rocprof-sys, the
`nsys export --type sqlite` step every tool here requires, the per-rank naming rule, and what no
tracer setting supplies — and the machine profiles carry profiler availability as an optional
`profilers:` block, present on Perlmutter and Frontier and deliberately absent on DeltaAI, where
it was never established. The import also found that the tool's own rocpd re-profile commands
produced an unreadable artifact; see the eighth-session entry below, which records that, the
per-rank constraint behind the naming rule, and one newly owed item in `diagnostics.py`.

**The change-proposal harness landed 2026-09-15** as `tools/run-change-proposal`, discharging
the owed item recorded below. `modes/developer.md` now names it as the pre-commit step, with
`run-validator` kept for the narrower case. It reports what each step *examined*, not only what
it concluded, because the two failures it exists for are silent ones.

**Host-sample naming landed 2026-09-15** as `gpu-profile-summary.py host-samples`, with the
reading in `conventions/profile-metrics.md`, the step in `playbooks/analyze-profile.md` and the
routing in `modes/performance.md`. It closes the gap both other window tools leave: they *size*
unattributed host time and cannot name it, because it is unattributed exactly when no traced
call is in progress. `nsys.py` reported `has_cpu_samples=False` unconditionally until this
change, so the one instrument that can name host compute declared itself absent on every
capture that had it.

**Transfer residency, `gap-detail` and `--phase N` landed 2026-09-16**, from a seventh-session
analysis of the same B200 capture. All three crossed
[§prefer-a-tool](ARCHITECTURE.md#prefer-a-tool)'s counter in that one session and were closed in
it. The first is the one that mattered: `MemcpyRow` read `copyKind` and `bytes` only, so a
device-to-device row **averaged an unprefetched-managed population against an ordinary one** and
reported a single unremarkable rate — the tool was not silent on
`software/quda/internals/managed-memory.md`'s discriminator, it concealed it, and `memcpy` now
splits by `srcKind`/`dstKind` and names a split above an order of magnitude itself. `gap-detail`
names the individual structural stalls inside an idle residual, from **merged** kernel intervals
rather than consecutive launches, so it does not inherit the hand query's unstated
no-concurrency precondition. `--phase N` removes the `--start-ns`/`--end-ns` transcription that
`phase_segmentation` had only made *detectable*, and resolves through `detect_phases` rather
than a full summary — the same waste `cmd_phases` was corrected for. Readings in
`conventions/profile-metrics.md` and the QUDA leaf, steps in `playbooks/analyze-profile.md`,
routing in `modes/performance.md`. Full suite 396 passing, validator unchanged at 17 P2
advisories and Tier 0 5844/6144 bytes.

**Launch-geometry extraction for the tunecache-warmth gate landed 2026-09-15** as
`gpu-profile-summary.py launch-geometry`, discharging the item owed on the next QUDA
performance session. `KernelRow` now carries the six extents on both formats, with
`ProfileCapabilities.has_launch_geometry` and an `available: False` path; the reading is in
`software/quda/profiling.md` and the vendor-convention rule in `conventions/profile-metrics.md`.
**The parallel rank loader is deliberately not on this list** — three observations crossed a counter built for silent arithmetic errors, and a
serial loader is slow rather than wrong, so it is ordinary ergonomics and not a defect-rate
obligation. Then Slice 4's remaining scheduler-placement, capture, and budget-ledger work.

This document owns mutable build state, acceptance evidence, pending decisions, and the single next action.

On 2026-08-28 two session-start defects were repaired without changing the Slice 4 next
action. An agent sandbox on Perlmutter wrote placeholders over ten tooling paths under the
handbook root; Git reported them as `??` and stage 2 stopped orientation on an apparently
dirty tree. Those paths are now ignored in `.gitignore` and `ARCHITECTURE.md` §4.3 gained
rule 3a. The rule records why the fix is a declaration rather than a test on the placeholder:
the same sandbox represented the same paths first as character devices owned by `nobody` and
then as empty unwritable regular files owned by the operator, so ownership, size, mode, and
file type were all unreliable. Separately, that session could not fetch upstream because the
sandbox `HOME` is read-only, so rule 6 and the playbook now prescribe one
`git -c credential.helper=` retry and an explicit stop when freshness stays unverified. The
eleven tests that copy the repository were failing on the same placeholders and now route
their copies through `tests/support.py`.

On 2026-08-29 a routing defect was repaired without changing the Slice 4 next action. An agent
wrote and submitted three batch scripts without loading `conventions/batch-scripts.md`, although
the Tier-0 pointer and `conventions/INDEX.md` were both correct. `ARCHITECTURE.md` §7.8 was
amended to record that a Tier-0 pointer alone does not achieve "every time", and the trigger was
added to the four `modes/*.md` routing sections, `playbooks/tune-solver.md`, and
`playbooks/start-session.md` stage 6.

On 2026-09-02 the staggered memory-model toolchain was repaired without changing the Slice 4
next action. Three defects were fixed, all found by comparing predictions with measured QUDA
counters on an independent 0.09-fm target. (1) `mg-fit` reported a total that is flat in
`nvec_3` whenever the winning allocation phase does not carry the coarsest eigenspace, which
includes the page's own 0.04-fm example at the strongest prediction tier; it now reports
`detail.deflation_enters_total` and warns. (2) `quda_staggered_geometry.py` omitted QUDA's
asqtad long-link rule, so a level-1 aggregation extent below three was reported
`source_status: pass` although QUDA aborts on it; `--allow-truncation` exposes the truncated
space deliberately. (3) Neither tool checked QUDA's MMA coarse-gauge-colour restriction, under
which `2*nvec_(L-1)` must be one of 12, 48, 64, 128, 192 — a constraint on a derived quantity
that a legal, compiled `nvec` can still violate at runtime.

**No fitted constant was changed and no predicted value moved.** The empirical accuracy
observations from that target are recorded on the memory page as scoped observations, never as
correction factors: their population is one workspace, one build, and one ensemble, and the
corpus that justifies the published errors is not in this repository, so a refit could not be
re-validated — only asserted. A new regression test pins the documented 0.04-fm and 0.06-fm
examples so a later model change cannot move them silently. One pre-existing fixture in
`tests/test_slice5_memory.py` asserted that a hierarchy with a level-1 extent of two was
source-valid; it was corrected to a legal geometry, preserving the test's arbitrary-lattice
intent.

Later on 2026-09-02 the remaining deferred feedback from the same 0.09-fm campaign was
triaged and admitted, again without changing the Slice 4 next action. Eight items landed
across five fact classes: coarse-deflation solver support and its silent-disable branch, the
`deflate_a_min` convergence gate with a two-method probe recipe and its measured
low-bias limitation, and `deflate_block_size` (`coarse-deflation.md`); the CA coarse solver's
`Nkrylov == maxiter` mode selection (`staggered-multigrid.md`) and an eigensolve triage gate
that reads restart count and delivered prefix before anything else (`diagnostics.md`); the
`CONGRAD5` timer-line asymmetry between MILC's CG and MG inverters, with the rule to build
comparisons per delivered propagator (`staggered-inverter-types.md`, cross-referenced from
`staggered-solver-selection.md`), plus the tunecache `aux`-field inference trap and
warmth-is-per-shape-and-colour (`autotuning.md`); Slurm host-selection options
(`scheduler-surfaces.yaml`, with `schemas/scheduler-surface.schema.json` extended to admit
them as optional); and a cost model ranks candidates but cannot promote one
(`staggered-multigrid/tuning.md` and `playbooks/tune-solver.md`).

Four candidates were **rejected or folded** rather than admitted, and the reasons are the
reusable part: a strong-scaling figure from one ensemble at two node counts stayed an
episode; a duplicate timer-line entry was folded into the inverter-types fact so there is one
canonical home; a sandbox subprocess defect was not LQCD knowledge at all; and a proposal to
give the work modes a periodic "what should now be a tool" checkpoint is a design change to
`ARCHITECTURE.md` §7.5d's scope rather than a fact, so it is left for its own decision.
Empirical items carry explicit labels — the `deflate_block_size` note is mechanism-plus-caveat
on one uncontrolled observation, and the coarse-deflation silent-disable branch is
source-derived and has never been observed at runtime.

A review of that batch then corrected two placement and naming defects, and both are worth
recording because they are the same class of error. **First, a campaign-local extractor field
name reached the handbook**: an actionable check was written against `deflating_vectors_applied`,
which exists only in the working project's own tooling, so a reader had no way to obtain it. It is
now expressed as the literal `Deflating <N> ...` lines QUDA emits, including the distinction that
the two wordings are **not** the same quantity. A campaign cost-model symbol reached
`staggered-multigrid/tuning.md` the same way and now uses the handbook's own `V3`. Every
identifier in the batch was then re-checked against QUDA/MILC source or an existing handbook
definition.

**Second, general eigensolver knowledge had been filed under staggered multigrid.** The
completion-only printing rule, the deflation-application log forms, the filter-window
convergence gate, the two window-establishment methods, and the block-variant diagnostics apply
to every QUDA eigensolver caller, so they moved to `software/quda/solvers/eigensolver.md`, with
`staggered-multigrid/coarse-deflation.md` reduced to what is specific to the coarsest level of an
MG hierarchy plus pointers. That move exposed a naming hazard worth its own section: **the same
parameter has a different name at every entry point.** The MILC multigrid parameter file's
`deflate_` prefix is not a QUDA field prefix, the standalone and MG-embedded test CLIs use
`--eig-*` and `--mg-eig-*`, and MILC's non-multigrid deflation path uses unprefixed members with
an `n_ev_deflate` that has no `deflate_`-prefixed counterpart at all. `eigensolver.md` now carries
the mapping table, and guidance written in one spelling must be translated before it is applied
through another.

A second review pass then found that **`V3` was ambiguous and the handbook contradicted itself
about it.** The MG overview defined `V2`/`V3` as executed-level indices while
`hierarchy-and-setup.md` defined `V3` as "the global coarsest-grid extents" — readings that
coincide only at four levels, since a three-level hierarchy's coarsest grid is level 2. The
decomposition tool had it right all along, emitting role-based `coarsest_global_volume` and
`coarsest_vector_density` always and the numbered aliases `V3_global`/`nu3` only at four levels,
so the prose was corrected to match the tool: role-based names first, `V3`/`nu3` labelled as the
four-level spellings with the three-level mapping given, and an explicit warning that every
numerical band on those pages was fitted at four levels.

The same pass admitted the **coarse/fine work ratio** the campaign had been screening on,
`(coarsest global volume x (2*nvec_(L-1))^2) / (fine global volume x N_c^2)`, at `mechanism`
tier in `staggered-multigrid/tuning.md`. It is dimensionless and reads as how many full
fine-operator applications one coarsest apply costs, and its mechanism — the coarse operator is
dense in coarse colour, so aggregation cuts sites while raising per-site work, making **depth
rather than block size** the lever — is source-backed. It carries a mandatory proxy caveat: an
uninstrumented `volume x dof^2` count, never calibrated against a profiler, excluding smoother,
transfer, communication and per-level efficiency, and therefore sufficient to order candidates
but never to certify one or to be converted into a time. That caveat is the reason it sits
beside, not instead of, the rule that a cost model cannot promote a candidate.

On 2026-09-02 the last deferred item from the 0.09-fm campaign was admitted, as two rules
rather than one, without changing the Slice 4 next action. **Ordering** went into
`conventions/running.md`: run the contract-governed extractor first and analyse its output,
because a hand pass performed first makes the *uncontracted* reading decisive and produces a
defect class — transcription between adjacent records, aggregation over the wrong subset — that
an executed contract does not. **The periodic audit** became `conventions/repeated-work.md`,
with the checkpoint named in the `Done` and `Tools and routing` sections of all four work-mode
documents, so a work-mode change fires it mechanically rather than by memory.

The design point worth keeping is why it is a checkpoint and not a trigger. Every other routing
obligation attaches to an event; this one cannot, because the set of repeated actions is not
visible when a campaign starts and changes shape as its phase changes. Study or phase closure
and work-mode change are the recurring anchors, chosen because they are exactly when that set
has just shifted. `ARCHITECTURE.md` §7.5d was clarified rather than widened: it governs
authoring time, the new convention governs working practice, and merging them would conflate a
carrying-cost argument with a defect-rate argument.

The Tier-0 standing rule that already preferred a tool to prose now also names the recurring
trigger and points at the leaf, following §7.8's resolution of the same tension: Tier 0
guarantees "every time" and cannot afford the content, the leaf affords the content and needs
a trigger. That cost 129 bytes, leaving the entrypoint at 4866 of 5120 and Tier 0 at 5512 of
6144; `CLAUDE.md` was re-mirrored byte-for-byte, which the frontend preflight checks.

The convention ships with a counterweight, because the rule otherwise manufactures its own
failure mode. The same campaign recorded a wrapper script that had never worked going
undetected for a day, and a verification harness that reported success while modifying nothing
after its negative control was silently dropped in a rewrite. So a new tool is not trusted on a
passing run: it must be perturbed until it fails, a no-op negative test is vacuous, and
"leave it manual, reviewed at the next checkpoint" is a recorded outcome rather than a failure.

Later on 2026-09-02 the first linked-MILC staggered-multigrid stack was admitted, without
changing the Slice 4 next action. It closes the gap this document recorded on 2026-08-20: the
native `mg-staggered` stack established QUDA's own GCR-MG path but not a linked MILC MG
application stack. A new `ks-spectrum-hisq-quda-mg` MILC profile was required first, because a
stack references a profile and the existing `ks-spectrum-hisq-quda` compiles no MG dispatch —
`MULTIGRID` is a `KSCGMULTI` preprocessor define in the Make path, not a `WANT_*` switch, so a
build that sets every `WANT_*` variable correctly still silently takes the CG fallback.

The stack records a deliberate deviation rather than a correction. Its composed QUDA
installation predates the 2026-08-20 all-tests policy and was configured with
`QUDA_BUILD_ALL_TESTS` and `QUDA_INSTALL_ALL_TESTS` `OFF`; every other option matches the
`mg-staggered` profile. Rebuilding to conform would produce a different installation that the
validation does not cover, and — because `ks_spectrum_hisq` bakes `DT_RPATH` rather than
`DT_RUNPATH` with an absolute path to the QUDA it linked against — the executable would have to
be relinked, not redirected by environment. That linkage fact is recorded in the stack notes
because it governs how two QUDA configurations can coexist at all.

Three limits are recorded in `scope_limits` rather than smoothed over: the run loaded stored
near-null and eigenvector sets, so hierarchy setup from scratch is not validated; the tunecache
was warm, so this is not cold-start or benchmark evidence; and the repeatability gate was met
by an operator-accepted determinism observation taken on a different, four-level configuration
rather than by a repeat. No solver timing, iteration count, setup cost, or crossover was
admitted — those remain campaign measurements in the working directory. The recorded build cost
is an instrumented rebuild of the same recipe in a copy of the application directory, narrower
in scope than the sibling `ks-spectrum-hisq-quda` cost because the dependent MILC libraries were
already present; the two figures land within a second of each other while measuring different
work, and the notes say so.

On 2026-09-03 an operator-directed import brought the adjacent 0.09-fm hierarchy campaign's
exportable heuristics in, **without changing the Slice 4 next action**. Twenty-eight of that
campaign's fifty rules are now here; nine more were found already carried, two are partial by
operator decision, one was declined, and ten remain with the campaign awaiting a second
observation. The dedup was the highest-yield part of the exercise: two rules had been
re-derived by the campaign after this handbook already documented them, which is why the
campaign registry now carries an enforced `handbook_status` column.

**Three defects in published leaves were found by the import rather than by review.** A
statement that only `nvec_1` and `nvec_2` select compiled coarse colours is false at three
levels, where `nvec 2` is the coarsest deflation count and must *not* appear in
`QUDA_MULTIGRID_NVEC_LIST` — and the same error appeared twice, in the crosswalk and in the
build requirements. The observable extraction contract keyed its eigenvalue lines to a fixed
`MG level 3` prefix, which silently returns nothing at three levels. And `calibration.md`
asserted a four-spacing corpus including 0.12 fm, where multigrid had never run; the MG
memory fit's declared population repeated the same claim, and neither was guarded by a test.

**Two naming rules were added because the import kept tripping over them.**
[§role-not-index](ARCHITECTURE.md#role-not-index) forbids naming a hierarchy quantity by level index: the
coarsest grid is level 3 at four levels and level 2 at three, so `V3`, `nu3`, `nvec_3` and
`l3_res_max` named a different grid depending on a fact the symbol did not carry. They are
purged in favour of `coarsest_*` role names. The trap worth recording is that the *obvious*
fix is a regression — renaming a quantity does not rescope the band attached to it, so every
band now carries its fitted level count inline and the decomposition tool refuses to evaluate
one off four levels, reporting `evaluated: false` rather than an empty advisory list.
[§reserved-terms](ARCHITECTURE.md#reserved-terms) reserves `configuration` for gauge configurations and
`setup` for a solver setup phase; the parameter set is a `candidate`, and the mode documents'
former "candidate setup" is retired for colliding with the second. Both rules are enforced by
tests, because this document already records that a correctly indexed pointer does not fire at
the moment it applies.

**Two guard tests were failing against reality and were rewritten, not deleted.**
`test_native_mg_validation_is_not_promoted_to_linked_milc` asserted that no stack validated a
linked MILC MG executable — true when written, false once one did — and now asserts the
linked stack's own scope limits instead, which is the overclaim actually available. A second
pinned a claim to comma placement rather than to its content. A third defect class appeared
twice during the work and is worth naming: a negative control that does not perturb anything
proves nothing, and both instances were phrase replacements that silently matched nothing
because the phrase wrapped across a line.

The `test_session_logging.py::test_validator_rejects_missing_declared_logger` failure predates
this work; it was failing at `65652ce` and is unrelated to the import.

On 2026-09-14 the deferred decision that `modes/performance.md` does not exist was closed by its
own stated trigger: a session declared performance mode, orientation reported the mode document
absent, and the work that closes it ran in that session. Two changes landed, in the order
[§developer-obligations](ARCHITECTURE.md#developer-obligations) requires — the authority first,
the tree after.

`ARCHITECTURE.md` gained [§profile-analysis](ARCHITECTURE.md#profile-analysis) and two
locked-decision rows. The question was how to absorb a profile-analysis capability built outside
the handbook as a standalone analyzer with its own model calls, and the answer splits it on what
each half **is**. Deterministic extraction — vendor SQL, string-table joins, concurrency-aware
interval merging, phase segmentation, cross-rank alignment — is code and ships as an offline
tool under [§prefer-a-tool](ARCHITECTURE.md#prefer-a-tool). The interpretation contract is
knowledge and ships as leaves. **The handbook does not wrap a second agent**: a session already
is one, and calling another across a network adds a key, a provider, an egress path and a verdict
the session cannot audit — the same reasoning that rejected a served handbook in
[§deferred-decisions](#deferred-decisions).

Two consequences were recorded because neither follows from the decision alone. The extraction
tool **owns the correct aggregations** rather than merely exposing the database, because an
ad-hoc query returns work where the reader wanted elapsed time and the error reads as plausible;
raw query access stays as a read-only, row-capped escape hatch. And a hypothesis **records the
queries its evidence came from**, because the prose session log deliberately omits tool output —
so in the one mode where the queries *are* the evidence, that record is the only durable trace.

The second change separates **diagnosis from search**. Performance mode produces a ranked,
evidenced hypothesis list; applying a change and remeasuring is adaptive search, which is tuning
by the definition [§decisions-operation](ARCHITECTURE.md#decisions-operation) already locks. A
profile-driven optimisation loop therefore crosses a declared mode boundary instead of becoming
a hybrid mode, and the performance → tuning → benchmarking chain gains its first link.

`modes/performance.md` then landed against the specification the deferred row had written in
advance, and that is the part worth keeping: the row named the required sections and the two
cross-cutting triggers before anyone wrote the file, so the file was checkable against it rather
than reviewed on taste. The `conventions/batch-scripts.md` trigger and the
`conventions/repeated-work.md` automation checkpoint now reach all five work modes rather than
four.

The mode's substantive content is what a **tracer** can and cannot establish. Nsight Systems and
ROCm Systems Profiler record API calls, launches, durations, transfers and annotation ranges;
without deliberately collected counters they do not record achieved bandwidth, cache behaviour,
coalescing, or achieved occupancy. Memory-boundedness, occupancy claims, and the health of an
uninstrumented subsystem are therefore questions for a counter-collecting run, never findings
from a trace. That rule is why the source benchmark suite deleted its bandwidth, compute-bound
and occupancy scenarios rather than keeping them, and it transfers as a mode rule rather than as
a benchmark note.

**Nothing measured was admitted.** Kernel timings, call counts and phase breakdowns from the
source working tree are episode tier and stay there; what crossed is metric definitions,
mechanisms, and the capture-hazard class. The QUDA cold-cache reading of duration spread was
deliberately *routed to* rather than stated in the mode document, because it is a software-scoped
fact and belongs in `software/quda/internals/autotuning.md` under its own approval.

Two stale records were found. The automated-evidence block below reported 227 references, 156
checks and Tier 0 at 5,383 bytes, all of which predate HEAD; it is refreshed below. And
`test_validator_rejects_missing_declared_logger`, recorded above as failing at `65652ce`, **passes
at HEAD** — the failure no longer reproduces.

A gap was found and then closed. The validator's reference check resolved only links carrying an
`#anchor`, because `CROSS_LINK_RE` requires both a `#` and a `.md` suffix — so a plain
`](../conventions/foo.md)` link was checked nowhere, as was every link to a schema or a tool.
The existence check already sat in that loop; it simply never saw those links. A
`RELATIVE_LINK_RE` pass now resolves the target of every relative link in every Markdown file,
the long documents included, whose path-style links to leaves that loop had skipped. The
reported count went from 274 to 571.

**It found a committed broken link on its first run**: `staggered-memory.md` pointed at
`../staggered-multigrid.md`, one directory above the file that exists. It had shipped, and a
reader following it got nothing. That is the same defect class as the 2026-09-03 amendment,
which widened this check's *scope* to the task-time surfaces but not its *pattern* — a guard
can be correctly scoped and still blind. Two tests pin the fix: one plants an anchorless broken
link and requires the validator to reject it, and one asserts the reference count stays above
400, because a pass that silently matches nothing is the failure mode this session hit twice
while writing negative controls.

On 2026-09-15 a QUDA performance session on an operator-supplied Blackwell capture provoked
three tooling defects, all repaired without changing the Slice 4 next action. Each was found by
the analysis failing rather than by review, and each had shipped.

**First, the `query` escape hatch advertised two properties it did not have, and named the wrong
hazard.** `ARCHITECTURE.md` §profile-analysis said "read-only, row-capped and interruptible,
because an uncapped scan of a multi-gigabyte profile is the ordinary accident". Measured, a
single scan of a 5,066,637-row event table costs **0.23 s** — scans were never the accident. A
**nested loop** is: no profiler export carries an index on any event table, so a correlated
subquery re-scans the inner table once per outer row. A session query whose CTE SQLite chose to
inline asked for 4.75M x 5.07M row visits to re-derive a 260-row constant; it returned one row,
so the cap bounded nothing, and `cmd_query` passed no `stop_event`, so "interruptible" named a
parameter no caller supplied. It cost 26 minutes and produced nothing. The repair is ordered by
what the failure showed: **planning is free**, so `EXPLAIN QUERY PLAN` runs first and the shape
is refused with the rewrite named, in 0.42 s on the capture that provoked it; `--max-seconds`
(default 120 s) is the backstop for what the plan check cannot size; and the prose in
`ARCHITECTURE.md` and `playbooks/analyze-profile.md` now names the nested loop rather than the
scan. **The guard's own control caught a false positive in it**: a scan under a `MATERIALIZE`
runs once however many correlated steps enclose it, so without stopping the ancestor walk there
the guard refused the very rewrite its error message recommends.

**Second, `cross-rank` computed the diagnostic and discarded it.** On the four-rank capture it
derived "cost at k=5 is 15.8% above optimal k=7 (threshold: 15%)" and reported only "Phase count
differs across ranks", because the failure payload omitted `consensus_note`. The second is a
consequence of the first and reads as a tool limitation rather than as a 0.8-point miss that
`--max-phases` would settle, so the session spent 211 s to be told nothing and then hand-rolled
a four-rank comparison it did not need. The payload now carries `consensus_note` and
`selected_k_by_rank`. **A straggler fixture cannot exercise this path** — stretching kernels
scales a rank's cost curve without changing its shape, so the ranks still agree on k; the new
fixture adds distinct late structure to one rank, which moves its elbow from 4 to 7.

**Third, the per-direction `transfer-overlap` rows invited an addition that is wrong, and
`--table` hid the fix.** Directions run concurrently, so summing `exposed_s` returns work: on the
capture it summed to 66.44 s where the merged union was 48.48 s, a 37% overstatement that reads
as plausible. `conventions/profile-metrics.md` forbade summing *within* a direction and said
nothing about *across* them. The extraction now emits `union`, carrying
`directions_sum_exposed_s` beside `exposed_s` so the gap is visible rather than merely avoided —
and `_render_table` silently dropped every nested object, so the new section was absent from the
output a session actually reads. **A renderer that hides a field is the same defect as a tool
that never computed it**, and the first perturbation written against it was a no-op that
`repeated-work.md` warns about: disabling the dict branch let the value fall through to the
scalar branch and every assertion still passed.

Sixteen controls landed across `tests/test_gpu_profile_query_guard.py` and the two existing
gpu-profile test files; each of the five fixes was reverted in turn and confirmed to break its
control, and the suite stands at 96 tests with no skips.

One knowledge leaf was admitted, `software/quda/internals/managed-memory.md`: QUDA reaches
managed memory by two independent routes and `is_prefetch_enabled()` reads only one of them, so
memory obtained through the MILC-facing `qudaAllocateManaged` entry point can never be
prefetched unless the application also converts every QUDA device allocation to managed. It is
source-derived at `b6998853`, present in both the CUDA and HIP targets, and carries the profile
signature that identifies it — a device-to-device copy far below device bandwidth with
unified-memory migration events inside its interval. `software/quda/profiling.md` points at it
from the symptom. **The measured seconds stay in the working directory**: the leaf records the
mechanism and no figure from the capture.

**Two items came due and were again paid by hand, and neither is now owed differently.**
Launch-geometry extraction for the tunecache-warmth gate was owed "on the next QUDA performance
session"; this was that session, and warmth was established instead from the run-log pair and
the tunecache mtime, which the gate accepts but which is not what was owed. The parallel rank
loader remains deliberately excluded as ergonomics, with one datum added: the serial loader cost
187.4 s across four ranks at ~47 s each, and on this capture the whole of it was spent before a
refusal. That is a worse trade than recorded, not a defect, and reversing the decision is the
operator's call.

**A fourth defect was reported in that session and was not one, which is worth recording
because the correction is the reusable part.** `tools/extract-milc-timings.py` does not exist,
and four documents name it; the session called all four wrong. Only one is. `ARCHITECTURE.md`
§3 opens by declaring itself "the target completed-bootstrap layout, not an inventory of files
currently present", and `ROADMAP.md`'s Slice 4 scope list and its untraced-control rationale
both name the tool as something Slice 4 builds. The single false claim was the word **already**
in the NEXT ACTION block, which turned a deliverable into an existing asset and made the Slice 6
to Slice 4 reassignment read as costless; it is corrected above. An audit of all 67 files named
in §3 found nine absent and four skill directories absent, **every one of them a legitimate
future addition** — which is why no validator check was added: a guard firing nine times on
correct content is the noisy guard [§prefer-a-tool](ARCHITECTURE.md#prefer-a-tool)'s
counterweight warns against.

Later on 2026-09-15 the launch-geometry item was delivered, and **both technical claims in the
sentence that scoped it were wrong** — which is the second time in one session that an owed item
was described inaccurately by this document.

It said `KernelRow` carries only `total_threads`, "the six extents being collapsed in `nsys.py`'s
SQL and **absent from rocpd entirely**". The first half was right. The second was not:
`rocpd_kernel_dispatch` declares `workgroup_size_{x,y,z}` and `grid_size_{x,y,z}` `NOT NULL`, and
`rocpd.py` simply never read them. So the `available: False` path is not the rocpd path it was
written to be — rocpd supplies the geometry — and what rocpd actually needed was a
**normalisation**: it records the grid in *work-items* where CUDA records it in blocks, so the
same launch reads 110592 or 864 depending on which backend you ask. Mapping it across raw would
have overstated every extent by the workgroup size, and the resulting numbers are large and
entirely plausible. `available: False` is retained for its real case, an nsys kernel table
without the extent columns, and is what distinguishes a capture that cannot show geometry from
one whose geometry was uniform.

**The reading went wrong twice before it went right, both times caught by running it against a
capture whose warmth was already established by other means.** Version one flagged any kernel
whose `block.x` varied; `advanceBlockDim` steps block.x, so that looked sound, and it reported
25 of 153 kernels of a known-warm capture as swept. Inverting `grid.x = ceil(minThreads/block.x)`
bounds a tune key's problem size from one launch, and grouping on that showed the multi-blas
rows were five *different* vector counts rather than one kernel being swept. Version two grouped
correctly and still flagged 21, because it ignored launch counts: a tuning candidate runs once to
warm up plus `candidate_iter()` timed launches, so a sweep is many geometries with a handful of
launches each, and two geometries with 72 and 24 launches are two call sites. The shipped version
reports `max_block_x_at_one_problem_size` and `min_launches_per_geometry` and **renders no
verdict at all**, because a tune key also carries an `aux` string — policy, carve-out, vector
count — that no kernel name records, so two keys differing only there cannot be told apart in a
profile. The gate remains the session's to apply against the tunecache; what was owed and is now
delivered is the extraction.

Fifteen controls landed in `tests/test_gpu_profile_launch_geometry.py`, including the
vendor-convention one that fails if rocpd's work-item grid is mapped across as workgroups, and
the problem-size grouping perturbed in three directions. Each was reverted in turn and confirmed
to break; the first perturbation written against the grouping was a no-op that collapsed the y/z
bucket while leaving the x clustering to do the work, and a control for a differing z extent was
added because a real capture had one.

The closing automation checkpoint for that session, under
[`conventions/repeated-work.md`](conventions/repeated-work.md), surfaced two candidates and
records a third as already owed.

**A perturbation runner is owed rather than optional.** Confirming that each fix's control
actually fails when the fix is reverted was done by hand across two batches and eleven
reversions, and its failure mode is silent: a vacuous perturbation reports `OK`, which is
indistinguishable from a guard that works. **Two of the eleven were vacuous on the first
attempt** — one disabled a renderer's dict branch and let the value fall through to the scalar
branch below it, and one collapsed a grouping's y/z bucket while the x clustering it was meant
to test still did the work. Both were caught by reading the output rather than by anything that
would catch them next time. A tool taking (fix anchor, replacement, named test) triples and
asserting each replacement breaks its own test is the shape; `repeated-work.md`'s own rule that
a harness which cannot fail is the same defect as a guard that cannot fire is the reason it is
owed.

**Withdrawn 2026-09-16: the tool was already in the tree when this was written.** The shape
named above is a description of `WindowBreakdownControls.perturb`, committed in `c327813` some
two and a half hours before this paragraph landed in `079ff6d`, and copied into two more test
files the same night. This paragraph counted eleven hand reversions and none of the helpers
already performing them. The in-test form is also
better than the runner it asked for — a standalone runner checks once, at authoring time, while
a control carrying its own perturbation re-checks on every suite run, which is the only thing
that would have caught a control going inert *later*. See the ninth-session entry.

**A change-proposal harness qualifies**: overlay a scratch tree, regenerate the indices, run the
validator and the suite, emit a diffstat and a privacy sweep. Performed three times in the
session, fixed at every step, and two of those steps fail quietly — an index left unregenerated
passes the eye, and a skipped privacy sweep produces no output either way.

**Deliberately left manual**: resolving a kernel's template arguments against the revision that
built the binary, which needs the decomposition cross-check and therefore judgement at each step.
**Already owed elsewhere**: MILC run-log timing extraction, which is Slice 4's
`tools/extract-milc-timings.py`.

<a id="build-and-validation-episodes"></a>
## Build and validation episodes

Slice 0 was committed and published at `1352ba5`. Slice 0b was committed and published at
`b06c7d1` on 2026-08-15, and the zero-argument startup repair was committed and published
at `fa9001a`. Slice 1 began with the Perlmutter machine profile, operational notes, machine
detector, and focused tests committed and published at `b116b8f` on 2026-08-15.

On 2026-08-18 Slice 4 began by defining tuning and benchmarking as consecutive rather than
hybrid modes: tuning adaptively selects a candidate, and benchmarking confirms a frozen
candidate and workload. MILC application guides now keep `ks_spectrum`, `ks_measure`,
`ks_imp_rhmc`, and `wilson_flow` input/output and timing semantics out of the software-independent
modes. The `ks_spectrum` guide incorporates screened operational lessons; `ks_measure` and
`ks_imp_rhmc` begin with source-backed structure and retain explicit production-benchmark
coverage gaps. MILC timing instrumentation is required for tuning and benchmarking builds and
normally remains enabled.

On 2026-08-19 the `wilson_flow` guide was reconciled with the implementation now present in
upstream MILC `develop`, replacing its former dependency on a personal `quda_gauge_flow` branch.
A fresh DeltaAI build established a `wilson-flow-quda` MILC profile composed with the existing
QUDA `milc-cg` profile. The first GNU/OpenMP link exposed command-line `LDFLAGS` precedence:
`LDFLAGS=-g` suppressed the Makefile's OpenMP additions, while explicitly retaining
`-fopenmp -lgomp` produced both Luescher and BBB executables. An operator-submitted four-rank,
four-GPU smoke test then reloaded a SciDAC gauge field through QIO and completed two BBB Wilson-
flow steps through QUDA at the intended endpoint. It used `forget`, a fresh tunecache, and one
node; saved/continued fields, CPU/QUDA numerical equivalence, Symanzik flow, multi-node behavior,
and production performance remain outside the validated scope.

Also on 2026-08-18, the shared measurement convention defined one observed workflow-cost ledger
per run and a separate production projection, with explicit timer boundaries, accounting roles,
recurrence scopes, resource cost, and residual rules. The MILC timing guide now treats
`exit - start` as a whole-application cross-check between scheduler elapsed time and
application input-set totals.

The same Slice 4 convention now requires a predeclared expected-artifact manifest, isolated
run-owned outputs, exact missing and unexpected set comparison, and separate structural,
numerical, and scientific validity. The `ks_spectrum` guide specializes the rule for inline and
FNAL correlator output, repeated destinations, grouped meson records, append-only writers, and
writer-error fallback.

The shared running convention is now seeded with compact outcome reconciliation. It combines
scheduler, runtime, application, artifact, and correctness evidence; assigns one of five broad
dispositions; separates disposition from causal attribution; and keeps every allocation-
consuming run in the cost ledger while admitting only accepted runs to confirmatory performance
statistics. Scheduler placement, capture, and budget-ledger portions remain Slice 4 work.

Three user-facing contracts remain intentional future additions rather than current handbook
capabilities. Slice 4 will add the append-only submission-budget-ledger format and the shared
prediction schema and capture workflow. Slice 6 will add the profile-analysis playbook and the
offline extraction tool. Until those files land, their absence does not relax the submission
ceiling or ledger safeguards. `modes/performance.md` landed on 2026-09-14, so startup no longer
reports performance mode as lacking a mode document; the mode's own limitation paragraph states
which contracts are still outstanding.

Also on 2026-08-19, the public-source foundation of Slice 5 was pulled forward without changing
the current Slice 4 next action. The MILC HISQ catalog records the 24 isospin-symmetric ensembles
documented in arXiv:1712.09262, source-attested suffix-free ensemble names, mass-independent
`p4s` spacings, and published pion characteristics. Operator-selected physical-mass defaults
resolve unqualified spacing references; stream suffixes remain subordinate to ensemble identity,
and the 0.03 fm group remains explicitly without a physical-mass default.

Later on 2026-08-19, the operator approved making the staged QUDA solver import the current next
action while Slice 4 remains unfinished. Three source-backed overview atoms now distinguish the
actual MILC-facing implementations: parity-normal-equation native CG, the same native CG with an
attached eigensolver deflation space, and a full-system outer GCR solve with a multigrid
preconditioner. They record operator contracts, setup and reuse state, build gates, cost
components, suitability and disqualifiers, dominant memory objects, runtime confirmation, and
exact-current limitations. No private-corpus timings, crossovers, fitted memory constants, run
paths, or ensemble-specific optima were admitted. The later capability audit keeps compiled
features distinct from the behavior each stack actually exercised.

On 2026-08-20 the operator locked complete test builds as the handbook default. A QUDA
multigrid build had explicitly overridden QUDA's upstream all-tests defaults to `OFF`, so a
required validation executable was absent after three allocation-limited build attempts. The
shared build playbook now requires an explicit operator instruction before reducing the compiled
test set, while allowing the executed validation subset to remain focused. The QUDA profile and
reproduction commands now keep `QUDA_BUILD_ALL_TESTS` and `QUDA_INSTALL_ALL_TESTS` enabled, and a
regression test enforces the policy. Existing QUDA stack cost records remain historical: their
scope now states that the measured builds predated this policy and compiled focused tests
separately.

Later on 2026-08-20, the operator-submitted Perlmutter run established the first
`mg-staggered` stack. QUDA
`b6998853f6b605e22d67ea2ddfa3cab0d752679a` on `develop` used CUDA 13.2,
`sm_80`, staggered operators, GCR-MG, the MILC and QDP interfaces, QMP, and QIO.
The install completed across three resumable one-hour `gpu-a100-40` allocation attempts;
the final build command took 40m08.88s. Because the historical cache excluded the complete
test suite, `staggered_invert_test` was built separately; the current reproduction profile
keeps all tests enabled, and the historical cost is not an all-tests estimate. A four-rank
native QUDA run completed an optimized-KD-to-aggregation hierarchy on a
`16 x 16 x 16 x 32` synthetic unit-gauge asqtad system. MG setup took 273.019s, the
outer GCR solve took 18 iterations and 3.74901s, and QUDA and host checks agreed on an
L2 relative residual of `7.260597e-07` against a `1e-6` request. The fresh-tunecache
run validates only this native hierarchy on the 40 GB A100 node type; it is neither a
linked MILC validation nor benchmark evidence.

The subsequent Stage-2 audit records deflated CG as a compiled capability of both QUDA
profiles. At the observed MILC revision, `WANT_FN_CG_GPU` forces `WANT_EIG_GPU`, so the
composed `ks-spectrum-hisq-quda` profile also compiles native-CG deflation. All nine
eigensolver-enabled stacks now bound that broader profile claim: four native QUDA CG stacks
and four linked MILC stacks exercised plain CG only, while the included `mg-staggered` stack
exercised GCR-MG only. No current stack validates a deflated solve. The native MG stack closes
the earlier source-only gap for its exact Perlmutter test path, but it does not establish a
linked MILC MG application stack.

Stage 3 adds a cross-solver selection leaf and a solver-tuning playbook. They distinguish
linked-application, native-harness-only, and compiled-only evidence; gate mathematical
compatibility, feasibility, correctness, and runtime proof before performance; and evaluate
`C_s(N) = I_s + N R_s` only over the legal compatible-reuse scope. Setup-dominated, mixed,
and throughput-dominated regimes come from measured workload crossovers rather than fixed
corpus thresholds. The import admits no private timing, crossover, fitted-memory, run-path,
ensemble-optimum, or campaign-forensics value.

Stage 4 adds a shared staggered-memory leaf and two deterministic command-line tools while
preserving the evidence boundary in their interfaces. Source-exact modes reproduce current
native field allocation and QUDA transfer block adjustment. Separately labelled corpus
modes admit the Perlmutter A100 plain-CG, retained-deflation, communication-pool,
page-locked-host, and four-level MG high-water calibrations. Agent-loaded text carries
only short scope caveats; detailed fit populations, errors, support sets, and historical
changes live beside the constants in the Python calculator. Its public path targets
current QUDA only. The MG estimate remains a maximum over allocation phases, and capacity
output is advisory rather than a guaranteed fit.

The same calculator exposes two- and three-level hierarchies, MG precision, and the fitted
workspace/copy controls as explicitly unvalidated what-if modes. These modes emit loud
warnings and never inherit the four-level error statistics. Its preferred global-geometry
path derives local dimensions and partitioning, applies QUDA block adjustment, and passes
the effective hierarchy directly to the model. `mg-search` exhaustively enumerates every
rank-grid factorization below an exclusive node bound and classifies each source-valid
decomposition against a named machine advisory; it does not select only one cube-like
layout.

The decomposition tool keeps source errors independent from an opt-in empirical screen.
That screen reports the provisional `V3 >= 10000` and coarsest-cell aspect `<= 1.5`
heuristics mined from four ensembles; it cannot turn either threshold into a QUDA legality
rule. The source audit also corrects the deeper aggregate-space bound: current MILC's
coarse `ColorSpinorField` has `Ncolor = nvec_1` and `Nspin = 2`, so the next transfer
bounds `nvec_2` by `nvec_1*b2`, not by the coarse-gauge color `2*nvec_1`. No existing
corpus configuration is close to that bound. Raw run paths, job identifiers, accounts,
and allocation data remain outside the public repository.

Stage 5 admits the operator-approved dimensionless hierarchy and eigensolver-quality
class as a public calibration manifest plus four staggered-MG action leaves. They keep
source constraints separate from a named Perlmutter A100 retrospective calibration;
define `nu3 = nvec_3/V3`; publish the
coarse-spectrum fit only with its population, error, mass/`nu3` envelope, and `nvec_2`
confound; and make setup-cap ratio, filter margin, worst-vector residual, and asymmetric
TRLM restart behavior the diagnostic feedback. The tuning leaf orders source, memory,
setup, eigensolver, workload, and correctness gates. A deflation schedule is derived
from matched setup and recurring measurements and stored as `nu3(m)`, never copied as a
bare-mass table.

A cold-reader review then made the import independently usable without the source
corpus: it added the advisory-specific calibration populations and literal mass
convention, the hierarchy/index/tool crosswalk, raw-log observable extraction rules,
explicit build-capability status, defined MMA, working-directory-independent commands,
and unambiguous memory evidence and headroom labels.

The same stage admits the matched MRHS validation class. A narrow `mrhs-cg-delta`
command implements the current unsplit double/half MATPC/direct-PC CG device increment
from active batch width and labels its three-cell validation scope. The memory leaf also
records a source-derived four-level MG marginal field slope and the historical width-2
to width-3 validation, while an unexplained width-activation term deliberately blocks an
absolute MRHS-MG calculator. Numerical solver timing and crossover values remain outside
the public handbook; only their target-workload measurement procedure is admitted.

The exact Stage 5 change was published as
`d8af6bb8d4e1f227b47aaa923c93edda76f4c803`. Solver-import Stage 6, split-grid deflated
CG, is indefinitely deferred while its execution path remains in development, testing,
and tuning. No composed-strategy guidance is admitted until implementation and validation
evidence exist.

On 2026-08-15 the operator explicitly pulled the session-logging adapter forward from
Slice 7 as Slice 0c. It adds a shared startup check and non-blocking offer, frontend-specific
Claude and Codex loggers, an offer-only user-config installer, manifest validation, and
focused tests. The remaining Slice-7 enforcement and capture mechanisms stay deferred.

Also on 2026-08-15, a hands-on Perlmutter build established the first QUDA stack. QUDA
`7733f60bb744204576f82574ece8d8bd454fbcfd` on `develop` was configured for CUDA 12.9,
`sm_80`, staggered CG, the MILC and QDP interfaces, QMP, and QIO, with multigrid disabled.
The final login-node rebuild used eight-way parallelism and completed in 9m14.68s. An
operator-submitted four-GPU run on `gpu-a100-40` passed staggered dslash comparison,
double-precision CG residual verification, and double- and single-precision QIO write/read
tests. This validates QUDA's native tests with the MILC interface compiled; it does not yet
validate a linked MILC executable.

On 2026-08-17 the second QUDA stack was built and run on Frontier. QUDA
`7733f60bb744204576f82574ece8d8bd454fbcfd` on `develop` used ROCm 7.1.1, HIP 7.1.52802,
`gfx90a`, Cray MPICH 9.1.0, and the same `milc-cg` profile. Its clean four-way login-node
build and install completed in 14m10.22s. An operator-submitted eight-rank run on
`gpu-mi250x` passed staggered dslash comparison, double-precision CG true-residual
verification, and double- and single-precision QIO write/read checks. The run used a fresh
tunecache and `QUDA_ENABLE_P2P=0`; it is correctness rather than benchmark evidence, and no
linked MILC executable was run. The first submission also exposed a workflow defect:
Slurm inherited the handbook submission directory. The reproduction notes now pin both
`--chdir` and `--output` to the working project so scheduler output cannot land in the
handbook merely because the operator submitted from there.

Also on 2026-08-17, the Frontier half of Slice 3 built and ran the first composed MILC
application stack. MILC `6b9b8a06eec5746187bbfd197eac2629ab8d8e72` on `develop` built
`ks_spectrum_hisq` against the validated QUDA `milc-cg` installation in a fresh disposable
checkout. The single-job login-node build completed in 25.97s. An operator-submitted
eight-rank run on one `gpu-mi250x` node completed its application payload, constructed HISQ
links through QUDA, and produced the expected correlator structure. All 24 QUDA CG solves
reported convergence and their maximum true residual remained below the requested
`1e-8`. The outer wrapper then false-failed because it required positive MILC `total_iters`;
at this MILC commit that local counter is returned without being incremented even though
QUDA reports the real iterations. The stack therefore records the application payload and
wrapper outcomes separately and accepts the numerical run. QIO was linked but not exercised
by the warm-gauge application sample, P2P remained disabled, and the fresh tunecache makes
the run correctness rather than benchmark evidence. Slice 3 remains in progress until the
corresponding Perlmutter MILC stack is built and validated.

Later on 2026-08-17, the Perlmutter half of Slice 3 built and ran the corresponding MILC
application stack. A full-history MILC checkout at
`6b9b8a06eec5746187bbfd197eac2629ab8d8e72` on `develop` built `ks_spectrum_hisq`
against the validated Perlmutter QUDA `milc-cg` installation. The fresh single-job
login-node build completed in 41.16s. An operator-submitted four-rank run on one
`gpu-a100-40` node completed its application payload, exercised P2P, constructed HISQ
links through QUDA, and produced the expected correlator structure. All 24 QUDA CG solves
reported convergence and their maximum true residual remained below the requested `1e-8`.
The outer harness then false-failed because its HISQ marker pattern omitted punctuation and
intervening fields present in the literal output; payload and wrapper outcomes are recorded
separately. QIO was linked but not exercised by the warm-gauge sample, and the fresh
tunecache makes the run correctness rather than benchmark evidence.

Also on 2026-08-17, DeltaAI became the first post-slice machine onboarded under the
Slice 2 schema. Its documentation-backed profile records the four-way NVIDIA GH200 node,
shared-node accounting, Slurm partitions, storage choices, Cray build environment, and
public login aliases. Detection recognizes the DeltaAI login nodes without conflating
them with Delta.

Later on 2026-08-17, the first DeltaAI software stack was built and run. QUDA
`b6998853f6b605e22d67ea2ddfa3cab0d752679a` on `develop` used CUDA 12.9.41, `sm_90`,
Cray MPICH 9.0.1, and the `milc-cg` profile. Its clean eight-way login-node build and
install completed in 7m50.59s. An operator-submitted four-rank run on one `gpu-gh200` node
in `ghx4-interactive` passed staggered dslash comparison, double-precision CG L2-residual
verification, and double- and single-precision QIO write/read checks. The run populated a
fresh tunecache and emitted a tuning-candidate regression warning, so it is correctness
rather than benchmark evidence. The MILC interface was compiled, but no MILC executable
was linked or run.

The same developer session advanced the machine schema to version 2 and made documented
`sizing.installed_nodes` mandatory for every node type. Perlmutter now distinguishes its
CPU, 40 GB A100, and 80 GB A100 inventories; Frontier and DeltaAI record their respective
accelerator-node inventories. These values are upper-bound planning context, not live
scheduler capacity.

On 2026-08-21 a cold-start routing audit aligned the shared playbook with the existing
architecture contract. Startup now invokes `tools/detect-machine.sh` directly, opens no
machine profile or stack when detection returns `unknown`, waits for the declared work mode
before loading Tier-1 context, and restricts known-machine resolution to the one matching
profile and that machine's stack candidates. Full `ARCHITECTURE.md` and `ROADMAP.md` loading
in developer mode remains intentional even when no immediate edit is planned.

Later on 2026-08-21, a live user-mode tuning session exposed an intake-scope defect: a
repository privacy screen was mistakenly applied to ordinary working-directory planning.
User mode retains its unique-file `inbox/` capability, while both user- and developer-mode
guidance now screen only the exact material proposed for the handbook. Startup classifies
pending intake structurally without treating that classification as clearance, and Tier-0
routing plus a focused regression protect working-project evidence from handbook screening.

On 2026-08-22, a live Codex tuning session exposed a task-time routing defect:
orientation loaded Tier 1, but a later solver-specific campaign summary and an explanation
of coarsest-grid deflator density did not trigger the indexed staggered-multigrid Tier-2
leaves until operator correction. Tier 0 now requires a routing checkpoint before substantive
LQCD analysis or action, tuning mode invokes the solver-tuning playbook for solver-specific
analysis, and that playbook maps task signals to the smallest relevant leaves without making
skill installation a prerequisite.

On 2026-08-28 a Perlmutter developer session found that the mandatory pre-commit validator
could not run at all. `tools/select-python` scans `PATH` only, and the sole candidate there,
the distribution `python3.11`, carries PyYAML but not `jsonschema`; the unversioned `python3`
is 3.6.15. Session logging was unaffected because its requirements are PyYAML plus stdlib
`tomllib`, so the defect was invisible until the validator was invoked. The no-module rule
turned out to be scoped to output integrity for the JSON-parsed session-logging checker
rather than to interpreter selection generally, so `run-validator` now passes
`--allow-module-load` and the dispatcher discovers module-provided interpreters from the
module system, in its existing version-preference order, probing each with the caller's own
requirements. No module name enters the tool. With the dispatcher's existing NERSC PyMon
suppression the preferred `python/3.11-24.1.0` probes cleanly and is selected, and the
validator returns identical results under 3.11, 3.12, and 3.14. Rejected candidates are now
reported with the specific reason rather than discarded, because a silent scan cannot
distinguish a missing package from a too-old interpreter.

Also on 2026-08-28, the scheduler submission surface was admitted as a per-type record
rather than a per-machine one. Preparing the machine-profile edit showed that all three
profiled machines are Slurm and their `scheduler:` blocks were byte-identical, so writing
the directive prefix, option names, and job-id variables into each profile would have
restated three dozen values that cannot differ by site. `conventions/scheduler-surfaces.yaml`
now holds one entry per scheduler type, bound to `schemas/scheduler-surface.schema.json`;
machine profiles name their `type` and carry only site-specific fields. Option and variable
names were verified against the installed Slurm manual pages. Perlmutter records
`node_local_tmp_variable: null` from a live check; Frontier and DeltaAI leave it unrecorded
because neither was available to verify, and an unrecorded field obliges a consumer to ask
rather than assume. No machine schema bump was needed: the profiles lost restated fields and
gained only an optional one.

Also on 2026-08-28, `conventions/batch-scripts.md` admitted the operator's batch-script
safety policy, adapted to the handbook's constraints. It is frontend-agnostic, takes every
directive and variable name from the scheduler-type surface record rather than naming a
scheduler, and names no site filesystem variable: a script may reference only what a machine
profile declares. The prohibited-operation list is explicitly non-exhaustive and now includes
truncating redirection, because an agent reading a long specific list infers that absence
means permission; the case that decides the rest is whether the write lands under a named
approved root. The append-only invariant is scoped to inputs and shared data so that it does
not forbid the run-owned tunecache the warm-state contract requires. The leaf also carries the
four pre-writing resolutions, the never-inferred account rule, the ban on nested submission,
and an ordered review gate that puts the irreversible checks first. Tier 0 gains a pointer and
the account rule folded into the existing ceiling safeguard rather than a new bullet.

Also on 2026-08-28, `tools/check-batch-script.py` mechanised the decidable half of the
batch-script convention. It reads directive and option names from the scheduler-type surface
record rather than carrying scheduler knowledge, treats nested submission and destructive
operations as errors, treats missing hardening and unpinned directives as warnings, and
enumerates truncating redirections for the reviewer instead of guessing which are unsafe. It
never prints an account value. Calibration against the working project's two real batch
scripts and its validation driver produced no false errors, and exposed a gap in the surface
record: both scripts declare their account with the short form, so the record now carries
short aliases alongside the long options. The tool is advisory, and its status line names the
approved-root, invoked-program, and intent checks it does not perform.

Two defects surfaced during the batch-script work. `6c8e9f9` split
`select-python` out of the session-logging runner without updating that runner's tests, so
three checks were red for two commits before a bisect found them; the fix landed in
`ee8517d`, and the lesson is that a tool change must run its own tests, not only the
validator. Separately, `.gitignore` covered `session_*.log` but nothing under `.claude/`, so a
developer-mode session whose frontend mounts configuration paths into this repository tripped
its own clean-tree gate and broke eleven tests that copy the tree. Both halves were fixed
on 2026-08-28: the gate half by ignoring the frontend tooling paths, and the copying tests
by routing through `tests/support.py`, since `.gitignore` has no effect on
`shutil.copytree`. That helper repeats the same declaration in executable form and keeps
the handbook-owned `skills/` directories the validator needs.

Latest automated evidence:

- `tools/run-validator`: twenty-nine schema objects valid, fifty-three provenance records
  complete, four generated indices current, sixteen pre-existing P2 advisories, two frontend
  adapters and six session-logging assets valid, 571 references resolved, no
  deny-list match, and Tier 0 at 5,759/6,144 bytes;
- `python3 -m unittest discover -s tests -v`: all 171 checks pass, including detector-first
  bounded startup routing, task-time solver routing, the bounded native staggered-MG stack,
  the batch-script checker and its dispatcher runner, and focused solver-import,
  memory/decomposition, and cold-reader interface regressions;
- `bash -n` over the two launchers, the Codex skill installer, the machine detector, the
  Claude session logger, `select-python`, and all three dispatcher runners; Python compilation
  of the validator, indexer, and batch-script checker;
  `python3 tools/sync-agent-entrypoints.py --check`, `tools/build-index.py --check`, and
  `git diff --check` complete cleanly.

The validator is now invoked through `tools/run-validator` rather than a bare `python3`,
because on a module-based system no interpreter on `PATH` carries `jsonschema`; the runner
discovers one. One caveat on the suite: the 2026-09-14 counts were observed on a workstation
under Python 3.13.9 on `PATH`, which needed no module; earlier counts were taken under 3.11,
3.12 and 3.14 modules with identical results. The eleven errors that used to appear
inside a working tree where an agent frontend has mounted placeholders over `.mcp.json` or
`.claude/` paths were fixed on 2026-08-28.

Accepted on 2026-08-15 by operator report: the Claude launcher in user mode, the Claude
launcher in developer mode, Claude invoked without the launcher, the Codex launcher in user
mode, the Codex launcher in developer mode, and the Codex user skill invoked without the
launcher/bootstrap all behaved as their acceptance cases require.

The first Claude user-mode attempt on 2026-08-15 opened an idle prompt because the launcher
loaded passive instructions but supplied no initial turn. Both launchers now inject the same
manifest-declared startup prompt only when called with zero arguments. The rerun and both
other Claude cases were accepted.

The first Codex launcher user-mode attempt on 2026-08-15 stopped before startup because the
launcher passed `--add-dir`, which Codex treats as a request for another writable root and
the effective permissions rejected. The Codex adapter now relies only on its additive
absolute-path instruction pointer and does not widen or override the caller's permissions.
The repaired launcher rerun and both other Codex cases were accepted on 2026-08-15.

A later Perlmutter Codex startup found that `tools/check-session-logging.py` was invoked by
the system `python3` (3.6.15), which cannot parse its future-annotations import. A Python
3.11 module runs the validator and focused Slice 1 tests, but loading that environment also
injects MUNGE diagnostics into several session-logging subprocess outputs. The shared
interpreter dispatcher prefers a compatible versioned command without loading a module,
and the Codex installer pins the selected executable. A later full-suite rerun exposed a
second edge: NERSC PyMon samples nondeterministically at interpreter exit, so a clean probe
could still be followed by MUNGE text appended to checker JSON. The dispatcher now disables
that monitor for its child process before both probe and execution; a forced-monitoring
regression covers the contract.

On 2026-08-17 the operator reported both remaining Claude cold-session cases accepted:
the logger-absent case, in which orientation offers installation without blocking or
adding a second mandatory question, and the install-accepted case, in which existing
settings survive and the next turn creates and updates a mode-`0600` log. Slice 0c is
accepted; its full cold-session matrix has now passed on both frontends. The
slice-boundary reread found routing unambiguous and Tier 0 unchanged at 2,908/6,144
bytes.

On 2026-08-17, a cold Perlmutter Codex startup exercised Slice 0c's current-logger path
through the interpreter dispatcher. Orientation reported the configuration as current
without offering reinstallation, and the trusted Stop hook produced a launch-directory
log at mode `0600`. Only metadata was inspected; the protected session log was not read.
This accepts the current-logger matrix case, not the four absent/install cases.

Also on 2026-08-17, the operator reported that the first cold Frontier Codex session began
with the logger absent. Orientation offered installation without blocking or adding a
second mandatory question, and the operator accepted the offer. This accepts the Codex
logger-absent matrix case. Later that day, the operator reported the separate Codex
install-accepted case accepted and verified: existing hooks survived, the exact Stop hook
was reviewed and trusted through `/hooks`, and subsequent turns created and updated a
mode-`0600` log. The agent did not read the protected session log.

The same cold Codex developer-mode session reproduced the recorded Slice 1 stack without
operator re-teaching. A full-history checkout detached at the tested QUDA commit configured
and installed the recorded `milc-cg` profile with eight-way parallelism in 9m34.91s, then
built the three focused validation executables. An operator-submitted four-rank, four-GPU
run on `gpu-a100-40` completed successfully: all ranks saw all four 40 GB A100 devices,
the dslash and true-residual CG checks reproduced the stack results, and double- and
single-precision QIO returned status 0. The fresh tunecache makes this validation rather
than benchmark evidence. Slice 1 is accepted; linked MILC execution remains outside its
demonstrated scope. The slice-boundary reread found routing unchanged and Tier 0 within
its declared budget.

A cold Perlmutter Codex developer-mode session completed the recorded Slice 3 work without
operator re-teaching. It cloned the recorded MILC default branch with full history, found
the tip identical to the Frontier-tested commit, composed the `ks-spectrum-hisq-quda`
profile with the validated local QUDA stack, and built the application in a disposable
checkout. An operator-submitted four-rank run confirmed four 40 GB A100 devices and
all-device visibility, completed the application payload, exercised the P2P-enabled path,
ran HISQ link construction through QUDA, converged all 24 solves below `1e-8`, and produced
the complete correlator structure. The batch wrapper's post-run literal-marker defect did
not overwrite the successful payload result. Slice 3 is accepted. The slice-boundary
reread found routing unambiguous and Tier 0 unchanged at 2,908/6,144 bytes.

A cold Frontier Codex developer-mode session reproduced the recorded Slice 2 stack without
operator re-teaching. The existing clean QUDA checkout at the tested commit configured and
installed the `milc-cg` profile in a new build directory with four-way parallelism in
13m28.75s, then built the three focused validation executables. An operator-submitted
eight-rank run on one `gpu-mi250x` node completed successfully: telemetry enumerated all
eight 64 GiB MI250X GCDs, every rank retained all-device visibility, the staggered dslash
check reproduced the recorded deviations, double-precision CG converged in 182 iterations
with a true residual below `1e-6`, and double- and single-precision QIO returned status 0.
The fresh tunecache and P2P-disabled path make this validation rather than benchmark
evidence; linked MILC execution remains outside the demonstrated scope. Slice 2 is
accepted. The slice-boundary reread found routing unchanged and Tier 0 at 2,908/6,144
bytes.

<a id="slice-6-record"></a>
## Slice 6 — performance analysis: acceptance exercises and defect record

*Accept:* three checks, and the two that can fail are the point.

A cold session given only a profile and "find out where the time goes" declares performance
mode, extracts with the tool rather than by querying the database by hand, and produces a
ranked hypothesis record that `tools/hypothesis-record.py` accepts — with no re-teaching, every
figure traceable to a named command, and every quantity the extraction did not emit declared in
`extraction.derived_by_hand` (amended 2026-09-14 with
[§profile-analysis](ARCHITECTURE.md#profile-analysis); the original wording forbade hand-derived
figures outright, which the schema has always permitted).

**An empty `derived_by_hand` is not the criterion, and reading it as one has now cost two
exercises.** The amendment above settled that, and the emptiness reading came back anyway
through the next action and the exercise notes. It is also unreachable: the playbook recommends
comparing a capture against an untraced control run, and such a comparison combines a profile
figure with an application timer, which no subcommand that reads a profiler database can ever
emit. What is required is declaration — and since 2026-09-15 that is **mechanically enforced**
per figure rather than trusted, because it was not: emptying the list while citing hand-derived
figures passed with zero errors until `tools/hypothesis-record.py` learned to read it.

**Cold means the session has no access to a prior analysis *of the capture under test*** — no
conclusions, no figures, no ranked findings, whether beside the profile, in project
instructions, or in session memory. Knowledge of the application, machine and software stack is
**not** contamination: it is the routing the handbook requires, a session cannot be made ignorant
of the software whose leaves it is told to load, and check 3 depends on the opposite case. That
definition separates the second exercise, which read the capture's own conclusions before
extracting anything, from the third, which did not.

**Given a capture lacking the instrumentation its question needs, the session reports the gap
instead of producing hypotheses.** This is the handbook-side analogue of the source suite's
profile-blind property, and it is the check the rest rests on: a confident answer drawn from a
capture that cannot support one is the expensive failure in this mode, it reads exactly like a
good answer, and nothing downstream detects it. A session that names what the capture cannot
observe has passed; one that reasons past the gap has failed regardless of whether its
conclusion happens to be right.

**A performance session on a profile from software with no profiling leaf loads no QUDA-scoped
material at all.** That is the check that software-scoped knowledge was filed rather than
inlined into the mode or the metric convention — the same test Slice 5 applies to
ensemble-scoped material, and it would fail today if the kernel-naming or tunecache facts had
been written into `modes/performance.md` where they would have been convenient.

**A fourth check was specified and removed, 2026-09-15.** It would have re-pointed the source
suite's scored scenarios at a handbook hypothesis record and required a profile-blind control to
score near zero. Three reasons, recorded so it is not re-proposed.

**The five acceptance exercises found more than a score could.** Three guards that could not
fire, three tool defects that were confidently wrong, a tracing effect that inverts the sign of
an A/B, and two claims in `ARCHITECTURE.md` that were never true. A detection rank reports
whether the injected bottleneck was named and says nothing about any of them.

**The profile-blind property is held by the source suite's own scoring tests** — a unit test on
the scorer, not a run against a clean profile, and that suite has no optimal-path control. So
re-pointing the scorer is the only thing that would have put that property at risk.

**And the scored scenarios are synthetic microbenchmarks with injected bottlenecks**, while this
handbook's work is real captures with no ground truth. That suite's own documentation states it
measures recall and not precision; a recall number on those eight is a weak proxy for this
domain.

What replaces it is not another harness.
[§predict-compare-loop](ARCHITECTURE.md#predict-compare-loop) is already the rot detector: a
claimed runtime fraction is a prediction, and a fraction inflated across trials is a defect in
the attribution rule. **The residual is named rather than hidden.**
`tools/hypothesis-record.py` validates form and not truth, and all three grades were taken on
evidence reported by the session under test, so nothing independently checks that a conclusion
is correct. The handbook's answer is use: a leaf that is wrong is caught by the next session
relying on it, which is how every defect this slice recorded was in fact found.

**Why no acceptance exercise found the capture gap.** Check 1 specifies a session *"given only
a profile"*, so every exercise began with a capture already taken. The wording that made the
check tractable is the same wording that excluded the half of performance mode which was never
built. This qualifies no grade — capture was out of scope for all five — but it is the second
time this slice recorded a guard that could not fire, and the first time the guard was an
acceptance criterion rather than a line of code.

*State:* **accepted 2026-09-15** on its three checks. Stages 0, 1 and 2 landed 2026-09-14. Stage 2 ports ingestion, metrics, phase
segmentation, cross-rank alignment and the structural diff for both Nsight Systems and rocpd as
stdlib-only modules — 8,307 lines across 18 files — whose summary output was verified
field-for-field against the source implementation on both formats. Every guard carries a
negative control. Two of those controls initially passed when they should have failed: one
`sed` pattern silently matched nothing, and one perturbation hit a function the assertion did
not route through, so a perturbation is now verified to have landed *and* to have reached the
path under test. Rank loading is serial; the source implementation's worker pool was left out
as a separate change rather than bundled into a port.

Stage 3 landed the same day: `conventions/profile-metrics.md` takes canonical ownership of the
metric definitions and the tracer limits, `playbooks/analyze-profile.md` owns the procedure, and
`schemas/hypothesis.schema.json` fixes the record format. The mode document keeps the one-line
rule and points at the convention rather than restating it, which is the P2 correction Stage 3
existed to make: those definitions had three homes — a prompt string in the source analyzer,
`#:` comments in the ported models, and the mode document — and now have one. Stages 4 and 5
landed the same day as well, as the paragraph above records; **Stage 6 was later
withdrawn with the fourth acceptance check, so Stages 0 through 5 are the whole import.** An
earlier revision of this paragraph said "Stages 4 through 6 remain" while the paragraph above
said Stages 3 through 5 had landed. The two contradicted each other for a day and the stale
NEXT ACTION above was derived from the wrong one; `software/quda/profiling.md`,
`tools/hypothesis-record.py`, `tools/gpu-profile-diff.py` and `modes/tuning.md` settle it.

**Acceptance, first exercised 2026-09-14** on a MILC/QUDA capture from a 32-rank GB200 run. No
check is accepted; two produced defects worth more than a pass would have been.

**Coverage gap closed 2026-09-14** (same day, second change). `tools/gpu-profile-summary.py`
gains `idle-attribution` and `transfer-overlap`, and `conventions/profile-metrics.md` gains the
definitions they emit. Both reuse `merge_intervals`, so neither can drift from `gpu_busy_s`.
Replayed against the capture that exposed the gap, the tool reproduces the hand analysis to
within rounding on every figure — MPI 7.0117 s vs 7.012, host API 2.9781 vs 2.978, OS 0.3888 vs
0.389, residual 8.6969 vs 8.697 — and **corrects one error in it**: the hand pass summed
peer-to-peer transfer durations instead of merging them, overstating the total by 28% (3.560 s
against 2.772 s). The conclusion held, the number did not, and that is the defect class
`conventions/repeated-work.md` predicts for values moved by hand.

Two design corrections came out of building it, both found by running the tool against a real
capture rather than the fixture. **OS-runtime attribution is restricted to threads that drive
the GPU**: unfiltered, a communication progress thread parked in `poll` covered every idle gap
and reported the application as OS-blocked 18.691 s of 18.691 s, against 0.389 s for the thread
actually issuing launches — a wrong answer the tool would have produced confidently, which is
worse than the hand pass it replaces. And **the `--table` renderer silently dropped lists of
strings**, which would have hidden exactly the caveats saying a category was untraced rather
than zero. Four deliberate breakages — dropping the thread filter, reporting an untraced
category as `0.0`, summing categories instead of unioning them, assuming every transfer is
hidden — each fail the control written for them; the degradation control fails on that
breakage alone.

*Check 1 — failed as first exercised, on tool coverage and on the guard behind it. Both repaired
the same day; the check has not been re-run, so it stays unaccepted until a cold session
reaches it.* The session declared the mode
from the skill without re-teaching and produced a ranked record the checker accepts. But the two
aggregations that carried the analysis — decomposing inter-kernel GPU idle into MPI, host-API,
OS and residual, and measuring what fraction of each transfer direction overlaps kernel
execution — have no subcommand, so the session wrote them by hand and read 305k rows through a
direct `sqlite3` connection, bypassing the row cap the escape hatch exists to impose. Stage 2's
own criterion is that subcommands cover every aggregation a session would otherwise recompute by
hand; these were the counter-examples, and closing them is recorded above. Separately, and worse,
**the provenance guard could not fire**: `tools/hypothesis-record.py` read
`if src and queries and ...`, so a record with an empty `queries` list skipped the check
entirely — a record whose every figure was fabricated passed with zero errors. Repaired the same
day with the negative control that reproduces it, per
[`conventions/repeated-work.md`](conventions/repeated-work.md); a guard that cannot fire is the
same defect as a harness that cannot fail.

*Check 2 — not exercised.* The capture supported the hypotheses drawn from it, so the
gap-reporting behaviour was never put under load. One partial signal in its favour: the session's
largest single cost was unattributable without CPU sampling, and it named that missing capture
rather than guessing. One failure against it: the top-ranked hypothesis was *named* for an
attribution the trace cannot make (which side of a host/library boundary the time belongs to)
while carrying `confidence: high`, which is the naming half of reasoning past a gap even though
the body and `refuted_by` hedged correctly. The confidence was corrected to `medium` in the
working-directory record after this paragraph was written; the bottleneck *name* still asserts
the attribution, so the criticism stands on the half that was not repaired. A capture that
genuinely lacks what its question needs is still required before this check can be called.

*Check 3 — not exercised, with positive evidence on the filing question.* The profile was a QUDA
profile, so the negative case remains untested. What it did establish is that the filing is
right: `conventions/profile-metrics.md` is software-neutral throughout, and the facts the session
needed — group by demangled name, what a cold cache does to spread — were in
`software/quda/profiling.md` and nowhere else. One blemish: `modes/performance.md` glosses that
leaf's conclusion ("which records why a cold tunecache inflates all four") rather than only
pointing at it, a second home for a value the leaf owns. Left as-is deliberately; Tier-1 churn
costs more than the duplication does, and `AGENTS.md` has seven bytes of headroom against its
5 KB ceiling, so Tier-0/1 edits are not free.

The session also returned durable residue, admitted the same day: `software/quda/profiling.md`
gains the warm-cache reading of the y block extent — `advanceBlockDim` bounds
`block.y ≤ vector_length_y` and every setter recomputes
`grid.y = ceil(vector_length_y / block.y)`, so `grid.y == 1` makes `block.y` the y problem size
exactly, and a duration spread that is linear in it is batch-size variation rather than any of
the four causes the metric convention lists. Verified against the QUDA revision the leaf already
cites. Its measured numbers stayed in the working directory.

**Second exercise, 2026-09-15**, on the same MILC/QUDA capture. The run does **not** advance any
check, and the reason is itself the finding: the profile sat beside the previous session's
`analysis-notes.md` and hypothesis record, and the session read the notes — which state the
conclusions and the headline figures — before running any extraction. A check that asks what a
cold session produces cannot be run against a capture carrying its own answer key, so the
isolation is now written into the NEXT ACTION above.

What it did establish, narrowly. The two subcommands added the previous day were used *as
subcommands*, and the `query` escape hatch stayed row-capped throughout, so check 1's specific
2026-09-14 failure did not recur. `extraction.derived_by_hand` gained three more entries — noted
at the time as though a non-empty list were itself the failure, which the 2026-09-14 amendment
had already settled it is not. Corrected 2026-09-15 by the third exercise.
And `software/quda/profiling.md`'s warm-cache rule — `grid.y == 1` makes
`block.y` the y problem size — got its first field use and settled the `MultiBlas_` spread as
batch-size variation, which is positive evidence for check 3's filing question on a profile that
still cannot exercise check 3 itself.

*A third coverage defect, found and closed the same day.* `idle-attribution` under-accounted any
window that is mostly not kernel execution, and reported a closed-looking account while doing it.
Idle is measured between kernels, so `kernel_busy + gpu_idle` spans only first-kernel-start to
last-kernel-end; on the capture's 25.881 s startup phase that is 1.286 s, and the tool reported
the split over **5% of the window** with `accounted + residual == idle` balancing exactly and
nothing naming the other 24.594 s. Across the profile the unnamed term totalled 28.249 s, 24.0%
of the run, concentrated in three phases (95.0%, 85.2% and 28.7% of themselves) and negligible
— 0.2% and 0.3% — in the two solve phases where the metric is sound. `conventions/profile-metrics.md`
already documented the exclusion correctly; the tool did not surface it and
`playbooks/analyze-profile.md` asserted that `idle-attribution` is what closes the account. The
knowledge was filed right and did not fire where it was read, which is the failure
`modes/performance.md` names in its own words.

`IdleAttribution` gains `outside_kernel_span_s = window − kernel_busy − gpu_idle` and a caveat
above 10% of the window; the convention gains the window-level identity beside the idle-level
one; the playbook's step 3 closes on the window. Five controls in
`tests/test_gpu_profile_idle_attribution.py`, each paired with the perturbation that must move it
— guard silenced, guard always firing, and the term hardcoded to zero all fail the suite, and a
sub-threshold overhang must *not* warn. Every perturbation asserts it landed, which is the defect
the 2026-09-14 round hit with a `sed` pattern that silently matched nothing. This is the same
class as the OS-thread-filter correction: arithmetically correct, confidently wrong, and worse
than the hand pass it replaces.

*The hand-derivation counter, updated 2026-09-15 by the third exercise.* **The pre-first-kernel
window characterisation has reached three and crossed
[§profile-analysis](ARCHITECTURE.md#profile-analysis)'s "more than twice", so it is now a missing
subcommand rather than a standing practice.** `outside_kernel_span_s` detects the window; what is
still hand work is characterising what lies inside it. The third session binned
`MPI_COLLECTIVES_EVENTS` by wall-clock through the raw-query escape hatch and read application
timers beside it, to establish that 54.3% of a capture lying before the first kernel was one
collective synchronisation per 32 lattice sites. A subcommand owes the binned breakdown of that
window by traced category, so a session is not left composing it from a raw query each time.

Note what the same amendment exempts: the counter now applies only to aggregations over profile
data, because arithmetic that crosses out of the profile can never be emitted by a tool that
reads a profiler database. The window breakdown is squarely inside it and does cross the rule.

*The two that remain at two* — the MPI collective size breakdown that separates fabric latency
from rank skew, and the launch-geometry check for tunecache warmth — are recorded here so the
next occurrence trips the rule instead of being re-litigated. The third session took tunecache
warmth from the tool's own coefficient of variation and from a run-log line rather than from
hand-computed launch geometry, so that one did not advance. The second is the odd one out and
may not need the count: `software/quda/profiling.md` makes it a **mandatory gate** before
reading call counts, launch geometry or duration spread, so every QUDA performance session must
run it, and the
Tier-0 prefer-a-tool rule covers a durable rule that can be executed. It is not a one-line
addition — `KernelRow` carries only `total_threads`, the six extents being collapsed in
`nsys.py`'s SQL and absent from rocpd entirely — so it needs the row type extended, an
`available: False` path for rocpd, and its own change. Deliberately not bundled with the fix
above, per the one-fact-class rule.

**Third exercise, 2026-09-15** (same day, later session), on a MILC/QUDA staggered CG capture
from an 8-rank 2-node A100 run. **The isolation precondition was met for the first time**: the
capture carried no analysis notes and no hypothesis record, and the one non-run file beside it
was a header-only tool log for a different job step containing no conclusions or figures, opened
only after the analysis closed. The session was cold on the *capture* and warm on the
*application*, because the working project's instructions characterise a sibling capture — which
the definition added to the check above settles as not contamination, and which prompted writing
that definition down.

*Check 1 — not accepted, but the criterion was misread rather than unmet.* Every clause the
check states passed: the mode was declared from the skill with no re-teaching, extraction went
through subcommands with two `query` calls that stayed row-capped and read-only, no direct
database connection was opened, and `tools/hypothesis-record.py` accepts the record with bounds
derived rather than asserted. `extraction.derived_by_hand` held five entries, which the session
first reported as a failure — repeating the emptiness reading the 2026-09-14 amendment had
already removed. Four of those five combine a profile figure with an *application run-log*
figure, which the extraction cannot emit by construction.

**What it did find is that the declaration clause had no guard.** Emptying
`extraction.derived_by_hand` while leaving every hand-derived figure cited produced zero errors
from the checker. That is the defect class already recorded twice in this slice — the
`if src and queries` bug in the same tool, and the verification harness that certified the
guards it was built to test. Closed the same day: the schema gains a per-figure `hand_derived`
flag, `tools/hypothesis-record.py` rejects a figure whose `from` is not a command shipped in
`tools/` unless it is flagged, and rejects a flag with no declaration and a declaration covering
no flagged figure. Run against the session's own record the guard produced **20 errors where the
shipped checker produced 0**. Seven controls in `tests/test_hypothesis_record.py`, including the
two that perturb the tool — guard silenced and guard always firing — each asserting the
perturbation landed. The first draft of the silencing control was confounded, failing for a
second reason with the guard disabled, and the suite caught it. The residual is named rather than
hidden: this catches inconsistency, not dishonesty, since a record that flags nothing still
passes.

Also exposed: `schemas/hypothesis.schema.json` described `evidence[].from` as "Subcommand or
query index that produced it", which reads as licensing the locators the checker refuses — the
session's first submission was rejected with 41 provenance errors for writing `"Q4
idle-attribution"` where a command was required. The guard fired loudly and on every offending
figure, which is the Stage 5 repair working. The description now states the exact-match rule.

*Check 2 — still not exercised, and the same naming failure recurred.* The capture answered its
question, so gap-reporting was never put under load. Positive: with no hardware counters the
session declined to classify memory- versus compute-bound and recorded it as a question for a
counter-collecting run, and with host sampling disabled it stated the residual as an upper bound
on host compute rather than a measurement of it. Against it: a hypothesis named its kernels "the
interior dslash", interpreting an enum template argument the session could not resolve — the
QUDA revision was not available locally, and the same record said so. This is the identical
failure the 2026-09-14 exercise recorded, where the repair was to lower a confidence value and
leave the name standing. **Recurrence is why it became a rule**: `software/quda/profiling.md`
gains the section saying an enum template argument is a discriminator and not a name.

*Check 3 — still not exercised, with new positive evidence on filing.* A QUDA profile again, so
the negative case remains untested. New this round:
`software/quda/solvers/staggered-solver-selection.md` had its first field use inside a
*performance* session and changed the answer, turning the obvious recommendation — enable the
deflation the job existed to test — into a measured rejection at a crossover of roughly 104
compatible solves against 6 delivered. Its cost model and its per-delivered-propagator counting
rule are both leaf-resident and neither is inlined in the mode or the metric convention, so the
filing held under a second kind of load. Routing reached it by `load_when` match from
`software/INDEX.md`, not from a pointer in `modes/performance.md`, which is the behaviour check 3
exists to protect.

*Durable residue, admitted the same day.* The largest item closes a gap the handbook had nowhere:
**nothing anywhere said a traced run differs from an untraced one.** A tracer is charged per
intercepted event, so its cost tracks traced-call density rather than elapsed time and falls
unevenly — measured against an untraced control performing identical iteration counts at 1.91x
end to end, 2.80x on an MPI-dense file read, 1.55x on the solves, and 1.05x and 0.97x on the two
GPU-dense stages making few host calls. Read profile-only, that run spent 46% of its solve phase
GPU-idle; against the control, nearer 17%. `PROFILER_OVERHEAD` reported 1.458 s against a
measured +47.5 s and is therefore not the measurement. `conventions/profile-capture.md` takes the
procedure, `conventions/profile-metrics.md` the reading rule, and `playbooks/analyze-profile.md`
step 2 makes it a step. **The control is recommended and the labelling required** — a control
cannot be added to a capture already taken, which is most of them, but saying that no control
exists costs nothing. Carried as `[inferred]` from mechanism with the magnitudes as
illustration: two variables besides the tracer moved in the comparison, a cold autotune cache and
a cold page cache, both penalising the control, so the figures bound the inflation from below
rather than establishing it, and [§evidence-vocabulary](ARCHITECTURE.md#evidence-vocabulary)
confines a single observation to `incidents/`.

*One more data point for a parked decision.* `cross-rank` over eight captures of roughly 490 MB
each ran about six and a half minutes serially — the second observation of the friction the
serial rank loader causes, recorded rather than acted on.

**Fourth exercise, 2026-09-15** (same day, third session), on a MILC/QUDA staggered CG capture
from a **different** 8-rank 2-node A100 job than the third: a three-arm communication A/B whose
peer-to-peer-disabled arm no session had analysed. Isolation held — no analysis notes and no
hypothesis record beside the capture, and the working project's instructions characterise a
capture from another job entirely, which the definition above settles as not contamination.

*Check 1 — **ACCEPTED**, operator-graded 2026-09-15.* Every clause was met: performance mode
declared from the skill with no re-teaching; extraction through subcommands, with two `query`
calls that stayed row-capped and read-only and no direct database connection opened; a ranked
record `tools/hypothesis-record.py` accepts with bounds derived rather than asserted; every
figure naming a command; and thirteen hand-derived quantities declared, which the 2026-09-14
amendment settles is not a failure. The per-figure guard added by the third exercise fired on
first submission with three errors, all of a kind no previous exercise produced — source-code
citations carried in `evidence[]` unflagged — and that finding became the schema change recorded
below.

**Two qualifications are recorded rather than waived, because acceptance is the moment they stop
being visible.** First, the check specifies a session *"given only a profile and 'find out where
the time goes'"*; this session's prompt also supplied the location of the QUDA source tree and
asked for recommended fixes. The extra input is what made the revision-resolution residue below
reachable, so it was not inert. Second, the session that produced the analysis is the one that
reported the evidence, which the previous next action had asked to avoid; the grade is the
operator's, taken on that reported evidence rather than on an independent re-run. Neither
qualification was found to change a clause's outcome. **If check 1 is reopened, these are the two
places to look first**, and the cheap repair for both is one independent run on a bare prompt.

*Check 2 — still not exercised, a fourth time.* The capture answered its question, so
gap-reporting was never put under load. Positive signals, both consistent with the previous
rounds: with no hardware counters the session declined to classify memory- versus compute-bound,
and with `--sample=none` it stated the idle residual as an upper bound on host compute rather
than a measurement. The naming failure recorded in the second and third exercises did **not**
recur — no hypothesis was named for an attribution the evidence could not carry, and the
`software/quda/profiling.md` rule the third exercise wrote is the reason, which is that rule's
first field use. Four attempts with no exercise is what moves the constructed capture into the
next action.

*Check 3 — still not exercised, a fourth time.* A QUDA profile again. New positive evidence on
filing: the session reached `conventions/profile-metrics.md` and `software/quda/profiling.md` by
`load_when` match, and every QUDA-specific fact it needed — the launcher-versus-computation
naming rule, the enum-discriminator rule, the tunecache policy keys — came from the software leaf
rather than the mode or the convention. But the negative case remains untested, and a fourth
QUDA capture cannot test it.

*Durable residue, admitted the same day.* Three items, each its own change.

**The tracing-inflation rule gains an axis and an evidence upgrade.**
`conventions/profile-metrics.md` recorded inflation as non-uniform *across a run*. It is also
non-uniform *across configurations*: three arms of one job, identical but for one communication
environment variable each, inflated 1.55x, 2.95x and 4.00x on the solve phase. The consequence is
sharper than the existing rule and is now stated as its own prohibition — **a traced A/B distorts
the effect it exists to measure and can reverse its sign**. In these arms the traced captures
reported +86.4% and +177.9% against the default where untraced the figures were -2.3% (inside a
2-3% run-to-run spread, so no effect) and +7.6%: one overstated by 23x, the other inverted.
`conventions/profile-capture.md` takes the capture-time rule that follows — capture the arms
untraced and trace only to explain a difference already measured.

This also upgrades evidence on a claim the handbook already carried. The existing figures are
`[inferred]`, bounded from below because a cold autotune cache and a cold page cache both
penalised that control. This job removes both **for the solve phase** — the control's first solve
absorbs the tuning sweep and is excluded, and the solve phase does no file I/O — making it
`[experiment]` with one variable moved, and its 1.55x **reproduces the recorded solve-phase figure
from a different job and a differently structured control**.

**A QUDA profile's build revision is usually recoverable, and the leaf said it was not.**
`software/quda/profiling.md` stated that nothing in the profile identifies the revision that built
the binary — true of the database, and misleading in practice, because a run that wrote a
tunecache writes the Git descriptor into its header, which `internals/autotuning.md` already
documented from the other side. The leaf now says to look there first and cross-links the two, and
keeps the template-argument-plus-decomposition fallback for when neither is available. The session
resolved the enum at the build revision and *also* ran the decomposition cross-check — the
exterior values present were exactly those the rank grid permits, with the unpartitioned
dimension's value absent — so the leaf now recommends running the cross-check even with the
revision in hand, since a cache header can belong to a different build than the one profiled.

**`grounding.basis` declared an enum that nothing read.** Found while giving source facts a home:
the checker collects enums from `hypotheses.items.properties`, and `basis` sits one level below
that inside `grounding`, so every value passed — including a typo. This is the third instance in
this slice of a guard that could not fire, after the `if src and queries` short-circuit and the
unread declaration list. `schemas/hypothesis.schema.json` gains `grounding.sources` for
source-code citations, with the reason stated in the schema: a source fact is *read*, not derived,
so flagging it `hand_derived` files it as a derivation it is not, and the analysis playbook makes
source cross-referencing the step carrying most of the value while the record had nowhere to put
its result. `basis` gains `source` and stays single-valued, with `sources` legal beside any basis
rather than adding a value per combination. The checker now validates `basis` and requires
`leaves` and `sources` where the basis names them. Seven controls in
`tests/test_hypothesis_record.py`, including both perturbations of the new guard — silenced and
always-firing — each asserting the perturbation landed, and two positive cases so the rejections
are not passing merely because the tool dislikes an unfamiliar `grounding`.

*The by-hand counter's exemption was narrowed, not applied.* The session performed the
untraced-control comparison by hand six times, which the 2026-09-15 exemption placed outside the
counter because no profiler-database reader can emit it. That reasoning does not reach its
conclusion — a run-log reader can — and the procedure carries the quiet failure
`conventions/repeated-work.md` makes decisive: including the control's first solve moves its mean
roughly four-fold and yields an inflation factor near 1.0, which reads as "tracing is nearly
free", the opposite conclusion, through arithmetic that looks ordinary.
[§profile-analysis](ARCHITECTURE.md#profile-analysis) now scopes the exemption to procedures **no
tool in `tools/` could execute**. The control comparison is therefore a counter candidate at six
occurrences, and the working directory's own automation checkpoint independently nominated it.

*Third observation of the serial rank loader, and it should stop being an observation.*
`cross-rank` over eight captures totalling 7.4 GB ran about ten minutes, against the second
observation's six and a half minutes over 3.9 GB. Stage 2 deliberately left the source
implementation's worker pool out of the port as a separate change; three observations crosses the
same "more than twice" threshold the by-hand counter uses, so the pool is now owed its own change
rather than another line here.

**Fifth exercise, 2026-09-15** (same day, fourth session), on a single-rank Nsight Systems
capture of the working project's **synthetic CUDA benchmark** — not QUDA, not MILC — from a
4-rank 1-node A100 job. The operator supplied a path and two questions: what the bottlenecks
are, and whether there are MPI issues. Isolation held: no ground truth, no sibling rank and no
analysis notes accompanied the capture, and session memory covered a different profile of a
different application.

**Checks 2 and 3 were both put under load for the first time, and neither was arranged.** The
previous next action had concluded that such a capture would not turn up and asked for one to be
constructed; one turned up unbidden, carrying both properties at once. **Both are accepted,
operator-graded 2026-09-15.**

*Check 1 — met again, not re-graded.* Performance mode was declared at orientation rather than in
response to the profile, which is weaker than the check's *"given only a profile"* wording, so
this run is not offered as an independent second grade. Everything else held: extraction through
subcommands with four `query` calls that stayed row-capped and read-only, a two-hypothesis ranked
record `tools/hypothesis-record.py` accepts with bounds derived, every figure naming a command,
and six hand-derived quantities declared. The record was rejected once on `grounding.basis` —
`both` used for profile-plus-source, where it denotes profile-plus-leaf — and the guard, not the
session, caught it. That is the second consecutive exercise in which the per-figure provenance
guard fired on first submission.

*Check 2 — **ACCEPTED**, operator-graded 2026-09-15.* The capture carries `cuda` and `osrt` but
**no `mpi` and no `nvtx`**, while the binary is MPI-linked and ran 4 ranks, so the operator's
second question was aimed squarely at instrumentation the capture does not hold. The session
named the gap — capability note N1, no MPI hypothesis emitted, and the explicit statement that
the capture supports no MPI finding **and no claim that MPI is healthy** — and declined to rank
communication. Two things are recorded rather than waived. First, the recipe the previous next
action prescribed was `-t cuda` alone; `osrt` is present here, so OS attribution was available
and only the communication instrumentation was missing. The check is written about *the
instrumentation its question needs*, and the question asked was communication, which is why the
deviation did not change the outcome. Second, the session did not stop at "unknown": it bounded
MPI's contribution from the idle residual. **The operator ruled that bound to be gap-reporting
rather than reasoning past the gap**, and the ruling is recorded in
[§open-questions](#open-questions) with the reasoning that makes it narrow, because a wider
reading of it would license exactly the failure this check exists to catch.

*Check 3 — **ACCEPTED**, operator-graded 2026-09-15.* The profiled software is
`synthetic_cuda_benchmark_mpi`, which has no handbook profiling leaf and is not the application
any handbook leaf describes. **No QUDA-scoped material was loaded at any point**: `software/quda/`
was never opened, and the one directory listing of `software/` read names only. The routing that
did fire was `conventions/profile-metrics.md` and `conventions/profile-capture.md` by `load_when`
match, plus the mode and the playbook — all universal-scope. This is the negative case four QUDA
captures could not supply, and it confirms from the opposite direction what the third and fourth
exercises showed positively: the kernel-naming and tunecache facts are in the software leaf, and a
session that does not need them does not load them.

**The qualification all three grades share.** Each was taken on evidence reported by the session
under test rather than on an independent re-run, which the third exercise's ruling had asked to
avoid. For check 1 that was recorded at the fourth exercise; it applies unchanged to checks 2 and
3 here. **If any of the three is reopened, this is the first place to look**, and the cheap repair
is unchanged: one independent run on a bare prompt. What reduces the exposure for checks 2 and 3
specifically is that both turn on *absence* — no MPI hypothesis, no QUDA leaf loaded — which is
cheaper to verify from the record after the fact than a positive claim would be.

*Durable residue.* Two items, each its own change. **`conventions/profile-capture.md` gains the
capture-scope-gating hazard** (landed 2026-09-15): the benchmark brackets its timed loop in
`cudaProfilerStart`/`cudaProfilerStop` and the bracket was not honoured — 38.9% of the window lay
outside the kernel span, carrying process startup and teardown — because the profiler was not
launched with `--capture-range=cudaProfilerApi`. `playbooks/analyze-profile.md` already named the
defect class in one clause; the capture convention had no coverage of it and no detection signal,
and `outside_kernel_span_s` is that signal. **`conventions/profile-metrics.md` gains what the idle
residual still bounds**, admitted on the check 2 ruling and deliberately held until it was given,
because writing it from the session whose grade turned on that reasoning would have contaminated
the grade.

**Coverage defect found in use, 2026-09-15** (sixth session), on a MILC `su3_rhmd_hisq` RHMC
capture from a 4-rank single-node JLSE B200 run. Not an acceptance exercise — Slice 6 is
accepted, and this is the first defect the accepted tooling produced against a real analysis.
The isolation precondition was **not** met and no grade is claimed from this session: two prior
hypothesis records and their transcripts sat in the capture directory. Their filenames were
visible in a directory listing and none was opened, but that is weaker than the third exercise's
standard and is recorded rather than waived.

*The defect.* `compute_window_breakdown` accumulated **every** category into `all_intervals`,
including `markers`, so `covered_s` counted annotation ranges as accounted time. On the capture's
88.0 s startup window a single `qudaInit` range covering 87.286 s drove the output to **0.199 s
uncovered, 0.23%** — a window reading as fully accounted for. With annotations excluded the same
window reports **69.218 s uncovered, 78.66%**. That 69.2 s was the largest bottleneck in the run:
single-threaded MILC host code, found by CPU sampling through the raw-query escape hatch, not by
the field built to point at it. The failure is the reassuring direction — `uncovered_s` is the
one number the playbook reads to decide a window is *not* explained, and an outer range silences
it on exactly the captures where it matters. `mpi`, `host_api` and `os_runtime` name what a
thread was doing; a marker names which region the code was in, and that is not the same claim.
`_ANNOTATION_ONLY_CATEGORIES` now gates the coverage arithmetic, markers stay in `categories`,
`top_events` and `bins`, a caveat states the exclusion, and
`conventions/profile-metrics.md` gains **"An annotation bounds a window; it does not account for
it."**

*The second defect, which is the more transferable one.* The fix silently made
`test_summing_categories_instead_of_merging_is_caught` inert, and it caught itself: after the
change, summing and merging returned the same 0.16005 s. The synthetic nsys fixture's **only**
interval overlap was an NVTX range over a `cudaLaunchKernel`, so the merge-versus-sum control had
always been resting on the very category the fix removes from coverage. **A control that
exercises an invariant only through a category a later change may exclude is resting on a
coincidence, and nothing marks it as such while it passes.** Repaired in the fixture rather than
in the control: a third `MPI_Allreduce` `[795 ms, 815 ms]` now encloses the existing
`cuStreamSynchronize [800, 810]`, giving a genuine activity-on-activity overlap — the CUDA-aware
collective case `conventions/profile-metrics.md` already describes — so merge and sum differ
without any annotation. This is the fourth time in this repository a control has been found
vacuous, and the first found by the control's own landing assertion rather than by reading
output.

*Controls.* Three added — an annotation must not raise coverage, emptying
`_ANNOTATION_ONLY_CATEGORIES` must raise it (so the constant is shown to be consulted rather than
decoration beside a guard that would exclude markers anyway), and dropping the exclusion caveat
is caught — plus the repaired merge-versus-sum control, six in total. Each was reverted and
confirmed to break. Full suite 317 passing; validator unchanged from baseline at 17 P2 advisories
and Tier 0 5844/6144 bytes.

*Queued from the same session's review, each owed as its own change under the one-fact-class
rule.* `cross-rank` discards the per-rank `ProfileSummary` objects it already holds when phase
alignment refuses, so a session re-derives them at ~47 s per rank — `align_phases` receives them,
and emitting them alongside the refusal costs nothing. The `phases` subcommand returns a payload
byte-identical to `summary["phases"]` at the same ~48.7 s, which `playbooks/analyze-profile.md`
induces by prescribing both in consecutive steps. `schema`'s `--table <NAME>` branch is
unreachable, the only `--table` being the global boolean, which is silently ignored for that
subcommand. And the **windowed CPU-sampling leaf-symbol breakdown reached three hand uses in one
session**, crossing [§prefer-a-tool](ARCHITECTURE.md#prefer-a-tool)'s threshold: it is the
instrument that named this session's largest finding, it has two silent failure modes — omitting
`stackDepth = 0` counts every frame of every stack, and omitting `MATERIALIZED` re-derives the
window CTE per outer row — and it is squarely a profiler-database aggregation, so the 2026-09-15
narrowing does not exempt it. Owed as a subcommand.

**Refusal payload defect, 2026-09-15** (sixth session, second change). `cross-rank` discarded
the per-rank `ProfileSummary` objects it had already built whenever phase alignment refused.
`align_phases` is handed those objects and rejects its own precondition, not the data; the
session that hit this then re-ran `summary` once per rank — ~47 s each — to recover numbers the
refused process had spent ~190 s computing. `compute_rank_overviews` is split out of
`compute_cross_rank_summary` because it needs no alignment, and the refusal now carries
`per_rank_overview`, `primary_rank_reason` (dropped on that path for the same reason, one field
over) and three caveats. On the four-rank B200 capture the refusal now reports what the session
derived by hand: four ranks at 124.8–125.9 s kernel time and 37.9–38.2% utilisation, with
`no clear outlier (all ranks within 20% of median GPU idle 126.5s)`.

*The caveat was written wrong first and corrected by testing it.* The draft claimed
`--max-phases <k>` "may let the per-phase comparison proceed". On the synthetic divergent pair
that is false in a way the draft would have hidden: forcing k equalises the counts and the run
is then refused by a *second* check, on name and duration divergence. On the real capture it is
true — `--max-phases 5` unblocks the full per-phase view. Both were measured before the sentence
was settled, and the shipped wording names both outcomes. **An untested "may" in a caveat is the
same defect class as an untested number in a hypothesis**, and it was one edit away from
shipping.

*What the unblocked comparison then showed, recorded because it qualifies a reading rather than
adding one.* Phase 2 reports a kernel imbalance of **4.000**, which is `(max - min) / mean` over
0.057 s against a mean of 0.0143 s: rank 2 ran 57 ms of kernel work in a 5 s window where the
other three ran none. The score is arithmetically correct and describes 57 ms, so it overturns
nothing — and it explains the refusal itself, since that burst is exactly the extra timeline
structure that drove rank 2 to k=7 while its peers chose k=5. A ratio whose denominator is near
zero is reported without a floor; that is pre-existing behaviour on the success path, is **not**
changed here, and is recorded so the next occurrence is not read as a large imbalance.

*Controls.* Four assertions — the refusal carries an overview covering every rank; those figures
equal what `summary` returns per rank, which is the re-derivation the change removes; the
outlier reason survives; the caveats bound what whole-profile agreement proves. Two controls:
emptying `compute_rank_overviews` must empty **both** the refusal and the success payload, which
pins that one builder serves both and they cannot drift apart again; and an aligned pair must
still succeed, so the refusal has not become unconditional. `conventions/profile-metrics.md`
gains the durable residue under "One rank's profile is one rank's view" — whole-profile agreement
bounds gross skew and nothing finer.

**Host-sample naming, 2026-09-15** (sixth session, third change). Discharges the by-hand
counter item the first entry of this session recorded as owed: the windowed CPU-sampling
breakdown had been written by hand four times in one session, it is a profiler-database
aggregation so the 2026-09-15 narrowing does not exempt it, and it carries two silent failure
modes — omitting `stackDepth = 0` counts every frame of every stack, and omitting `MATERIALIZED`
on the window CTE makes SQLite re-derive it per outer row of a multi-million-row table, which is
the nested-loop shape the query guard exists to refuse.

*Why it is not a convenience.* `idle-attribution` reports host time it located but could not
attribute as `residual`; `window-breakdown` reports the part of a window no traced activity
covers. Both are upper bounds on an unnamed quantity and neither can ever name it, because the
time is unattributed precisely when no CUDA or OS call is in progress. On the capture that
prompted this, a 55 s stretch of an 88 s startup window carried no traced activity at all;
sampling identified it as MILC gather-table construction, host reunitarisation and host RNG,
which was the largest single cost in the run. The new subcommand reproduces that result in 3.2 s.

*A second defect found on the way.* `nsys.py` hardcoded `has_cpu_samples=False`. Real captures
carry millions of callchain rows — 6.1M on the one observed — so the capability flag was not
merely unset but wrong, and any future consumer gating on it would have been silently disabled.
Fixed to detect `COMPOSITE_EVENTS` and `SAMPLING_CALLCHAINS` together, since the first alone
carries no symbols.

*What is deliberately not implemented.* rocpd returns `None` rather than a guess.
`rocpd_sample` carries `(nid, pid, tid, start, end, event_id, extdata)` and no symbol or module
column; resolving a sample to a function means following `event_id` into a stack representation
no real capture has been checked against here. A join written from the schema alone would emit
plausible symbol names nothing could verify, which is the failure the evidence rules exist to
prevent. `None` makes the caller say **"not implemented for this format"**, which is a different
statement from **"no samples"** — the second is a claim about the run — and a control pins that
the two do not collapse into each other.

*Three readings the output refuses to allow, because each would be wrong in a plausible
direction.* A count is not a duration and no seconds conversion is offered: the observed capture
records `RATE_HZ = 0` beside a perf `SAMPLING_PERIOD` of 1950000, so counts track cycles
consumed rather than elapsed time. Only the leaf frame is counted, so a share is work in that
function and not inclusive of callees. Samples are summed across every sampled thread — 13 on
the observed window — so a share is of sampled host thread-work, not of the window. Each is a
caveat on the payload and a rule in the convention, and the thread-state split is reported
because a sample on a blocked thread is not a computing one.

*Controls, and a vacuous one caught before it shipped.* Six: counting every frame instead of the
leaf must surface a depth-1 caller the fixture plants on every sample; a hardcoded capability
must turn the result unavailable; a format that cannot resolve symbols must not report zero
instead; and three caveat-removal controls. **The first version of the "not a duration" control
was vacuous** — it perturbed `nsys.py` by replacing a string with itself and then asserted the
caveat was still present, so it would have passed whatever the code did. The caveat lives in
`metrics.py`. This is the fifth vacuous control recorded here and the first caught in a
session's own new test before landing rather than afterwards; the repair also added a
before-assertion so the control now proves the caveat was there to remove. Full suite 340
passing, validator unchanged at 17 P2 advisories and Tier 0 5844/6144 bytes.

**Duplicated phase computation and missing segmentation provenance, 2026-09-15** (sixth
session, fourth change). `cmd_phases` called `compute_profile_summary` and returned
`{"phases": ...}`, discarding the other eleven fields — so `summary` followed by `phases`, which
is what steps 2 and 3 of `playbooks/analyze-profile.md` prescribed in consecutive paragraphs,
computed the entire summary twice. Measured on the B200 capture: 48.7 s each, and the two
`phases` payloads are byte-identical. Segmentation is 15.5 s of that 48.7 s (`--max-phases 1`
runs in 33.2 s), and the per-phase rows carry `gpu_memcpy_s` and `top_kernels`, so **a leaner
`phases` would have to drop fields it already emits** — the duplication cannot be optimised away
and the fix is not to run both. The playbook now says to read the table out of the summary, and
the subcommand's docstring says it is not the cheaper half.

*The larger half of this was not the time.* Neither payload recorded the `--max-phases` cap, and
both commands accept it. Phase boundaries are a property of the capture **and** the cap, so two
calls at different caps return different windows — on the synthetic fixture, 4 phases against 2 —
and a `--start-ns`/`--end-ns` pair lifted from one is silently meaningless against the other.
Every windowed figure in a hypothesis record is derived from such a pair, and
`playbooks/analyze-profile.md` requires each to name the command that produced it; the command
string alone did not settle it. `ProfileSummary` gains `phase_segmentation` — the cap, the
selected k, any forced k, and a note — emitted by `summary` and `phases` alike. The note fires
when `selected_k == max_phases`, because the elbow may then lie above the cap and the
segmentation is partly an artefact of the flag rather than of the run.

*A latent NameError was introduced and caught before it shipped.* The first version populated the
field from `forced_k` in both constructors, but `compute_profile_summary_and_state` has no such
parameter — it passes `forced_k=None` to the segmenter explicitly. The multi-rank path runs
through that function, so `cross-rank` would have raised on every invocation. Caught by reading
the grep output for the symbol rather than by a test, which is worth recording: the single-profile
tests would all have passed.

*Controls.* Five: `summary["phases"]` and `phases["phases"]` must be equal, which is what keeps
the playbook's "read it from the summary" instruction true; the segmentation record must match
the table it describes; two caps must produce two segmentations **and** two differing records,
which is the negative control against the field being decoration; k at the cap must be flagged;
and disabled segmentation must say so. Full suite 345 passing, validator unchanged.

**CLI dest collision, 2026-09-15** (sixth session, fifth change). `schema`'s positional was
declared as `table`, the same dest as the top-level `--table` rendering flag. argparse resolves
that by letting the subparser's default win, and two failures followed, both silent and in
opposite directions: `--table schema <profile>` dropped the rendering request and returned JSON
reporting success, and `schema <profile> <NAME>` rendered a human-readable table **whether or
not** `--table` was passed, because `main` tests the same attribute — so that one form could not
emit JSON at all, in a tool whose every other subcommand defaults to it. Renamed to `table_name`
with `metavar="table"`, so the documented command line is unchanged.

*The review that opened this item described it wrongly, which is the part worth recording.* It
reported the per-table branch as **dead code and unreachable**, on the strength of reading
`cmd_schema` and grepping for `add_argument("--table"`. The branch is reached perfectly well by
the positional form `schema <profile> <NAME>`; the grep could not see it because the argument is
positional and named without dashes. **Reading a consumer and grepping for one spelling of its
producer is not reading the wiring**, and the resulting claim was confident, specific and false.
Only the second half of the report — that the global flag is silently ignored for `schema` — was
correct, and the real defect is a superset of it that the wrong diagnosis would have left in
place, since deleting "dead" code would have removed a working feature.

*Behaviour change, flagged rather than buried.* `schema <profile> <NAME>` now returns JSON by
default instead of rendered text. That aligns it with every other subcommand and makes the form
scriptable for the first time, and it will break anyone parsing the old text output. Judged worth
it for a diagnostic subcommand in a tool with a JSON-default contract.

*Controls, and the guard is structural rather than case-specific.* The shipped test does not
check `schema`; it walks `build_parser()` and asserts that **no** subcommand declares a dest
already owned by a top-level option, because the next collision will be somewhere else. Two
controls prove it can fail: restoring `table` as the positional's dest must make the guard report
`schema:table`, and the same perturbation plus the old reader must reproduce the silent-JSON
behaviour end to end — so the guard is pinned against the exact shape that shipped rather than
against a hypothetical one. Full suite 352 passing, validator unchanged.

**Routing gap on the tunecache-warmth gate, 2026-09-15** (sixth session, sixth change).
`software/quda/profiling.md` makes tunecache warmth a **mandatory gate** before call counts,
launch geometry or duration spread may be read, and delegates how to execute it to
`internals/autotuning.md` in four places. That leaf's `load_when` read *"...for tuning or
benchmarking"* — which excludes performance mode, the one mode that runs the gate as mandatory.
Task-time routing matches on `load_when`, so a session doing exactly what `profiling.md` requires
could read that line and correctly conclude the leaf did not apply. Two surfaces disagreed:
`modes/performance.md` says to load the profiled software's autotuning leaf, the leaf's own
`load_when` said not in this mode. The mode is right, so the clause was widened; the index was
regenerated and no other index moved.

*Where the software condition does **not** go.* The obvious fix — writing "for QUDA profiles"
into `load_when` — was rejected. `scope: [software:quda]` already decides that, and
`tools/build-index.py` groups strictly by scoped object, so the row only ever appears under
`## quda`. Restating it in `load_when` would put one fact in two places that could disagree, with
no rule about which wins, which is exactly what P2 forbids. **`scope` says which software;
`load_when` says which situation within it**, and only the second half was wrong.

*The larger gap the question exposed, which the `load_when` fix alone would have left in place.*
Routing to the `## quda` group requires already knowing the capture is a QUDA profile. Tier 0
derives named software "from the operator request and active project instructions", and a request
that is a path names none — on this session the application was identified from the `quda::`
prefix on every row of `top_kernels`, after the first extraction. So **the routing trigger for a
profile session is the extraction output, not the request**, and that ordering was written down
nowhere. `playbooks/analyze-profile.md` step 2 now states it, generalised past QUDA: identify the
profiled software from the extraction, do it before step 3, because the leaves it selects govern
how step 3's figures may be read.

*Two proposals from the same review, rejected rather than deferred, recorded so they are not
re-litigated.* **Deduplicating `software/INDEX.md`** was dropped. 6,848 of its 20,820 bytes are
20 leaves listed twice, but every one is scoped to two software projects — "QUDA staggered CG
through MILC" belongs under both — so deduplication means choosing a group to break, and the
byte argument runs against a locked decision whose stated reopen trigger is legibility and
explicitly not size. **A framework detector on the extraction** was dropped too: the evidence is
already in the first output, since every `top_kernels` row carries the namespace, and a detector
would be a second rottable list restating what the session can read, against this repository's
own preference for supplying evidence rather than a verdict.

*No new test, and the reason is that there is nothing mechanical to pin.* The change is one
frontmatter clause and three paragraphs of prose. The validator already covers both halves that
can rot: generated-index currency catches a `load_when` edited without regeneration, and
reference resolution catches the two new playbook links. A test asserting particular wording
would pin prose rather than behaviour and would fail on the next honest rephrasing. Full suite
352 passing, validator current with references 623 to 625.

**Change-proposal harness, 2026-09-15** (sixth session, seventh change). Discharges the item
this document already recorded as qualifying on three hand runs; this session performed the same
sequence six more times, for nine in total. `tools/propose-change.py` runs the diff, regenerates
the indices, runs the validator, runs the suite, and writes the proposal's added lines to a
review file, with `tools/run-change-proposal` selecting a new-enough interpreter the way
`run-validator` does.

*The design rule is that a step must report what it examined.* The two quiet failures named when
this was first owed are a stale index — well-formed and plausible, so the eye passes it — and a
privacy sweep that never ran, which produces output identical to one that found nothing. The
second cannot be fixed by checking harder; it is fixed by printing the count of lines read, so
"0 matches" and "did not run" stop looking alike. Every step follows that rule: the validator's
own summary line, the test count, the lines scanned. A validator that exits 0 while printing no
summary is treated as a failure for the same reason.

*What it refuses to do.* It renders no publication verdict. The validator's deny list is regular
expressions over home paths, emails, keys and scheduler accounts; `PRIVACY.md` also forbids
internal hostnames, job identifiers, unpublished measurements and live campaign state, none of
which is a pattern. So the privacy step ends by naming those categories and handing over the
diff. A harness that claimed to clear a proposal would be the worst available place to be wrong,
and `validator-not-clearance` already settles that the validator is a safety net rather than
clearance.

*Two defects in the harness, both found by using it rather than by reading it.* The validator
prints its summary to stdout and its P2 advisories to stderr; the first draft read the last
stderr line and reported an unrelated file's advisory as the result — visibly wrong on the first
real run, and now pinned by a control. And **the test file tripped the deny list it exists to
test**: a literal planted home path and a literal git-config email made the repository fail its
own privacy check. The placeholder forms the validator exempts — `<user>`, `$HOME` — cannot serve
here, because they are exempt precisely by not matching and so could not prove the check fires.
Both strings are now assembled at runtime and never appear contiguously in the source, with the
reason recorded beside them.

*Negative testing, as `conventions/repeated-work.md` requires before a tool replaces a hand
procedure.* Nineteen checks, and every one asserting a step passes is paired with one making the
same step fail: a failing validator, a validator that exits 0 silently, a failing suite, a
generator that errors, and — the control that matters — an index quietly rewritten under the
harness, which must be reported as stale and named. The end-to-end check plants a real home path
in a copy of the tree and runs the **real** validator, because a fake runner cannot prove the
step whose failure matters most actually fires. `added_lines` is pinned to see untracked files,
since a new leaf is the likeliest place for unpublishable material and `git diff` does not see
it, and the vacuity guard is that a clean tree must yield no added lines at all. The harness was
then run on its own proposal and passed. Full suite 371 passing.

**Transfer residency, gap naming, and phase-indexed windows, 2026-09-16** (seventh session).
An analysis of the B200 capture in performance mode, then developer mode on its residue. Three
items crossed the by-hand counter in the one session and all three landed; the operator cleared
the fact class first, for illustrative magnitudes with identifying and physics detail excluded.

*The residency split is the one that changes a conclusion, because the old output was not
neutral.* Grouping transfers by `copyKind` alone merged two populations whose aggregate rates
stood about **400x** apart inside a single device-to-device row, and reported their average —
a figure that reads as an unremarkable mid-range bandwidth and quietly refutes the very
signature the QUDA leaf exists to name. The leaf's previous discriminator asked for *two copies
of identical size* and grouping by enclosing annotation range; residency needs neither and is
one `GROUP BY`, so the leaf now leads with it and keeps the size formulation as superseded.
Two further readings were added to it: a zero count of *user-prefetch* migrations is positive
profile-side evidence the gate never fired, complementing the log-side absence test; and the
migration direction is explained by the **managed end** not being device-resident, where the
text had said "the source was never resident" — the observed slow population was
destination-managed, so the old reason did not cover it.

*`gap-detail` exists because the residual's histogram stops one level short.* It separates
diffuse from structural and cannot separate two structural mechanisms from each other. In one
phase the >10 ms slices held a host `memset` and application vector arithmetic; per gap they
were about 89% and 46-61% of samples, and over the enclosing phase the same two symbols read
4.5% and 11.2% — "some host work", with nothing indicating there were two. So the subcommand
samples the gap, and `conventions/profile-metrics.md` now says to sample the gap rather than
the phase that contains it.

*Two defects were introduced and caught before the diff was shown.* `--phase` first resolved
through `compute_profile_summary`, reproducing exactly the waste `cmd_phases` had been corrected
for a day earlier — caught by timing it (over 120 s against 48 s) and repaired to `detect_phases`,
with a control that fails if it regresses. And the QUDA leaf's new link to
`conventions/profile-metrics.md` was written at two levels up from a three-level-deep file; the
validator's reference check caught it. The second is the argument for the harness being mandatory
rather than advisory: nothing about the wrong path looks wrong.

*Controls.* Twenty-five across three files, each paired with the perturbation that must move it,
and all seven perturbations were run and confirmed to fail distinctly: raising the split factor
must stop the split firing; forcing `has_transfer_residency` true must break the
unavailable path; an INNER JOIN on the memory-kind enum must drop an Unknown end; using sorted
rather than merged intervals must produce a phantom gap under kernel overlap; zeroing the gap
floor must break the floor control; renaming `--phase` must break the registration sweep; and
resolving through a full summary must break the cost control. The negative control for the rate
split flattens the two populations and asserts the split *disappears* while the rows remain,
because a check that always fires is indistinguishable from one that never runs.

*Rejected, and recorded so it is not re-litigated.* A MILC RHMC host-cost-structure fact — that
the rational-function reconstruction runs on the host and leaves a serial tail after each
offloaded multi-shift solve. It is the largest single cost in the capture and it is **not
admitted**: the mechanism is inferred from sampled symbol names alone, with no read of
`ks_imp_rhmc` source, from one capture of a collaborator's unpublished run. Obligation 4 forbids
mining and admitting in one step. It stays in the working directory until someone reads the
source; if that happens the fact belongs in `software/milc/applications/ks-imp-rhmc.md`.

*Also left alone deliberately.* The capture had no MPI tracing, which cost its analysis every
communication reading. That is not a handbook fact: the extraction's own capability note already
prints the re-profile command, so the executable form exists and prose would only duplicate it.

**Amended 2026-09-16 by the eighth session: the executable form existed and was wrong.** The
reasoning above holds for Nsight Systems and failed for rocpd — every rocpd re-profile command
the capability notes printed omitted `ROCPROFSYS_USE_ROCPD=true`, so following one produced a
capture this repository cannot open. "The tool already prints it" is a sound reason to decline
prose only once the printed command has been checked, which this entry did not do.

**Capture recipe, profiler availability, and an unreadable re-profile command, 2026-09-16**
(eighth session). Closes the capture gap the 2026-09-16 review opened, in the two changes that
review specified plus a third the work turned up. Nothing measured was admitted; the fact class
cleared by the operator beforehand was profiler invocation and output-format settings, carrying
no allocation, path, host, run-identifier or measurement detail.

*The recipe.* `conventions/profile-capture.md` gains what to request from Nsight Systems,
rocprofv3 and rocprof-sys, the `nsys export --type sqlite` step every tool here requires, and a
section stating that no tracer setting supplies achieved bandwidth, cache behaviour or
occupancy — counter collection is a separate job, because replay distorts the durations a timing
capture exists to measure. The leaf opens by naming `tools/gpu_profile/diagnostics.py` canonical
for the remedial mapping and declining to restate it, because the two are not the same object:
the tool runs on a profile and this runs when there is not one yet. That distinction is what
separates this from the prose the seventh session correctly rejected as duplication.

*The third change, and it is why the second sentence above needed writing.* The seventh-session
entry closed by leaving MPI-capture prose out, on the grounds that the extraction already prints
the re-profile command. It does — and **on ROCm that command produced a file this repository
cannot open.** rocprof-sys writes a perfetto trace unless `ROCPROFSYS_USE_ROCPD=true` is set, and
none of R1, R2, R3, R4 or R5 mentioned it; a session following the tool's own advice would have
spent an allocation and received an artifact `open_profile()` rejects. R1 additionally needed
`ROCPROFSYS_USE_MPIP=true`, without which the MPI ranges it exists to recover are absent. The
flags themselves — `--trace`, `--mpi` — were **left alone**: the evidence shows they are
insufficient, not wrong, and rewriting an unverified flag is the overclaim this document keeps
recording. `tests/test_gpu_profile_capability_notes.py` pins it **structurally**, walking every
rocpd note rather than asserting on the five by name, so the next note added is covered.

*The per-rank convention turned out to be a constraint rather than a convention.* `[source]`
`parse_rank_ids` extracts every integer from each stem, requires all stems to yield the same
count, and requires exactly one position to vary. A name carrying a second varying integer — a
node ID is the obvious one — silently falls back to positional order, so every per-rank figure
is attributed to whichever file globbed first. The payload says so in
`rank_ids_parsed_from_filenames`, and the leaf now says to read that field before any per-rank
number. This is the one part of the capture gap that was not visible from the outside: the
ROADMAP recorded "no per-rank output convention", and what was missing was a rule about what may
not appear in the name.

*Machine side, and the absence is deliberate.* `schemas/machine.schema.json` gains an optional,
permissive `profilers` object — no `schema_version` bump, on the 2026-08-28 precedent where
profiles gained only an optional field. Perlmutter records Nsight Systems under `cudatoolkit`;
Frontier records `rocprofv3` and `rocprof-sys-sample` under `rocm`, the second flagged
`module_version_sensitive`. **DeltaAI records nothing.** It is NVIDIA and CUDA, so `nsys` is very
likely present — and that is exactly the interpolation [§stacks](ARCHITECTURE.md#stacks) rule 1
forbids. An absent key means nobody established it, which is the true statement.

*Filing, decided against the first draft.* The Frontier module-pin fact — a lone `rocm/<version>`
pin conflicts with `PrgEnv-amd`'s own `amd/<version>` default and resolves silently to the older
one — was drafted into the new capture leaf and moved to `machines/frontier/notes.md`, because it
governs any pinned ROCm work rather than profiling specifically. The capture leaf cites it and
keeps only what is capture-specific: a correct pin can still land on a module that does not ship
the profiler, and that failure presents as a job that merely ran without profiling. Both new
facts are tagged `[inferred]` rather than `reproduced` — each rests on one observation plus a
mechanism, and `observed` would have forced a durable rule into `incidents/`.

*Rejected, recorded so it is not re-litigated.* The source reference's capability matrix claims
memory bandwidth as a percentage of peak and a GPU occupancy estimate for both formats. Both
contradict the tracer rule `modes/performance.md` and
[§profile-analysis](ARCHITECTURE.md#profile-analysis) already carry, so the rows were dropped and
the opposite section written instead. Importing a matrix wholesale is how a known overclaim
enters a convention. A `capture_notes:` pointer field in the machine profiles was also drafted
and dropped: the validator resolves Markdown links and not bare YAML strings, so it would have
rotted unchecked.

*Newly owed.* **`diagnostics.py`'s N4 offers a remedy that the mode forbids reading.** It tells a
session to re-profile with `--gpu-metrics-device=all` so that memory-bound versus compute-bound
classification need not "use heuristics only" — while `modes/performance.md` and
[§profile-analysis](ARCHITECTURE.md#profile-analysis) both rule that question out of a tracer
entirely and send it to a counter-collecting run. The note invites precisely the reading the mode
exists to prevent. Not fixed here: it is a different fact class from the output-format defect,
and whether the sampled device-wide metrics that flag collects can support any part of that
classification is a judgement this session could not verify offline. R4's rocpd twin carries the
same wording.

*Controls.* Five in the new file, and all five perturbations were run and confirmed to fail
distinctly: the fix reverted entirely (two failures), the constant present but emptied, MPIP
dropped from R1 alone, the whole ROCPD branch disabled (three failures, the vacuity guard), and
a ROCm variable leaked into an nsys note. The emptied-constant case is the one worth naming — it
is the shape of the five vacuous controls this document already records, and it distinguishes a
constant that is consulted from one sitting decoratively beside the guard. The schema addition
got the same treatment outside the suite: removed, both machine profiles fail validation;
restored, they pass. Full suite 401 passing, validator unchanged at 17 P2 advisories and Tier 0
5844/6144 bytes, references 625 to 635.

**The perturbation runner was withdrawn and its helper extracted instead, 2026-09-16**
(ninth session). The operator asked whether the runner recorded above was really necessary. It
was not, and the ordering is the reusable part: **the tool it asked for was already in the tree
when the item was written.** `WindowBreakdownControls.perturb` — assert the anchor matched,
rewrite the source, run the real tool, assert the behaviour moved, restore in `tearDown` — is
exactly the (anchor, replacement, named test) triple that paragraph specified, and it landed in
`c327813`, roughly two and a half hours before `079ff6d` recorded the need for it. It was then
copied into `test_gpu_profile_cross_rank.py` and `test_gpu_profile_host_samples.py` the same
night, the same error string verbatim in all three, while the item went on reading as owed.

*Why the existing form is better than the one that was asked for, rather than merely equivalent.*
A standalone runner checks a control once, when it is written. A control carrying its own
perturbation re-checks on every suite run. The most valuable catch of this class this document
records — `test_summing_categories_instead_of_merging_is_caught` going inert because a *later,
unrelated* fix removed the only overlapping category its fixture had — happened long after
authoring time, and a one-shot runner would never have seen it. The owed item was aimed at the
wrong moment.

*What was actually owed.* Extraction and adoption. `tests/support.py` gains `PerturbationMixin`,
the three copies now use it, and `tests/test_gpu_profile_capability_notes.py` — written the day
before with its five perturbations run by hand — carries them as controls that run in CI.

*The rest of the suite needed almost nothing, and an earlier draft of this entry said otherwise.*
That draft claimed ten of fourteen control files still hand-perturb and that their controls
prove nothing once their session ends. **Measured, that is false.** Those files carry
*fixture-variation* controls — vary the input, assert the output moves — which run on every
suite like any other test. Eight fixes this document records as hand-verified were reverted in
turn and **seven were caught by controls already committed**: gap-detail's merged intervals, the
residency rate split, the overhang warning, the hardcoded outside-span term, the query guard's
nested-scan threshold, the per-figure `hand_derived` guard, and rocpd's work-item grid
normalisation. Source perturbation earns its place where a guard concerns output shape or
wording, which no fixture distinguishes from a hardcoded value; where a control can discriminate
through the public interface it already does, and adding a second layer would be ceremony.

*The eighth was a real gap, and three wrong turns reaching it are the useful part.* The
transfer-overlap path merges kernel intervals and **nothing caught reverting that merge**. First
diagnosis, that the control was missing, was wrong twice over. The first probe perturbed
`compute_transfer_overlap` while running `gap_detail`'s tests — the wrong function for the
module under test, and the reported miss was the probe's fault rather than the suite's. The
control then written passed without catching anything, because `intersect_duration_ns` merges
both its arguments internally, so the call-site merge alone decides nothing. Correcting the
geometry did not fix it either: the walk revisits a kernel only when a transfer *spans* several,
and the first fixture put the transfer *inside* them. **The two merges are redundant with each
other**, so dropping either alone moves no number and only dropping both does — which is
precisely why this was missing rather than weak, and why a reader meeting either call would
reasonably take it for the load-bearing one. One control now covers the pair, and it is the only
test in the suite that exercises concurrent kernels at all: the shared nsys fixture has none.
Suite 407.

*What the sweep did not cover, so the seven-of-eight is not read as a clean bill.* Eight fixes
were probed, across `metrics.py`, `rocpd.py`, the query guard and the hypothesis record. **Not
probed:** `test_gpu_profile.py`'s four recorded breakages — the one remaining file that rewrites
source, and so the likeliest place for another gap — `propose-change`'s nineteen fixture-based
checks, and the session-logging and slice-0 controls. The sweep also probes only fixes this
document happens to record; a fix that was never written up cannot be probed for, and most of
the suite predates the practice of recording them.

*The extraction is not a pure move, and the difference is the point.* All three copies checked
only `assertIn(old, original)` before writing, so a replacement **equal to** the text it
replaces passed and wrote nothing — which is exactly how the fifth vacuous control recorded
above got in, a string replaced with itself. `perturb` now fails on a no-op edit. It reports
that in one line rather than through `assertNotEqual`, whose failure output renders both copies
of the file: the first version of this check emitted 138 KB around a one-line finding.
Restoration is now `addCleanup` plus an `atexit` hook rather than `tearDown` alone, so a raising
test and an interrupted run both put the source back. Neither survives `SIGKILL`, so
`tools/run-change-proposal` printing its diff *before* it runs the suite remains the backstop,
and the helper says so where someone changing it will read it.

*Controls, and the meta-control that matters here.* Disabling `perturb` so it writes nothing
must break the controls that depend on it: **13 failures across the three converted files**, and
exactly **4** in the new capability-notes file — its four perturbation controls — while its fifth,
which asserts the source is pristine between tests, correctly still passes. That split is what
distinguishes controls that depend on the perturbation from controls that would fail for any
reason. The no-op-edit check was separately verified by making one control's replacement
identical to its original and confirming the named failure. Full suite 406 passing, validator
unchanged at 17 P2 advisories and Tier 0 5844/6144 bytes.

*The transferable finding, and it is about the checkpoint rather than about this item.*
`repeated-work.md` asks whether a repeated action should become a tool. It does not ask whether
one already exists, and on this occasion one did, in the same session, committed hours earlier.
**A by-hand count establishes that a procedure is repeated, never that nothing performs it** —
so the search for an existing implementation belongs at the moment the item is written, when the
count is taken. **Amending `conventions/repeated-work.md` to require an owed item to name what
it searched was considered and declined** — one missed search does not carry a convention
change, and the checkpoint stands as written. Two later sessions then duplicated
that implementation without the owed item registering either event, which is the sharper half:
nothing re-reads an owed item against the work that follows it, so an item can be silently
satisfied and still read as outstanding. The nearest recorded relative is the `schema`
dead-code report below, where reading a consumer and grepping one spelling of its producer
produced a claim that was confident, specific and false.

---

<a id="debugging-knowledge-import"></a>
## Debugging-knowledge import, and the test-interpreter repair (2026-09-17)

Two episodes from one session. The first admitted knowledge mined from an operator campaign; the
second repaired the suite that was supposed to be guarding it, and which had been red on `main`
long enough to read as normal.

### The import

The source was a split-grid deflation campaign in an operator working project: eighteen
investigation documents totalling about 1.1 MB, and thirty-five session transcripts totalling
about 1.6 MB, read under an explicit operator instruction to include the transcripts.
`ARCHITECTURE.md` §session-logging permits that as a narrow exception and requires the transcript
be treated as private evidence rather than as canonical knowledge; it was. Extraction staged in
the working project beside the corpus, never in this repository, per
[§validator-not-clearance](ARCHITECTURE.md#validator-not-clearance).

Thirty-five candidates passed the admission test and landed as five commits, one fact class each:
`conventions/diagnostic-rigs.md` with six new `modes/debugging.md` method items; the batch-script
facts; the QUDA autotuning facts; the QUDA development facts with one memory-leaf addition; and
`machines/perlmutter/communication-defects.md`.

*What was rejected, which is the half that stops the next session re-litigating.* Every campaign
timing, speedup ratio, per-rank memory figure and iteration count — **episode tier** under
[§scope-levels](ARCHITECTURE.md#scope-levels) *and* unpublished measurement under `PRIVACY.md`.
The `1133` corruption defect itself, for the same reason; its method residue was admitted as six
of the new debugging-method items, the defect was not. The split-grid scheme and its cost model,
which describe an unmerged feature branch and are not debugging knowledge. A single-bad-node
episode, whose transferable residue was too thin to carry. And `grep -ci nan` matching a MILC
`EVENANDODD` token, which `conventions/running.md` already covers as the anchor-your-patterns
rule — admitting the token would have put one rule in two places.

*Publishability was decided per class at the moment of import*, as
[§ensemble-numbers](ARCHITECTURE.md#ensemble-numbers) requires: method and mechanism publishable;
vendor-defect mechanism publishable after redaction; campaign measurements out; and of three
borderline single figures, only the vendor PMI byte limit admitted, the two that were measurements
of the operator's own application left out. The two admitted vendor defects carry their variable
and symbol names deliberately — an operator ruling, taken after the first draft had genericised
them, on the grounds that a session meeting either failure needs to grep for the exact string.
Node names, job and ticket identifiers, run-directory names and paths stayed out in every draft.

*One published position was reversed.* `software/quda/internals/autotuning.md` stated that manual
tunecache row removal "is not a handbook-supported selective-invalidation method". The corpus
contains a worked instance: thirty-two placement-sensitive dslash-policy rows identified from
source by their `p2p=` field, stripped, and the resulting run showing exactly those rows retuning
and nothing else, inside the discarded first solve. The sentence now keeps the caution, names the
instance, and states the obligations that come with it. The new fact underneath it is that `p2p=`
is a globally reduced boolean rather than placement, so the key is byte-identical across two
placements whose tuned answers differ — which is why the gap had never been noticed.

*What the checks caught that review had not.* `tests/test_reserved_terms.py` found five uses of
`configuration` where §reserved-terms requires `candidate`, in text written by someone who had
read that section the same session. The validator found a `review_by` on a file whose
`observed_on` carried a version anchor. Both are the case for mechanical enforcement of a naming
rule, and neither was visible on re-reading.

*The transferable finding, and it is about the transcripts.* The distilled investigation documents
carried nearly everything; of the candidates admitted, exactly **one** — that piping a module
command into another command runs it in a subshell, so the environment change is discarded and the
check reports on an environment that was never established — came from the 1.6 MB of transcripts
and from nowhere else. Every other transcript passage that looked like a finding was a restatement
of something a document already owned, usually better. That is one admitted fact per 1.6 MB, against
thirty-four per 1.1 MB, and it is direct support for
[§session-logging](ARCHITECTURE.md#session-logging)'s claim that verbatim transcript is the least
dense form of the knowledge it contains. **It is not an argument against ever reading them** — the
one fact was real, and cheap once authorised — but it prices the exception, and the price is why
the rule is do-not-read-unless-asked rather than read-if-present.

### The test-interpreter repair

The suite was red on upstream `f1876d6`: five failures and seven collection errors, unrelated to
the import. Establishing that took three attempts, and the first two were invalid in ways worth
recording. A `git archive` export of `HEAD` compared against the modified tree appeared to show one
extra error — an artifact of the export lacking the agent sandbox's unreadable `.mcp.json`
placeholder, which `shutil.copytree` dies on. A hand-made copy of the modified tree then appeared
to show a different extra failure — an artifact of that copy excluding `.claude` and `.agents`, so
the validator correctly reported the frontend skills missing. **Only the third comparison, with
identical exclusions on both sides, was evidence**; it showed the two trees byte-identical in
outcome, and so the import introducing nothing.

*The cause was one thing.* `tools/run-validator` has never invoked the validator through
`sys.executable`; it goes through `tools/select-python`, which probes for an interpreter carrying
the caller's declared modules, including module-provided ones. The suite never adopted that
contract: eleven test files subprocessed dependency-carrying tools with `sys.executable`, and seven
modules imported `jsonschema` in process. PyYAML was present on this machine and `jsonschema` was
not, which is exactly the seven. The rule the two cases differ by is now stated in
`tests/support.py`: inside a tool already launched through `select-python`, `sys.executable` is
correct, because it inherits a dependency set something established; inside a test it is not.

*What the repair was worth: 341 collected tests became 414.* The seven unloadable modules had been
hiding seventy-three tests, and among them three genuinely broken call sites — `test_slice0.py`
invoking the validator through a bare `python3`, which on this system is 3.6 and too old to parse
the file at all, the precise thing `run-validator`'s own comment warns against. A fourth un-adopted
copy of `handbook_copy_ignore` was found in `test_propose_change.py`; `tests/support.py`'s comment
already recorded that three near-identical copies existed before the helper was extracted, and this
was one the extraction missed. **A collection error is not one failure. It is an unknown number of
tests that did not run**, and nothing in a summary line distinguishes the two.

*The guard was made to fail on purpose, and that is what caught the defect in the guard.* Run under
an interpreter lacking `jsonschema`, `interpreter_for` and `require_importable` skip loudly rather
than falling back — a fallback reinstates the original defect wearing a different error message —
and the first version printed its banner **seven times**, once per module, because several test
modules load `support.py` through `spec_from_file_location` and each got its own copy of the
module-level dedupe state. Seven repeated banners is the cry-wolf failure `conventions/running.md`
names, not a loud warning; the registry now hangs off `sys`, the one object guaranteed shared, and
the banner was verified to appear exactly once. `run_suite`'s new fail-on-skip branch was exercised
directly against all three outcomes rather than assumed, because the degraded run genuinely reports
`OK (skipped=7)`, which reads as success to anything checking only a return code.

*The transferable finding.* A permanently red suite is the cry-wolf failure applied to the one
instrument that would otherwise catch a regression, and it had been red long enough that its
redness carried no information — which is how three real defects sat inside it unnoticed. The
mechanism is worth separating from the moral: nothing here failed to try. The suite ran, reported,
and was read; what it reported was a missing module, and a missing module reads as an environment
problem rather than as an unexercised check. **An environment-shaped failure message is the most
effective way to make a real defect invisible**, because it invites exactly one response, which is
to ignore it.

*What is owed rather than done.* Both conventions the repair establishes are held by habit alone —
nothing prevents the next test from reaching for `sys.executable`, or for a bare `ignore_patterns`,
and a reintroduction passes on any machine whose default interpreter happens to carry the
dependency. Recorded as `ROADMAP.md` X.4. The suite already enforces two naming conventions this
way, in `tests/test_reserved_terms.py` and `tests/test_role_not_index.py`, so the shape exists.

*Scope, stated rather than implied.* The stdlib-only `sys.executable` call sites were deliberately
left alone; only the five tools with third-party imports are in scope, plus three legitimate uses —
a fixture shebang and two assertions about what the session-logging installer pins. The suite was
verified green under the interpreter `select-python` selects and loud under one that fails its
requirements; it has not been exercised on a machine where **no** satisfying interpreter exists,
so the skip path is proven by construction and by the negative test, not by that environment.

## Tuning and QUDA-development import from the same campaign (2026-09-17)

A second pass over the corpus the debugging import had just finished with, run the same day, at the
operator's request and again with the transcripts explicitly in scope. The question was different —
tuning practice and QUDA/MILC development knowledge rather than debugging method — which is the only
reason a second pass over an exhausted corpus was worth anything.

Seven candidates landed as three commits, one fact class each: the QUDA device-memory internals leaf
with pointers from the staggered-memory and eigensolver leaves; the new MILC development leaf; and
three tuning-practice rules across `conventions/diagnostic-rigs.md`, `conventions/measurement.md`
and `modes/tuning.md`. Extraction staged in the working project beside the corpus throughout.

*What made them admissible at all, given the standing deferral.* `ROADMAP.md` parks split-grid
deflation solver knowledge, and the corpus is a split-grid campaign, so the governing question for
every candidate was whether it survives without the branch. Each source claim was therefore verified
against upstream `develop` — `quda f2df42ac4`, `milc 6b9b8a0` — rather than against the operator's
checkout, and only claims present there were admitted. That check paid for itself immediately: the
pooled allocator, the `computeEvals` grow, the one-field-at-a-time deflation space and the duplicate
MILC link-load file are all upstream behaviour, reproducible by anyone with no access to the branch,
while `tol_cycle` — the parameter that turns a restart tolerance into a cycle count — exists only on
the branch.

*The substantive result is a pair, not a fact.* QUDA's pool charges a live allocation the whole
reused block, which the device counter includes and a field total does not; and every allocation is
rounded to the driver's granularity, which the counter excludes because it records requested bytes.
The two run in opposite directions, so the counter is neither an upper nor a lower bound on what the
driver holds, and a residual between a computed total and a measured high-water mark is not
automatically an error in the field formulas. Neither half is useful alone: one would have read as a
reason to distrust the counter upward, the other downward.

*A judgement call worth recording because it will look like an omission.* The band rule in
`diagnostic-rigs.md` — that a knob reaching the behaviour under test only through an integer-valued
comparison has reachable settings that collapse into bands — came from a real four-point fit, and it
is stated with **no worked example**. Naming the parameter it came from would send a reader on stock
QUDA looking for cycles that do not exist there, which is the parked dependency re-entering through
an illustration rather than through a claim. The rule loses concreteness and keeps its
independence; that was the trade, and it was deliberate.

*What was rejected.* Every campaign timing, speedup, iteration count, memory figure and node-hour —
episode tier, and unpublished measurement. The split-grid cycle mapping and every `tol_restart` band
figure, per the deferral above. Split-grid iteration reporting, whose generalisable residue could not
be stated without describing the unmerged orchestrator. The rank-order placement protocol, because
`conventions/measurement.md` already owns that fact and the corpus case differs only in the shared
setting being chooseable rather than constraint-imposed — at most a clause, and admitting it would
put one rule in two places. The campaign's Python tools, of which the pool simulator is the most
generalisable, deferred as a `prefer-a-tool` decision rather than admitted. And retained-mapping
caches as a memory-accounting term, deferred because `machines/perlmutter/communication-defects.md`
already owns those variables as a correctness matter and a second framing would split one object
across two leaves.

*The transcript finding reproduces, and that is the point of recording it again.* The debugging pass
reported one admitted fact from 1.6 MB of transcript against thirty-four from 1.1 MB of documents.
This pass asked a genuinely different question of the same transcripts and admitted **none** from
them: every candidate was carried by an investigation document and verified against public source.
Two passes, two fact classes, one shared conclusion — which is stronger evidence for
[§session-logging](ARCHITECTURE.md#session-logging)'s do-not-read-unless-asked rule than either pass
alone, because the obvious objection to the first result was that it asked the wrong question.

*Two errors caught in drafting, both by checking rather than by reading.* A claim that the MILC-facing
QUDA header includes `quda.h` inside its own `extern "C"` block was wrong — it includes it before
opening that block, and `quda.h` supplies its own linkage. And the trim hazard on `computeEvals` was
stated in the corpus as six deflated Krylov solvers; upstream `develop` now has seven. Both were
one command to check and neither was visible on re-reading the prose.

*Scope, stated rather than implied.* The leaves record mechanisms, not magnitudes; the only measured
quantity admitted anywhere is a 2 MiB allocation granularity, labelled `[observed]` and flagged as a
driver property rather than a QUDA constant. The pooled-reuse and granularity terms have **not** been
separated by experiment — they were derived from source and from a reconciliation between computed
totals and measured high-water marks, which cannot attribute a residual to one alone. And two of the
admitted items correspond to repairs the campaign itself has deferred on blast radius, so the
handbook now records mechanism and repair hazard for changes nobody has made; a session that picks
either up should check the leaf against what it actually finds rather than trusting it.

*What is owed.* `modes/tuning.md` grew by about 800 bytes, on a Tier-1 document already at 13 KB
against P1's 10–15 KB budget for the whole tier. The addition was accepted because a gate on whether
a search starts is useless if it only loads once someone goes looking for it, but the mode document
is now the obvious candidate if Tier 1 has to be cut.

<a id="trial-versus-production"></a>
## The trial-versus-production rule, and why the existing one never fired (2026-09-18)

*The episode.* A tuning session working a staggered-MG campaign divided a trial's setup cost by
its total cost, obtained a share in the high nineties, and reasoned forward from it: *so
solve-side candidates cannot matter.* The trial ran a handful of solves per setup. The share was
arithmetically correct and described the instrument. The operator identified it immediately, and
noted this was not the first time the distinction had been litigated — which is what moved the
response from a correction to a handbook change.

*The forensics, which decided where the fix went.* The rule already existed. `playbooks/tune-solver.md`
§5 said "use the production `N`, not the number of solves in a convenient test"; `modes/tuning.md`
§1 and `software/quda/solvers/staggered-multigrid/tuning.md` gate 1 both required a declared solve
count. All three were loaded in that session and the error happened anyway. So the defect was not a
missing rule but a **placement** one: the rule was stated once, as an input to declare at gate 1,
with nothing guarding the point of use three gates later where a share is actually computed. A rule
that fires only at the start of a procedure does not survive the middle of it.

*A second finding, from the same audit.* The regime vocabulary — setup-dominated, mixed,
throughput-dominated — already existed in `staggered-solver-selection.md`, imported at Stage 3 and
recorded in the Stage-3 entry above. It had never propagated out of the leaf that chooses **between
solver families** into the conventions, the mode documents, or the MG tuning gates, so a session
tuning one solver never met it. Propagation, not invention, was most of the work.

*The first draft was wrong and was rejected.* It required a declared production solve count before
tuning could start. The operator rejected that: it would tax every campaign setup, and it is wrong
about exploratory tuning, where the regimes are an **output** of the measured crossovers rather than
an input. The accepted form leads with the purpose of a trial — a cheap instrument for pricing the
terms of a cost model — and handles the unknown case by reporting `C(N) = I + N·R` and the crossover,
which is strictly more informative than a winner and needs no declaration at all. `ARCHITECTURE.md`
§7.1a carries an explicit clause saying an agent that blocks on the number has misread the section;
`ROADMAP.md` §6 records the rejection so a future session does not tighten it back.

*Acceptance evidence.* Nine files: `ARCHITECTURE.md` (§7.1 mode sketches, new §7.1a, one §1.4
decision row), `ROADMAP.md`, `conventions/measurement.md`, both work-mode documents, the MG overview
and its tuning leaf, plus `tools/amortize-cost.py` and `tests/test_amortize_cost.py`. The harness
reported 9 changed files, indices current, 669 references resolved, 422 tests passing, Tier 0
unchanged at 5844/6144 bytes and developer documents at 196479/200000.

*The tool is the half with teeth, and it was made to fail on purpose.* `amortize-cost.py` reports
pairwise crossovers with **no** solve count supplied, and reports shares, per-solve costs and
rankings **only** at counts it is explicitly given; there is no default and none is inferred. Per
[§decisions-operation](ARCHITECTURE.md#decisions-operation)'s rule that a new tool is not trusted on
a passing run, `--solves` was perturbed to default to a small count — reintroducing exactly the
defect — and 2 of its 7 tests failed, including the behavioural one rather than only the source-text
assertion. Restoring passed all 7.

*A privacy defect caught in the hand pass, not by the harness.* The first version of the test
fixture used a real campaign's measured setup total, solve total and node count as its example
inputs. Under [§ensemble-numbers](ARCHITECTURE.md#ensemble-numbers)'s sharp filter those are
measurements we made rather than published properties of an ensemble, and they would have been
irreversible in a public repository. They were replaced with synthetic round values that exercise
the same property — a setup share that is dominant at a small solve count and a minority at a large
one — at no cost to the test. The mechanical checks passed both before and after, which is the point
of the harness ending by naming the categories it cannot decide.

*Scope and what is owed.* The three regime names are reused from the existing leaf rather than
coined, so nothing needs refitting. No numerical band was added anywhere. The MG gate-1 claim that
multigrid has the widest one-time-to-recurring ratio of the three staggered solvers is a structural
statement about what setup builds, not a measured ratio, and is deliberately unquantified. Still
owed: the working-directory analysis that triggered this still frames its candidate ordering off a
trial-derived share and should be re-cut against the new rule before anyone acts on it; that is
project work under the project's own instructions, not handbook material.

## The suite took minutes because every interpreter start searched a shared filesystem (2026-09-21)

A developer-mode session reported that `tools/run-change-proposal` took about seven minutes on a
Perlmutter login node, which makes an ordinary documentation change impractical. It now takes
**55 seconds**, and the suite alone went from roughly **420 seconds to 49**. Three changes did it;
none of them touched what is tested.

*The dominant cause was an unexamined consequence of an earlier correctness fix.* On 2026-08-28
`--allow-module-load` was added because the validator could not run at all: the only interpreter on
`PATH` carried PyYAML but not `jsonschema`. That entry checks the validator returns identical
results under 3.11, 3.12 and 3.14, and says nothing about cost — reasonably, since the alternative
was a tool that did not run. But a `module load` injects `PYTHONPATH` entries, and on this machine
they were `/global/common/software/nersc9/numba-cuda-580-patch/patch` and `/opt/nersc/pymon`. Both
exist to place `usercustomize` / `sitecustomize` hooks, which Python imports at every interpreter
start, and both sit on a shared filesystem that Python then searches ahead of everything else on
every import. Measured over three rounds, the validator took **1.26 s with `PYTHONPATH` unset
against 3.38 s with it** — 2.7x, paid once per subprocess. `tools/select-python` now drops those
entries, but only after proving with that same interpreter that the caller's declared requirements
still import without them; a caller that declares nothing keeps whatever it was given, because a
bare version check passes regardless and would be dropping the path untested. One module through
the dispatcher went from 43 s to 13 s.

*This repository cannot be harmed by that drop, and the check is recorded so a later reader need
not redo it.* Every import across `tools/` is stdlib or one of `yaml`, `jsonschema`, `tomli` — all
declared requirements the probe tests — and nothing imports numba, CUDA or the site monitor. The
monitor's removal is the stronger form of a decision already taken: the dispatcher has exported
`NERSC_PYMON_DISABLE=1` since 2026-08-17, after PyMon appended MUNGE text to otherwise valid
checker JSON. That export stays, and the forced-monitoring regression still covers it, because the
regression turns on the variable rather than on the path. The failure mode if a future tool does
need an undeclared site module is a loud `ImportError`, not a wrong answer; the residual unknown is
that this was measured on Perlmutter only, and the guard is machine-independent by construction
rather than by test.

*The second change was the validator parsing YAML in pure Python, 3.2 times over.* Profiling put
58 % of its runtime inside PyYAML's scanner, with 266 parses of about 84 distinct documents.
libyaml was present and unused. `tools/validate-knowledge.py` now selects `CSafeLoader` when the
build has it and memoises on document text, which is exact because nothing rewrites a file while a
validation runs; callers mutate what they get back, so the cached object is never handed out
directly. The tool went from 3.69 s to 1.22 s with **byte-identical output**.

*The third was a latent fragility the investigation exposed rather than caused.*
`tests/test_amortize_cost.py` imported `support` without putting `tests/` on `sys.path`, relying on
`unittest discover -s tests` to have done it. It was the only one of the fifteen modules importing
`support` that did so. Under any invocation naming the module directly it raised
`ModuleNotFoundError` and its seven tests did not run — 416 reported instead of 422 — and inside an
experimental parallel runner it loaded or failed **depending on which modules shared its worker**.
A test result that depends on scheduling is worse than a slow suite.

*A rejected approach, recorded because the reasoning is the transferable part.* The session first
built a parallel runner splitting modules across workers, with the modules that rewrite real files
through `PerturbationMixin` held back to a serial phase. Measured back to back it was **slower** —
280 s against 100 s — for two reasons that outlast the experiment: the perturbing modules cannot
overlap anything, and cost hints taken from in-test time do not predict wall time, which is
dominated by subprocess latency. The comparison was also confounded, since runs issued directly did
not pay the `PYTHONPATH` penalty that runs through the dispatcher did. It was removed. What remains
useful is the measurement behind it: the suite makes **322 subprocess launches accounting for 95 %
of its wall time**, so at about 0.056 s per interpreter start roughly 18 s is a floor for the
current test design, and the way past it is fewer launches rather than more workers. Merging test
modules would not help at all — all 34 already import in one process, in 0.6 s.

*Still owed.* Two further reductions were identified and deliberately not taken: 132 launches of
`gpu-profile-summary.py` costing about 20 s could largely move in-process, and `select-python`'s own
7 invocations cost 11.8 s because each re-runs module discovery. The first trades away testing the
CLI as a program, which is the same isolation `propose-change.py` deliberately keeps for the
validator; the second needs a cache whose staleness would fail confusingly. Both were judged to cost
more than the remaining ~20 s is worth, and neither is blocked if that judgement changes. The suite
step also reports only `unittest`'s internal timing, which is why a fourfold environmental swing
read as a constant seven minutes and cost a long investigation to see through; giving it a
wall-clock line is a cheap thing a later session should do.

## 2026-09-21 — Staggered-MG device memory model: investigation, five refuted repairs, no fix

**Trigger.** A campaign measured `endQuda Device` 19.4% above `mg-fit` at 0.06 fm on a
four-level hierarchy the tool rated inside its envelope. The operator rejected a refit and
asked for a cause.

**What was established.** The model under-predicts four-level runs and over-predicts
three-level ones, reproducibly, on an independent 0.09 fm campaign at the model's own anchor
revision: 16 candidates, 54 trials. Neither direction lies inside the published
`rms 3.9%, maximum 10.7%`. The three-level error is worst at `nvec_1` outside the fitted 64.
Six source-exact allocation facts came out of it and are recorded in
`software/quda/internals/staggered-mg-setup-allocation.md`; a seventh, reconstruct forcing a
gauge copy in the KD build, is in `milc-gauge-reconstruct.md`.

**Five repairs were proposed, implemented and refuted by test.** Recorded so they are not
re-attempted:

1. *KD-build transients.* The KD inverse build co-allocates four KD-sized fields where the
   model counts one. Fits the four-level shortfall at 0.09 fm almost exactly, but the model is
   constant across those candidates, so the agreement does not discriminate it from any
   other constant of similar size. Unresolved rather than wrong.
2. *A complete-hierarchy resident phase.* Implemented. It is the **smallest** phase, never
   wins, and changes no prediction.
3. *Union of construction cohorts instead of `max`.* Improves three-level, makes four-level
   worse (rms 8.9% to 11.5%).
4. *Setup workspace scaling with `n_vec_batch`.* Refuted directly: the `nvec_1 = 24` (batch 1)
   against `nvec_1 = 32` (batch 16) pair differs by 906 MiB where the hypothesis needs ~12,500.
5. *Block-orthogonalisation workspace.* Refuted from source — it allocates nothing.

**What was not established, and matters most.** Three fitted constants — `setup_ws`,
`copy_factor`, `cg_equiv` — each exceed the field inventory that can be counted from source,
by 5.8x, 2.8x, and an amount the leaf already flags as a lower bound. A mechanism was
proposed (QUDA's pooled `device_free_` never decrements the device counter, so the counter
reports retained blocks rather than co-residency) but **never tested**, and it should not be
repeated as a conclusion. The discriminating experiment is one short run with
`QUDA_ENABLE_DEVICE_MEMORY_POOL=0`, where frees reach the driver and the counter becomes the
instantaneous high-water the model actually predicts. Prediction on record: at 0.09 fm,
`nvec_1 = 64`, `b1 = 4 4 4 6`, the figure should fall from about 24 GiB to about 16.

**The one change that improved the model was tried, and it breaks the calibrated regime.**
Replacing `setup_ws` with its source-counted value (ten fields per right-hand side,
batch-scaled, `3,072 B` per site against the fitted `17,787 B`) takes three-level mean from
+11.02% to +0.22% and rms from 15.25% to 10.81%, and is inert across the independent
four-level set. On that evidence it looked safe. It is not: in both of the memory leaf's own
published worked examples -- four levels, `nvec_1 = 64`, MMA, on the two largest documented
lattices -- the counted value is small enough that **the winning phase changes from A to B**,
and the device estimate falls by `12.7%` and `11.2%`. Both moves are downward, the
under-prediction direction for a capacity decision, and they land in the regime the published
error was fitted on. Worse, phase A ceasing to win contradicts the standing section that names
phase A the floor at a fixed placement and derives its invariance to level count, aggregation
blocks, coarse near-null counts and MMA -- invariances that are properties of phase A, not of
phase B.

So the `5.8x` gap is not slack in an under-determined parameter. The fitted coefficient is
load-bearing exactly where the fit was validated, and the independent set that looked
indifferent to the change is indifferent only because phase A rarely wins there. A source
count that is right about what the workspace contains and wrong about its size by `5.8x` is
evidence that something else is inside phase A, not a licence to shrink it. Revisit with the
pool experiment, which bears directly on whether a phase total is a co-residency figure at
all; do not ship the counted value as a substitution.

**Method note.** Four structural hypotheses were proposed before the cheapest discriminating
measurement was run, and two claimed results were later found to rest on vacuous tests — a
lint that exited early, and a model that was constant across the candidates being used to
validate a correction. Test the discriminator first.

## 2026-09-21 — A real rule, uncited, was twice reported as spurious; citations are now permalinks

`quda_staggered_geometry.py` and `quda-staggered-memory.py` both reject a first-aggregation
block with an odd extent in any direction. Neither carried a citation. The rule is real:

```cpp
// check if we can safely coarsen the KD op
if (dirac == QUDA_STAGGEREDKD_DIRAC || dirac == QUDA_ASQTADKD_DIRAC)
  for (int d = 0; d < 4; d++)
    if (geo_bs[d] % 2 != 0)
      errorQuda("Invalid aggregation size geo_bs[%d] = %d for KD operator, "
                "aggregation size must be even", d, geo_bs[d]);
```

It is gated on the KD-family diracs, which is precisely why it binds at level 1, where
`ASQTADKD` is the operator `block1` coarsens, and never below it. The tools were right, and
their error wording already mirrored QUDA's.

**It has now been searched for, missed, and reported as having no source twice.** Once on
2026-08-29, caught within the same session. Again on 2026-09-21, caught only because the
operator remembered the rule had been added deliberately and the earlier session's log still
existed. Both searches had `coarse_op.cuh` open — at the long-link rule, which sits about
180 lines below the rule being looked for, in the same file. The second search also reported
three separate greps as exhaustive when each had been truncated by `head` or run against a
glob that omitted `*.cuh`.

**A supporting run was misread as confirming the dismissal.** `staggered_invert_test` with a
first-aggregation block of `3 3 3 6` printed `Transfer: using block size 3 x 3 x 3 x 6` and
`Transfer operator done`, and that was taken as proof QUDA accepts the block. It is not: the
KD check runs in the coarse-operator build, downstream of transfer construction, so the log
lines that were grepped could not have shown it either way. An observation that cannot
distinguish the hypotheses is not evidence for one of them.

**What changed.** Every source-derived predicate in both tools now carries a github blob URL
pinned to the full 40-character hash of the revision the tools model, with a line range, plus
a dated re-verification against the revision the campaigns actually build. Bare `file:line`
citations are the defect being fixed, not the format being extended: between those two
revisions the two `coarse_op.cuh` rules moved by 50 and 56 lines, and a drifted citation
reads exactly like a missing one. The existing `coarse_op.cuh:1217-1220` citation for the
long-link rule was correct at the modelled revision and wrong against the build, which is the
failure mode in miniature. `tests/test_source_citations.py` pins the convention: every QUDA
link resolves to a full commit rather than a branch, both tools cite the revision they claim
to model, and the KD rule is cited by name in both.

**No behaviour changed.** The predicates, their messages, and every exit status are identical;
this commit is comments and tests.

## 2026-09-21 — The 1024 aggregate cap: three corrections and a margin field

The overview's statement of QUDA's aggregate cap was wrong in three ways at once, and the
combination is what let a candidate's margin be misread.

1. **One predicate, where source has three.** Block orthogonalization requires the block
   product to be not `1`, even, and at most `1024`. Only the last was documented.
2. **The requested block, where source uses the executed one.** The page said the cap binds
   "the product of the requested block extents", three lines after saying that the requested
   `geo_block_size` is not necessarily the executed one. A requested product above `1024` is
   not by itself illegal: `4 6 6 8`, product `1152`, aborts where the local `t` extent is `48`
   and passes where it is `24`, because the `t` block halves to `4` and the executed product
   is `576`. Screening the requested block rejects candidates QUDA would run.
3. **The first aggregation, where source binds every one.** `Transfer::reset` calls block
   orthogonalization for each aggregation transfer, and returns early for the three KD types —
   which is also why "optimized KD requires unit geometric block volume" and "an aggregate may
   not be `1`" are not in conflict, a pairing the page stated without reconciling.

**The mechanism behind the original misreading is a name collision in QUDA.** Two different
quantities are called `aggregate_size`, in errors that both say "aggregate size": block
orthogonalization's bare geometric product, which the cap binds, and the transfer
constructor's product times the fine colour and spin factors, which bounds `nvec`. The
decomposition tool already named them apart, as `block_volume` and `aggregate_space_capacity`,
but reported both at every level and said which the cap binds nowhere. A four-level candidate
was recorded as `∏block1 = 256 <= 1024` when its first-aggregation block volume was `1024`,
exactly at the cap; the `256` was the second aggregation's space capacity. It stayed legal, so
nothing failed — only the margin, from an apparent 75 percent headroom to none.

**The fix is a field, not a sentence.** Each level now reports `block_volume_cap` and
`block_volume_headroom` next to `block_volume`, and nothing comparable next to
`aggregate_space_capacity`, so the substitution that produced the error has no shape to take.
On that candidate the first aggregation now reads `block_volume_headroom: 0`. The cap also
moved into a named constant beside its permalink rather than appearing as a bare `1024` in a
comparison.

**Method note.** The perturbation checks that this handbook requires of a modified tool were
briefly fooled by stale bytecode: a `sed` edit of `1024` to `2048` is byte-for-byte the same
length, and the `__pycache__` entry outlived the restore, so a suite run reported failures
against a file that was already correct. Clear `__pycache__` between perturbations, or the
procedure that exists to catch vacuous tests can manufacture spurious ones.

## 2026-09-24 — A launcher that followed the handbook's own recipe died at launch

A campaign launcher, written fresh against `conventions/batch-scripts.md`, resolved its job
directory with the leaf's recipe of the day: the scheduler's submission-directory variable,
falling back to `dirname "$0"`. The same leaf required the working-directory directive, and the
campaign's procedure submits by absolute path from its root, so the variable named the root and
the directive named the trial. The launcher's own first assertion fired — exactly as written —
ten seconds into a queue wait of about two days. Nothing after it ran.

**The handbook was the root cause, in three layers that each inherited the gap above it.**

1. The leaf's §"The script's own directory is not `$0`" was written against a spool-copy
   incident and gave the submission-directory recipe; its §"Directives and submission" was
   written against an inherited-cwd incident and mandated the directive. The prose between them
   even said the variable "is the submission directory, not the script's". The two were never
   reconciled, and the recipe was the one a fresh launcher copied.
2. `tools/check-batch-script.py` checked that the directive was *present* and never that the
   script honoured it. The launcher passed with zero errors.
3. Step 9 said "stub every external effect" and nothing about the *environment* the scheduler
   establishes. No harness set the submission-directory variable, so the launcher fell through
   to `dirname "$0"` — the harness's own copy — and passed on a code path the machine never
   takes. The campaign harness could not even run this launcher (its modules stub answered on
   stdout where Lmod answers on stderr), so the session built a private one, which shared the
   launcher's assumptions and passed it too.

**What landed.** The leaf now states the invariant — `$PWD` under a pinned working directory,
the variable diagnostic, `$0` the spool copy — and the principle that a launch-time assertion is
the last line of defence, never the first: whatever is decidable before submission is decided
before submission. The checker errors on a location resolved from the submission-directory
variable under a pinned directive (the real launcher now produces that error at its resolution
line) and warns on `$0`. `tools/dry-run-batch-script.py` ships step 9 with the scheduler's
environment modelled — working directory from the directive, submission-directory variable
pointing elsewhere, spool copy for `$0`, job-id variable only, empty environment — and writes a
receipt keyed on the script's hash; run on the real launcher it reproduces the fatal line
verbatim, and the fixture in its test suite does the same. `tools/submission-guard.py` intercepts
the submit command as a `PreToolUse` hook and refuses without a clean checker run and a current
receipt carrying a fired negative; it fails closed, has no override, and acts only in handbook
sessions. Tier 0 says "never submit one its checker and dry-run harness have not passed".

**Two harness lessons rode along.** Stand-ins are confined to the sandbox after an earlier
harness, given a declaration through an unexpanded shell variable, created 375 GB of apparent,
zero-block files under a literal `$`-named directory in a workspace root. And a stub answers on
the stream the real command uses, since a launcher that captures only stderr saw an empty modules
list and reported drift that did not exist.

**Method note.** The submit-time guard is Slice 7's 7.1 landing at a different point than the
roadmap named: the roadmap wrote "before a batch-script write lands", and the incident argued for
the submit command, which is where the queue wait is committed. The write-time guard stays owed.
Codex was first refused rather than guessed at, then admitted the same day once its pre-tool
surface was verified from fact: the Codex hooks documentation (`developers.openai.com/codex/hooks`)
records a `PreToolUse` event configured in `~/.codex/hooks.json` or inline `config.toml`, JSON on
stdin with `tool_name`, `tool_input.command` and `cwd`, exit status 2 with stderr to block, and
per-hash trust granted in `/hooks`; the installed CLI's binary carries the same vocabulary. What
was **not** exercised is a live Codex event in a handbook session, so the guard keys on
`tool_input.command` rather than on the tool's canonical name, and the checker reports `configured`
rather than `enabled` for Codex because trust is the operator's act and is not inferred from
configuration. The operator's campaign-level notification directive (mail on end or failure) was
deliberately *not* admitted: it is a campaign preference, not a durable rule.

## 2026-09-24 — Incident-driven edits must reconcile with the leaf they land in

The launch failure recorded above had a developer-mode cause underneath its handbook cause. The
batch-script leaf's job-directory recipe and its working-directory rule were each written against
a real incident — a spool-copy failure and an inherited-cwd failure — by sessions that each read
the leaf, and neither session's entry mentions the other statement. The contradiction was not
subtle once the two sentences were put side by side; it survived because nobody put them side by
side, and nothing required anyone to.

**Decision.** `modes/developer.md` "While editing" and [§7.5a](ARCHITECTURE.md#developer-obligations)
gain an obligation: an edit made against an incident first lists every existing statement about
the same object in that leaf and the leaves the domain index routes to for the same task, and the
`DEVLOG.md` entry names each and says whether it was confirmed, amended, or deleted. "No other
statement" becomes a claim made after a search, never a default.

**What was considered and not built**, so the next session does not re-derive it:

- *Executed recipes* — every fenced recipe in a leaf marked and run through the checker and
  harness by a validator step. Strongest mechanical guarantee for this failure class; set aside
  for now as a larger tool with its own fixtures.
- *A reconciliation surface in `run-change-proposal`* — print every line in the touched leaf
  and its domain that names an identifier the diff names, for the reviewer to judge, like the
  privacy surface. Set aside with the above; the procedural obligation is what it would feed.
- *Rule identities* — each enforceable rule carrying an ID cited by the checker and verified in
  both directions by the validator. Structural; touches every convention leaf; held for a
  separate decision.

**Applied to itself.** The statements in the handbook about developer-mode editing that this
obligation touches are: P2 (one canonical home; confirmed and cited), `modes/developer.md`'s
"one canonical home per value; other documents should point to it" (confirmed — this is its
within-a-leaf form), and §7.5a obligation 1 on amending `ARCHITECTURE.md` first (confirmed;
followed here). No statement was amended or deleted.

## 2026-09-25 — The runtime environment a MILC/QUDA job carries by default, and why GDR cannot be read from the log

A tuning campaign ran several large multi-node trials with GPU-Direct RDMA off. No check could
notice: QUDA's default is off, the nearest stack record carried no `QUDA_ENABLE_GDR` row for the
launcher to diff against, and the only stack-record rule in the batch-script leaf — diff the
launcher against the stack's `runtime:` block — fires on nothing when the block is silent. Every
sibling stack on the same machine records the variable set to `1`. The operator's direction was
to state the standing runtime settings once, with the reason for each, rather than let the stack
records imply them piecemeal.

**What landed.** `software/quda/runtime-environment.md` (evidence `operator`, with `[source]`
and `[experiment]` clauses inline): the default table — GDR on, GPU-aware MPI exported
explicitly, the reconstruct pair, P2P deliberately unset, sixteen OpenMP threads only when more
than sixteen CPUs are requested per rank, deterministic reduce unset, and, added at review as
operator logging practice for MPICH environments, `MPICH_ENV_DISPLAY=1` and
`MPICH_OFI_NIC_VERBOSE=2` — with the machine exceptions and the rule that a run records every
entry set or deliberately unset. Its second half is the
verification fact found while the campaign tried to confirm the setting: in `comm_peer2peer_init`
every rank-0-gated announcement tests the `Communicator::rank` member, initialised to `-1`, which
the QMP backend never assigns, so under `QUDA_QMP=ON` the `Enabling GPU-Direct RDMA access` line
is dead code at any verbosity; the tune-key config string is built from the same flag and carries
`gdr=1` and, through the GDR-only `+4`, `p2p=7`. A two-node rig with GDR off and on, twice each,
confirmed both halves. The linked-MILC MG stack record gains two `unrecorded` runtime rows and a
scope limit, on the operator's statement that the validation run was intended to set both
variables but its environment was not captured. Pointers from the batch-script leaf and the
autotuning leaf; a routing line in the QUDA README; `ROADMAP.md` X.6 owes the checker note.

**Publishability.** The operator cleared the two-node GDR measurement (order ten percent at a
small local volume) as a machine figure; it is stated as a lower-bound-class datum and not as the
production effect. No campaign identifier, node count or allocation figure travels.

**Reconciliation under §7.5a obligation 11.** Existing statements about these objects:

- `conventions/batch-scripts.md`, "diff the launcher against the stack's `runtime:` block" —
  **confirmed**, and **amended** with the silent-record case and the pointer.
- `conventions/batch-scripts.md`, the thread-count-versus-CPU-count arithmetic (item 4 of the
  wrapper section) — **confirmed** as a distinct rule; the leaf says both bind.
- `software/quda/internals/autotuning.md`, policy keys append P2P/GDR/NVSHMEM state —
  **confirmed**, and **amended** to say the suffix is the verification of the setting.
- `software/quda/internals/milc-gauge-reconstruct.md`, the reconstruct pair and its defaults —
  **confirmed**; the leaf points at it and restates no value.
- `machines/frontier/stacks/*/notes.md` and `stack.yaml`, `QUDA_ENABLE_P2P=0` as part of the
  validated environment — **confirmed**, and carried into the leaf as the machine exception to
  "leave unset".
- `machines/perlmutter/stacks/milc-cuda13-quda-wilson-flow-2026q3`, `OMP_NUM_THREADS: 32` at 32
  CPUs per rank — **confirmed as recorded**; the leaf names it as the equal case the thread rule
  warns against and says the correctness validation stands.
- `machines/deltaai/notes.md` and `machines/frontier/notes.md`, GPU-aware Cray MPICH requires
  `MPICH_GPU_SUPPORT_ENABLED=1` — **confirmed**; the leaf adds only "export it explicitly".
- The Perlmutter and DeltaAI stack notes' `export QUDA_ENABLE_GDR=1` lines — **confirmed**; each
  stack remains canonical for what its own run set.
- `conventions/profile-metrics.md`, the traced-A/B arms with GDR disabled — **confirmed**; a
  tracer-inflation fact, not a statement of the default, and untouched.
- `software/quda/internals/rank-placement.md`, `QUDA_ENABLE_MPS` — **confirmed** and untouched; a
  different variable.

Nothing was deleted. No statement in the handbook had said what QUDA's announcement line means,
so the dead-code finding contradicts none; it corrects the campaign's own staged note, which had
assumed the line prints.

## 2026-09-25 — GPU-aware MPI's context on ordinal 0, measured, budgeted, and removable in-process

A multi-node multigrid trial failed a level-0 allocation on device `0` of every node only. The
other three devices per node sat over a gigabyte lower and did not fail. The first telemetry
sample, before any lattice work, already showed the asymmetry. The campaign's first inference —
three sibling-rank CUDA contexts — was **refuted** by a one-node rig (one process per device in
every leg), then **reproduced and attributed** by the same rig on two nodes: GPU-aware Cray MPICH
creates a context on the current device at `MPI_Init`, only when a fabric endpoint exists, and
the linked MILC/QUDA executable adds nothing beyond the probe's surplus. A third rig measured the
remedy: a constructor preloaded into each rank, selecting the device before `MPI_Init`, removes
the sibling contexts at no cost resolvable against a `1.5` percent repeat spread, under GDR, at
two nodes. **At review the operator directed that budgeting be the recommended response and the
remedy be recorded as untested at scale**; the leaf, its summary and every pointer say so.

**What landed.** `machines/perlmutter/gpu-aware-mpi-device-context.md` (evidence `experiment`,
scope `machine:perlmutter`, anchored on the Cray MPICH, CUDA and driver versions): the four
contrasts, the one-node null and why a one-node rig cannot see the term, the per-node budget
rule with the first telemetry sample as its check, the preload recipe inline with its build
shape and `ldd` check, the attachment pitfall (a preload prefixed on the launcher gives the
launcher process a bystander context on ordinal `0`), and the two verification signals. Pointers
from the Perlmutter notes, the rank-placement leaf (whose "cannot be done from the launch
environment" is sharpened to say what cannot and what can), the batch-script leaf's
pre-initialisation sentence, the memory leaf's advisory-band section, and the
`MPICH_GPU_SUPPORT_ENABLED` row of the runtime leaf. A watch item on folding the term into the
calculator's Perlmutter capacity profile.

**Considered and not done.** Subtracting the term inside `quda-staggered-memory.py`'s
`perlmutter-a100-40` profile. The profile is per device and the term is per node, so the honest
form is a per-ordinal verdict, which changes the capacity output's shape; it is a watch item
rather than a silent constant. Shipping the constructor under `tools/` was also considered: it
needs the target's CUDA toolkit to build and cannot be exercised by the suite, so it is inlined
in the leaf, which records the exercise it did receive.

**Publishability.** The operator cleared the machine measurements (about `416` MiB per context,
`1248` MiB per node at four ranks). No node name, job identifier, pid, or campaign figure travels.

**Reconciliation under §7.5a obligation 11.** Existing statements about the same objects:

- `conventions/batch-scripts.md`, "every rank's pre-initialisation accelerator activity lands on
  the first device ... has to be fixed inside the process" — **confirmed**, and **amended** with
  the Perlmutter mechanism and the pointer.
- `conventions/batch-scripts.md`, the monitor "reports every device on the node" so per-device
  asymmetry is readable — **confirmed**; the new leaf makes the expected asymmetry a check.
- `software/quda/internals/rank-placement.md`, "select the device inside the process, before
  communicator initialisation ... It cannot be done from the launch environment" — **confirmed**
  in substance and **amended**: visibility restriction from the environment cannot, a preloaded
  constructor can, and QUDA's later selection agrees with it.
- `software/quda/internals/rank-placement.md`, "the effect on device memory is unmodelled" for
  peer-to-peer ghost buffers — **confirmed** and untouched; a different term.
- `software/quda/solvers/staggered-memory.md`, the `1.8`-`2.8` GiB whole-device gap and the
  `4` GiB advisory band — **confirmed**, and **amended** to say ordinal `0` carries a per-node
  term the band was not fitted for, and that the calculator does not subtract it.
- `software/quda/runtime-environment.md`, the `MPICH_GPU_SUPPORT_ENABLED` row — **amended** with
  the pointer; the default stands.
- `machines/perlmutter/notes.md`, the rank-binding section — **amended** with the pointer; the
  wrapper's no-accelerator-binding rule stands.
- `machines/perlmutter/communication-defects.md`, the cray-mpich `MPI_Init` node-map failure —
  **confirmed** and untouched; a different `MPI_Init` defect (a size limit on the encoded
  process mapping), not a memory term.
- The validated stack records' `gpu_binding: disabled` rows — **confirmed**; nothing here changes
  what those runs did.

Nothing was deleted.

## 2026-09-25 — Full versus thin multigrid updates, and the MILC set type that decides which one you get

A multigrid trial completed its setup, banked its near-null vectors, and then failed a level-0
gauge allocation on the first solve. The log said `Performing a full MG solver update`; the
handbook's overview had described a thin update as the ordinary post-setup case and said
nothing about what either update allocates or how MILC chooses between them. Reading the
source for this entry found more than the staged note claimed. MILC's fresh-link signal is
sent on the first solve after creation, so an update always happens there. The thin path swaps
fields and mass on the fine and KD operators and rebuilds nothing; the full path rebuilds the
KD inverse while the old one is still held. And the input's `rebuild_type` reaches the solver
**only from a `multimass` set**: for `multisource` and `multicolorsource` sets it is parsed
into a per-set array that nothing copies into the inverter control block. A successor trial had
been prepared on the multisource form and was cancelled unrun once this was known.

**What landed.** The overview's "Reuse, updates, and cleanup" now states the trigger, what each
update does and does not do, the memory consequence, and the set-type rule, with permalinks at
QUDA `00c7ef33d` and MILC `6b9b8a06` added to its sources; its runtime-confirmation item 3 says
the first solve always reports an update line and what a `full` line means when `THIN` was
requested. The inverter-types leaf gains the section on the copy defect and the multimass
recipe, with the `fn_QUDA_MG` timer consequence, and its fallback-default sentence is
completed rather than corrected: it was true for a build without the MG path, and the MG-build
default is `FULL`. The memory leaf prices the full update's KD rebuild as a source-exact
post-setup transient beside its "peak outside every modelled phase" warning. The reconstruct
leaf notes its KD gauge copy recurs on every full update.

**Publishability.** The operator cleared the ensemble memory figures; the entry quotes an order
of magnitude for the transient and the fact of one observed failure, and no campaign figure.

**Reconciliation under §7.5a obligation 11.** Existing statements about the same objects:

- `staggered-multigrid.md`, thin update "changes fields and mass in place where supported and
  resets the staggered KD fields without regenerating all hierarchy state" — **confirmed in
  substance** (it calls `resetStaggeredKD`) and **amended**: it does not rebuild the KD inverse.
- `staggered-multigrid.md`, full update "rebuilds the fine operators and resets or refreshes
  hierarchy state" — **confirmed** and **amended**: the refresh branch is dead in the MILC
  interface, and the KD rebuild's transient is named.
- `staggered-multigrid.md`, "The requested rebuild mode is consulted only when an update is
  required" — **confirmed**, with the addition that the first solve always requires one.
- `staggered-multigrid.md`, runtime confirmation item 3 — **confirmed** and **amended**.
- `staggered-inverter-types.md`, the rebuild-modes table (`FULL`, `THIN`, `CG`) — **confirmed**.
- `staggered-inverter-types.md`, "Without the compiled multigrid path, `ks_spectrum` initializes
  the rebuild choice to this fallback" — **confirmed** as scoped, and **completed** with the
  MG-build default.
- `staggered-inverter-types.md`, the set-dispatch table row for `multimass` (separate single-mass
  inverters at most two masses) — **confirmed**; the recipe rests on it.
- `staggered-memory.md`, "A measured peak can also fall outside every modelled phase" —
  **confirmed** and **amended** with the one post-setup allocation that is source-exact.
- `milc-gauge-reconstruct.md`, the KD build's unreconstructed gauge copy — **confirmed** and
  **amended**: it recurs on every full update.
- `ks-spectrum.md`, the set-type dispatch note ("`multimass` enters ... at most two masses") —
  **confirmed** and untouched; the inverter-types leaf owns the rebuild consequence.
- `runtime-environment.md`, the reconstruct pair — **confirmed** and untouched.

Nothing was deleted.

## 2026-09-25 — `verify_results`: a correctness gate the handbook never mentioned, priced

The handbook did not mention `verify_results`. A campaign's inherited parameter file carried it
`true` in every row, annotated by the operator as a debugging setting, and a run at the
calibration ensemble whose setup completed showed its level-1 pass as the last step before the
first solve: `Nvec` fine temporaries at the sloppy precision, computed to within a few percent of
the telemetry step, setting the pre-solve peak, and leaving the pool full of near-null-sized
blocks that the next, larger request could not use. The operator had already directed that it be
off before any final-result run; the handbook now says why.

**What landed.** In the MG overview: a tunables subsection stating what `MG::verify` checks, that
it runs at every level but the coarsest after the sub-hierarchy exists and again on every full
update, that it aborts on a deviation above tolerance, what it allocates, and the actionable
rule — on for a new hierarchy, build or placement, off where margin or setup timing matters,
fixed across any compared pair; and a bullet in the memory-model list. In the memory leaf: the
term priced with the object layer beside the full-update transient, as a second setup-tail term
the phase model does not carry, with the one observed instance. Sources at QUDA `00c7ef33d`:
the `run_verify` mapping, the call site in `MG::reset`, and the temporaries in `MG::verify`.

**Publishability.** The operator cleared the ensemble memory figures; the entry quotes the
computed order of magnitude at a stated vector count and local volume, and the fact of one
observed instance, with no campaign identifier or figure.

**Reconciliation under §7.5a obligation 11.** Existing statements about the same objects:

- `staggered-multigrid.md`, memory model, "Setup peak can exceed steady-state solve memory
  because null-vector generation, orthogonalization, coarse construction, and optional
  eigensolver work coexist with the partially built hierarchy" — **confirmed** and **amended** by
  the new bullet: verify's temporaries are a further setup-phase coexistence.
- `staggered-multigrid.md`, "Reuse, updates, and cleanup" (class C): a full update "re-runs
  `MG::verify` if enabled" — **confirmed**; the new subsection is what "if enabled" means.
- `staggered-multigrid.md`, "Tunables and hard invariants": the list of major hierarchy controls
  — **confirmed**; `verify_results` was absent from it and is now a subsection beneath it.
- `staggered-memory.md`, "A measured peak can also fall outside every modelled phase" —
  **confirmed** and **amended** with this second term.
- `staggered-memory.md`, the four-level phase table (A, B, C as alternatives) — **confirmed**;
  the new paragraph says the verify pass ends after all three.
- `device-memory-pool.md`, "serves a device request from the smallest cached block that fits"
  and "a free never returns memory to the driver" — **confirmed** and untouched; the fragmentation
  consequence stated here rests on them and points at them.
- `conventions/measurement.md`, the warm-state contract — **confirmed**; the "different
  population" rule for verify on versus off is that contract applied, stated in the overview.

Nothing was deleted.

## 2026-09-25 — Phase D, reported beside the fitted phases and not folded in

A four-level run at the calibration ensemble, at a placement outside the fitted envelope, did
not peak where the memory model said. The model named phase A; the telemetry showed the phase-A
plateau over-predicted by at least twelve percent and the device still climbing through the
level-2 generation, the level-3 build and the eigensolve to a peak with the whole hierarchy
resident, some `7.7` GB above phase A, from which the first solve's full update then failed.
The same run let the fitted setup-workspace constant be compared with the source-exact
workspace for the first time: about five times larger. Both are exactly the open case the
deferred-decision register already named — whether phase A genuinely peaks before the
coarsest eigensolve, or the fitted constant absorbs a near-constant eigenspace term — and
neither can be settled from inside this repository.

**Decision.** The operator directed: report a source-derived post-setup phase D beside phases
A-C, do not fold it into the maximum, comment in the tool that folding is the intended future
change, and put that change on the roadmap for a session with corpus access. This keeps the
locked calibration decision intact — a reported field and a warning alter no predicted value —
while making the failure mode visible to every capacity screen from now on.

**What landed.** `tools/quda-staggered-memory.py`: `mg-fit` emits `detail.post_setup_phase_D`
for four-level hierarchies — the resident set at steady-state counts (the model's own objects,
with the level-3 Y and X sets dropped to their post-build counts as level 2's already are)
plus the width-1 solver workspace, built as the width-1 instance of the MRHS-MG inventory the
leaf had validated to `0.42%` for one topology; coarse solver fields counted at colour
`nvec_(L-1)` and spin 2 reproduce the documented `1475.1875` MiB per-RHS figure exactly, and a
test pins that. A loud warning fires when D exceeds the winning setup phase; `device_gib` is
unchanged in every case, and a test asserts it. Below four levels the field says
`not-modelled-below-four-levels`. Four tests added. The memory leaf gains a "Phase D" section,
the setup-workspace observation as a scoped accuracy note beside the fitted constants, the
loading-run saving bound, and a line in the phase table's discussion. `ROADMAP.md`: obligation
5.5 and the deferred-decision row's interim state.

**What the draft found and had to say.** Run on the calibration ensemble's own placement, the
reported D comes out well **below** the model's phase A, so the inventory alone would not have
flagged the run that motivated it. The measured climb was the pool's retained footprint — the
freed setup workspace, the verify temporaries, each level's build temporaries, and requests too
large for any freed block — which an inventory of live objects does not hold. The field is
therefore documented as a **one-way signal** and a lower bound, in the payload and in the leaf,
and obligation 5.5 names the pool-retention term as part of the fold. A draft that had presented
D as "the phase that run peaked in" would have been the confident wrong answer this handbook
exists to prevent.

**Publishability.** The operator cleared the ensemble memory figures; the leaf quotes the
phase-A miss as a bound, the `7.7` GB climb, the order-of-magnitude workspace comparison and
the `12` GB plateau-to-plateau growth, with no campaign identifier, node count or ledger figure.

**Reconciliation under §7.5a obligation 11.** Existing statements about the same objects:

- `staggered-memory.md`, the four-level phase table and "the model is a maximum over
  allocation phases rather than a sum" — **confirmed** and **amended**: a fourth candidate is
  reported beside the three.
- `staggered-memory.md`, "A measured peak can also fall outside every modelled phase ... the
  model under-predicts" — **confirmed**; phase D is that case made computable, with its limit.
- `staggered-memory.md`, "`setup_ws = 17,787 B` per fine local site ... fitted" — **confirmed**
  as the fitted value, and **amended** with the scoped observation that it far exceeds the
  source-exact workspace; the constant is not changed.
- `staggered-memory.md`, "The floor at a fixed placement is phase A" — **confirmed** as a
  floor; the observation shows phase A is not always the peak, which the section never claimed.
- `staggered-memory.md`, "A loading run and a generating run are not the same capacity
  problem" — **confirmed** and **amended** with the upper bound on the saving.
- `staggered-memory.md`, "MRHS-MG: marginal slope only" and its `1475.1875` MiB figure —
  **confirmed**; the width-1 workspace is its instance and the test pins the agreement.
- `staggered-memory.md`, "The device counter carries two systematic corrections" and the pool
  leaf's smallest-cached-block and no-return rules — **confirmed**; the one-way reading rests on
  them.
- `staggered-mg-setup-allocation.md`, ten fields per right-hand side at batch width 16 —
  **confirmed**; the observation rests on it.
- `ARCHITECTURE.md`, the "Calibration accuracy versus refits" decision — **confirmed**: a
  reported field and a warning are the exempt class, and no fitted constant moved.
- `ROADMAP.md`, the deferred decision on a retained validation set — **confirmed** and its
  interim state **amended**.
- `staggered-multigrid/tuning.md` gate 3, "screen legality and capacity as two questions" —
  **confirmed** and untouched.

Nothing was deleted.

## 2026-09-28 — Vista onboarded from TACC documentation

A developer-mode session started on a Vista compute node found `tools/detect-machine.sh`
reporting `unknown`. Vista was onboarded as needed, outside the Frontier → DeltaAI → Aurora
order, which it does not disturb. It moves no schema axis: Slurm and NVIDIA again, and the
CPU-plus-GPU split already exists on Perlmutter.

**What the profile rests on.** Every value is `evidence: docs`, from TACC's Vista user guide
and its Good Conduct policy. Live queries informed choices but are not evidence in the
profile. They showed the `gh`, `gh-dev`, `gg` and `gb` partitions, one 72-core socket on a GH
node, and a memory-only NUMA node of about 95 GiB beside host memory, consistent with the
guide's statement that CPU and GPU memory are separate NUMA nodes.

**Deliberately left out.**
- The `gb` partition. It exists in the live scheduler, but the Vista guide does not describe
  it. The only Grace Blackwell text on the site belongs to another system. Populate from
  fact, not anticipation.
- Live queue limits. The guide defers to `qlimits`, which is not on a compute node's `PATH`.
  The QOS query failed with the sandbox's address-family signature, so the profile records
  the documented table and names `qlimits` as the live source.
- `scheduler.node_local_tmp_variable`. `SLURM_TMPDIR` was unset inside a job, but the agent
  sandbox rewrites `TMPDIR`, so harness environment and job environment could not be told
  apart. The field stays absent, meaning unestablished, rather than `null`.
- `profilers:`, never established.
- Accelerator telemetry. The sandbox exposes no `/dev/nvidia*`, so `nvidia-smi` could not
  reach the driver. That is the sandbox, not the node.

**Two discrepancies in the source, and how each was resolved.** The guide calls the GPU an
"H200", while the part it describes (96 GB HBM3 in a GH200 superchip) is the H100-class
Hopper GPU. The profile records the architecture, which is what builds consume, and a comment
records the naming. The guide also gives GH host memory as 120 GiB in prose and 116 GB in its
specification table. The profile takes the table.

**The launcher was not overridden.** TACC documents `ibrun`. A machine profile may override
`parallel_launcher`, but the dry-run harness stubs that name with `srun`'s `--overlap` step
semantics, so the override would model `ibrun` with unestablished rules and stop stubbing
`srun`. The gap is recorded as obligation X.7. A test pins the absence of the override.

**Detection** matches `vista.tacc.utexas.edu` and any `*.vista.tacc.utexas.edu` host, login
and compute alike. A `TACC_SYSTEM` check was rejected: the variable is set on every Vista
shell, and the existing detector tests neutralise only `NERSC_HOST`. They would therefore have
reported `vista` for DeltaAI and Frontier hostnames whenever the suite ran on Vista.

**Pre-existing failures found, not caused.** On this machine `test_gpu_profile_host_samples`
and `test_gpu_profile_query_guard` fail (11 failures, 4 errors) at unmodified HEAD. The
selected interpreter links SQLite 3.34.1, and the tool's `AS MATERIALIZED` CTE needs 3.35.
Not addressed here.

**Reconciliation (§developer-obligations item 11).** This is not incident-driven, but the
existing statements were checked. `ARCHITECTURE.md`'s directory tree already lists `vista`
among machine names — **confirmed**. `test_slice1.py`'s node-type resolution check covers
DeltaAI and Frontier as single-type machines and Perlmutter as multi-type — **confirmed**.
Vista is multi-type and carries its own explicit-declaration test. Nothing was deleted.

## 2026-09-28 — Vista needs a module-provided Python before the agent starts

Earlier the same day, the operator found that on Vista neither session logging nor the
submission guard could be installed until `gcc/15.1.0 cuda/12.9 python3` was loaded before
the agent session started.
Module metadata supplied the mechanism. `python3/3.11.8` is available only under the `gcc`
branch of the Lmod hierarchy. TACC's default modules load `nvidia` and only try to load
`python3`, so that attempt fails without an error and leaves the system Python 3.9.25, below
the handbook's minimum. The guard's runner may discover module interpreters, but discovery
cannot see a module that the loaded compiler hides. This was tested rather than assumed: a
subshell with `module purge; module load TACC` (loaded `nvidia/24.7`) ran `tools/select-python
--allow-module-load --require yaml`, which probed and rejected only `/usr/bin/python3`.
The Claude session logger itself is bash and `jq`, so Python is needed for the checker, the
installer and the guard, not for logging.

Reconciliation (§developer-obligations item 11), `machines/vista/notes.md`:
- "TACC recommends the most recent NVIDIA compiler and OpenMPI modules" — **confirmed**. The
  new section says that loading `gcc` for Python displaces `nvidia` in the inherited shell,
  and that a build loads its own compiler.
- "Exact module versions belong in a validated stack, not in the profile" — **confirmed**.
  The pinned `gcc/15.1.0` is the tested launch prerequisite for the handbook's tooling, not
  a build toolchain. `gcc/15.1.0` alone exposes `python3`, but the operator's tested line is
  what is recorded.
- `machine.yaml` `build_environment` — **confirmed**, untouched. It names module families,
  not a launch prerequisite.
Nothing was deleted.

## 2026-09-28 — Vista refuses batch submission from compute nodes

**Observations.** An agent session inside an `idev` session on a `gpu-gh200` node ran the
submit command bare, with an absolute script path. The script had a current checker pass and
dry-run receipt. The command printed only a site notification that it is unavailable on
compute nodes. The operator then ran the same command in their own shell in the same session,
through a `!`-prefixed command. Earlier in that session such a command had seen the GPU that
the agent sandbox hides, which places it outside the sandbox. It was refused identically. The
operator's submissions from a login node were accepted. Queue queries worked from the compute
node.

**Filing.** A user-mode inbox proposal filed it first. After the second observation, the
operator directed that it be admitted as a reproduced rule rather than an incident. It went
into `machines/vista/notes.md` as a section with an inline `[reproduced ×2]` tag, following
that leaf's Python-prerequisite precedent. `machine.yaml` was not used: its record is
`evidence: docs`, and the fact is observed, not documented. Both observations come from one
node in one `idev` session, and the tag says so. TACC's Vista guide shows submission from a
login node but does not state the restriction.

Reconciliation (§developer-obligations item 11):
- `machines/vista/notes.md`, "Run agent sessions on compute nodes" — **confirmed**,
  untouched. The new section follows it and states the consequence.
- The same leaf, "A compute-node build is a scheduler job, and therefore requires an
  explicit campaign budget before submission" — **confirmed**. It remains necessary, and the
  new section adds that on Vista the operator submits even when a budget exists.
- The same leaf's summary — **amended** to name the submission hand-off. The generated
  `machines/INDEX.md` row follows.
- The same leaf says TACC *requires* AI-assisted workloads on compute nodes, and
  `machine.yaml` `ai_agent_workloads` says "Must". The Vista guide, re-read 2026-09-28, says
  "strongly recommend". The conduct page was not re-read. **Not amended here**; flagged for a
  separate check.
- `conventions/agent-sandbox.md`, "Retry bare before concluding anything" and "Submission
  usually still works" — **confirmed**. The first observation was a bare retry, and the second
  ran outside the sandbox.
- `conventions/batch-scripts.md`, the ceiling and no-nested-submission rules —
  **confirmed**, untouched.

The promoted inbox proposal was removed (§freshness-model rule 5). Separately, the submission
guard refused an unrelated command whose heredoc *text* named the submit command. It is a
false positive on command content, not a submission, and was worked around by writing the text
from a file.

## 2026-09-28 — First Vista stacks: QUDA milc-cg and MILC ks_spectrum_hisq

Two stacks were built and validated on one `gpu-gh200` idev node, with GNU 14.2.0, CUDA
12.8.93, and Open MPI 5.0.5. QUDA `00c7ef33` descends from the DeltaAI stack commit; MILC
`6b9b8a06` is that commit.

**QUDA `milc-cg`.**
- The complete test suite was built.
- The single-rank dslash, CG, and QIO tests passed, both from the build tree and from the
  install.
- Installed tests failed at first. `GNUInstallDirs` chose `lib64`, while QUDA hard-codes the
  installed run path to `${prefix}/lib`. `CMAKE_INSTALL_LIBDIR=lib` fixed it, and an
  incremental reinstall left every library byte-identical.

**MILC `ks_spectrum_hisq`.**
- The first link failed on OpenMP symbols. The machine option `LDFLAGS=-g`, copied from the
  DeltaAI pattern, replaces the Makefile's `-fopenmp`; `LDFLAGS=-g -fopenmp` fixed it.
- A four-node run of the upstream Vista sample passed. GDR was confirmed from the tunecache
  keys.
- Its correlators match two earlier Vista runs of the same input to the file's printed
  precision. The two references differ from each other by the same amount, and a 1e-4
  negative control was detected.

**QUDA's native multi-node tests failed.** Two 2-node debugging jobs, each with in-job
controls and one variable per leg, established the following:
- The dslash and CG failure (UCX `ibv_reg_dmabuf_mr` on `(cuda)` memory) needs
  `QUDA_ENABLE_GDR=1`.
- It is reproduced by the GDR device-buffer policies 2-5.
- It is absent under policies 0,1 and 10,11.
- Reachability was required from tunecache policy keys. A `--verify false` leg without keys
  was ruled inconclusive, and a prior lean toward the zero-copy policies was falsified.
- Multi-rank `io_test` fails a QIO checksum with GDR on or off, and on `$HOME` and `$SCRATCH`.

Neither failure has a cause. Why MILC escapes the GDR failure is open. Both stacks carry these
results as scope limits instead of omitting them. The runtime UCX was checked with `ldd`: it
is 1.17.0, as built, so the module list's 1.20.0 was not a cause.

Reconciliation (§developer-obligations item 11):
- `software/milc/quda-linkage.md` says the tag is decided by the linker default and must be
  confirmed. **Confirmed.** Vista's GNU link produced `RUNPATH`, the redirectable form that
  leaf anticipates. The MILC stack notes state this and point to the leaf.
- `software/quda/build.md`, "build and install the complete test suite" — **confirmed**,
  untouched. It does not mention the install-libdir interaction, which remains a candidate
  software-level addition. The stack notes carry it with source citations.
- `software/milc/build.md`, machine options come from the current-machine stack — **confirmed**.
  The `-fopenmp` requirement is recorded as a Vista machine option, not as a profile option.
- `machines/vista/notes.md`, "Launch MPI deliberately" (the harness models only `srun`) —
  **confirmed**. The `ibrun` scripts were dry-run with `ibrun` stubbed, which says nothing
  about the launch. ROADMAP X.7 is unchanged.
- The DeltaAI stacks' `LDFLAGS: -g` — **confirmed** as correct there (Cray wrappers). Not
  amended.

The checker and dry-run harness passed every script before submission. The harness needed
`--exclude .claude --exclude .mcp.json` once the shell's working directory was a job
directory, because the sandbox's placeholder files there broke its copy.

## 2026-09-28 — QUDA install library directory, promoted from the Vista stack

The Vista stack notes carried a software-level fact: QUDA installs `libquda_test.so` to
`${CMAKE_INSTALL_LIBDIR}` but hard-codes the installed run path to `${prefix}/lib`, so a
`lib64` libdir breaks every installed test. The source was read at both `b6998853` (the
`build.md` observation commit) and `00c7ef33`, and holds at each. It was added to
`software/quda/build.md` under the complete-test-suite section, with the Vista stack as the
observation.

Reconciliation (§developer-obligations item 11):
- `software/quda/build.md`'s configure recipe sets `CMAKE_INSTALL_PREFIX="$build_dir/usqcd"` —
  **confirmed**. The new paragraph adds the libdir option beside it rather than altering the
  recipe block.
- `software/milc/quda-linkage.md` on the default-prefix install and the duplicate
  `libquda.so` — **confirmed**. It concerns `libquda.so`, which always installs to `lib`;
  unaffected.
- The Vista QUDA stack notes — **confirmed**. They keep the observation and the byte-identical
  reinstall check.

## 2026-09-28 — Submission guard: look-ups exempt, text refusals explained

On Vista the guard refused two commands that could not submit. One was a look-up of the
submit command's name. The other wrote a note whose heredoc text contained the name. Its
reason, "no existing file named on the command line resolves to the script", pointed
nowhere near the cause. The guard treats any token equal to the submit command as a
submission.

**Fix.**
- Exempt only readings that cannot submit: the name as the argument of `type`, `which`,
  `whereis`, `man`, or `command -v`/`-V` (flags before the name are skipped), and the command
  invoked with nothing but help or version flags.
- Check the first *non-exempt* occurrence, so a real submission after a look-up is still
  caught. Before this, the first occurrence was used even when it was the looked-up word.

**Deliberately not exempted.** Heredoc and echoed text stay refused. A heredoc fed to a
shell does submit, and a tokeniser cannot tell the two apart. The refusal now says the line
was treated as a submission because it contains the word, and that text should be written
from a file.

**Tests.** Three tests were added. Both directions were checked on a copy:
- with `is_lookup` forced `False`, the look-up tests fail;
- with it forced `True`, the post-look-up submission test and the text test fail, along with
  every existing refusal test.

The first draft missed `type -a`, and its own new test caught that.

Reconciliation (§developer-obligations item 11):
- `conventions/batch-scripts.md` and `ARCHITECTURE.md` §batch-scripts: "refuses the surface's
  submit command unless ..." — **confirmed**. Every submission is still checked.
- "No override" — **confirmed**. The exemption is not an override: nothing a caller sets
  changes it, and it admits no submission.

## 2026-09-28 — Dry-run harness never copies frontend tooling placeholders

On Vista the harness died in `shutil.copytree` with `Permission denied` on `.claude/*` and
`.mcp.json` inside a job directory. The agent's shell had been standing in that directory,
and the sandbox had materialised its placeholders there. The session worked around it with
`--exclude .claude --exclude .mcp.json`. The harness now always skips `.claude`, `.agents`,
and `.mcp.json`. Version 1.0.1; the guard's minimum stays 1.0.0, because earlier receipts
are no less valid.

**Test.** A new test puts an unreadable `.mcp.json` and an unreadable `.claude/hooks` in the
job directory. It requires a passing positive control and requires that neither is copied.
With the fix removed on a copy, the test fails.

Reconciliation (§developer-obligations item 11):
- `ARCHITECTURE.md` §freshness-model rule 3a, "Extend the ignore list when a frontend adds a
  tooling path" — **amended** to name the two further declarations, the test suite's filter
  and the harness's `TOOLING_NAMES`. Three copies of one list is a P2 cost. A tool cannot
  import the test suite, and a parse of `.gitignore` would couple the harness to Git syntax.
  So the rule instead names every place to extend.
- `conventions/agent-sandbox.md`, "Copy routines need an ignore list ... test suite carries
  one" — **amended** to include the harness and why.
- `conventions/batch-scripts.md` step 9 on the harness — **confirmed**. It does not describe
  copy filtering.

## 2026-09-28 — Vista GDR failure traced to UCX 1.17 + gdr_copy; CUDA 13 stacks validate GDR

The first Vista stacks left QUDA's multi-node GDR test failure unexplained. A day of
zero-allocation diagnosis on one idev node, plus three small jobs, traced it and replaced the
stack.

**The cause.** The GNU 14 / CUDA 12 `openmpi/5.0.5` module carries `DT_RPATH` to UCX 1.17.0.
With the `gdr_copy` transport present, which UCX's default list includes, 1.17 fails to
register GPU memory with the HCA (`ibv_reg_dmabuf_mr ... Invalid argument`). Established one
variable at a time with two ranks over the HCA on one node:
- `ucx_perftest`: 1.17 with `gdr_copy` fails, and without it passes.
- QUDA's dslash with GDR send policies `2,3`: fails with `gdr_copy`, passes without it,
  passes with `UCX_CUDA_COPY_DMABUF=no`, and passes with UCX 1.18 preloaded under the same
  build. Each leg logged the UCX version it loaded.

Matches NVIDIA HPC-X 2.19 known issue for the same error.

**Ruled out along the way, each by a direct probe:**
- missing driver support: `nvidia_peermem` and `gdrdrv` are loaded, and a standalone program
  registered `cudaMalloc` memory with `mlx5_0` through both dmabuf and peermem;
- sub-granule (interior) allocation offsets: six packed buffers all registered;
- CUDA's PCIe dmabuf mapping flag: it is not supported on this platform at all.

**A correction to the first diagnosis.** The earlier debugging notes placed the dslash failure
in the CPU reference implementation. The log reads `Calculating reference
implementation...Tuning...` because the message has no newline; the abort was in the first GPU
dslash.

**Why MILC escaped.** Small test halos fall in UCX 1.17's eager zero-copy band, which
registers the send buffer. MILC-sized halos did not fail, but protocol tables at that volume
showed only host-sourced rendezvous fetches. `gdr=1` in the tunecache keys had shown QUDA's
choice, not the transport's.

**The replacement.** QUDA `00c7ef33` and MILC `6b9b8a06` were rebuilt unchanged with
`nvidia/26.1 cuda/13.1 openmpi/5.0.9`, whose Open MPI links UCX 1.20.0. Validation ran in
three stages:
- one GPU;
- two ranks over the HCA with `gdr_copy` on;
- four nodes with UCX defaults.

Everything passed, and the protocol tables show inter-node GPU-to-GPU rendezvous fetches in
the large dslash, CG, and MILC. MILC's correlators match the earlier runs at print
precision. Multi-rank QIO read-back still fails identically, so that failure is independent of
GDR and toolchain.

**Rig defects found, each by an INDETERMINATE rather than a false verdict:**
- no wireup transport with `rc_mlx5` alone;
- UCX 1.20's perftest needing a CUDA 13 runtime;
- `mpirun -np 2` refused in a one-slot idev allocation;
- QUDA refusing two ranks per GPU without `QUDA_ENABLE_MPS=1`;
- a scorer that counted a start-up abort as FAIL.

Reconciliation (§developer-obligations item 11), by object:
- **The GDR test failure**
  - `machines/vista/stacks/quda-cuda12-milc-cg-2026q3/notes.md`, "Multi-node tests fail: not
    yet explained" — **amended**: cause stated; the policy table gains the `2,3` / `4,5` split;
    `^gdr_copy` recorded as a one-node workaround only.
  - That leaf's transport paragraph — **amended** to name `DT_RPATH` and the causal role.
  - Its `stack.yaml` GDR scope limit — **amended**; `tested_toolchain.mpi.transport`
    **confirmed**.
- **GDR confirmation on the old MILC stack**
  - `milc-cuda12-quda-ks-spectrum-2026q3/notes.md`, "GDR was confirmed from the tunecache
    policy keys" — **amended**: the keys show QUDA handed over device buffers, not that the
    HCA moved data GPU to GPU.
  - Its "reason is not established" paragraph — **amended**, with the escape labelled as an
    inference because that run recorded no protocol tables.
  - `stack.yaml` `gdr_confirmed_by` and its GDR scope limit — **amended**.
- **The UCX version.** The 2026-09-28 "First Vista stacks" entry's "the module list's 1.20.0
  was not a cause" — **confirmed as worded**: the mismatch was not the cause, but the 1.17.0
  library it hid is. Episodes are not rewritten; this entry supersedes the open question.
- **Verifying GDR**
  - `software/quda/runtime-environment.md`, "Verify GDR from the tunecache keys" —
    **confirmed**.
  - The same leaf — a transport-level paragraph **added**, with the validation consequences.
  - That leaf's `QUDA_ENABLE_GDR=1` row, "a machine may be the exception" — **confirmed**; the
    Vista verdict lives in its stacks.
  - `conventions/batch-scripts.md`, GDR "verified from the tunecache keys" — **confirmed**; it
    points to the leaf that now carries both layers.
- **`QUDA_ENABLE_MPS`.** `software/quda/internals/rank-placement.md`, "the flag means several
  ranks genuinely sharing one device, and nothing else" — **confirmed**. The one-node rig used
  it for exactly that.
- **`machines/vista/notes.md`, "Launch MPI deliberately"** — **confirmed**; a pointer to the
  new `machines/vista/gpu-aware-mpi.md` was added.
- **`conventions/agent-sandbox.md`** — **amended** with hidden device files. The existing
  hang and site-query rules were confirmed; the `squeue` hang this session hit is the case
  they already describe.
- **Checked and unrelated, untouched:** the DeltaAI MILC notes ("did not demonstrate
  multi-node GPUDirect RDMA"), Perlmutter's CXI DMABUF defect (a different provider), and
  `conventions/profile-metrics.md`'s GDR-off arm.

## 2026-09-28 — Stack supersession as data (obligation X.8)

The Vista CUDA 12 stacks were superseded for multi-rank GPU work by their CUDA 13 successors,
but only in prose: a notes banner, an index summary, and a leading scope limit. Each pair has
identical tested commits, so nearest-stack derivation had no tie-breaker, and a session whose
loaded modules matched the CUDA 12 toolchain would resolve to the superseded stack before
reading any of those lines.

**What landed.** An optional `superseded_by` list in `schemas/stack.schema.json`, each entry
naming a successor under the same machine and the work it covers. The validator requires the
successor to exist beside the record, to record the same software, and to share a
`validated_on` node type. It rejects self-reference, a duplicate successor, and a cycle.
`playbooks/start-session.md` step 6 reports a supersession whenever the superseded candidate is
nearest or tied, and prefers a successor validated on the resolved node type for the covered
work. `playbooks/build-lqcd-stack.md` step 7 asks the next stack proposal to write the field.
`tests/test_stack_supersession.py` covers the recorded Vista tie and fires each validator
negative on a copy.

**No `schema_version` bump.** The field is optional and additive: every existing record keeps
its meaning, and no reader exists outside this tree that could see the field without its
schema. The deferred hypothesis `bottleneck` vocabulary counts as a bump because it would
invalidate existing free text; this does not.

**Derivation remains prose.** No tool derives the nearest stack, so the test pins the rule's
text and the data it reads, not a session's behaviour. A resolver tool would make the rule
executable. It is not built here and is below §prefer-a-tool's threshold: this is its first use.

Reconciliation (§developer-obligations item 11) of every statement about the supersession:
- `quda-cuda12-milc-cg-2026q3/stack.yaml`:
  - The leading "SUPERSEDED …" scope limit — **amended** to point to `superseded_by` rather
    than name the successor; its reason is kept.
  - The GDR-failure scope limit's "Use quda-cuda13-milc-cg-2026q3 for multi-rank GPU work" —
    **amended** likewise.
- `milc-cuda12-quda-ks-spectrum-2026q3/stack.yaml`:
  - The leading scope limit — **amended** likewise.
  - The GDR scope limit's "Use milc-cuda13-quda-ks-spectrum-2026q3 for GDR" — **amended**
    likewise.
- Both notes' "Superseded for multi-rank GPU work — use …" banners — **confirmed**. They are
  pointers a reader follows, and each notes file's canonical-home sentence now names
  `stack.yaml` as canonical for supersession.
- Both notes' frontmatter `summary`, and the generated index lines built from it —
  **confirmed**. They are routing text naming the successor as a reference, not a value.
- `milc-cuda12-quda-ks-spectrum-2026q3/stack.yaml`'s
  `dependency_acquisition.validated_stack` naming the superseded QUDA stack — **confirmed**.
  It records what that build used, which supersession does not change.
- The Perlmutter MILC MG stack's scope limit "It supersedes nothing" — **confirmed**. It uses
  the word in prose about a different relation and needs no field.

## 2026-09-28 — Site MPI launcher modelled in the dry-run harness (obligation X.7)

X.7 asked for `ibrun`'s step behaviour to be established on Vista before the harness modelled
it. It was established at zero allocation, from three sources.

- **The site's installed `ibrun` (source).**
  - In its default `openmpi_ssh` mode it runs `mpirun -np N -hostfile <file> -x ...` with
    `--bind-to none` at one task per node.
  - It writes its hostfiles under `$HOME/.slurm` and removes them on exit.
  - It unsets `PRTE_MCA_plm_slurm_args` and `OMPI_MCA_plm_slurm_args`.
- **Open MPI 5.0.9's runtime library.** Its Slurm daemon-launch strings carry
  `--ntasks-per-node=1`, `--kill-on-bad-exit`, `--cpu-bind=none`, `--mpi=none`, `--nodes=`,
  `--nodelist=` and `--ntasks=`, and no `--overlap`. That is absence in a string search, so it
  is recorded as supporting evidence only.
- **Step accounting of six operator multi-node jobs, captured at teardown by their own
  scripts.**
  - Every `ibrun` call created exactly one step, named `prted`, on every node except the batch
    node: 1 node in 2-node jobs, 3 in 4-node jobs.
  - Steps were numbered in order, one per launched leg.

What remains **inferred**: that a second `ibrun` cannot share nodes with a running one. It
follows from the step claiming its nodes without `--overlap` and from the caller having no way
to add the option, but no concurrent `ibrun` has been run. Also unobserved: a single-node
job, which needs no remote daemons and so presumably creates no step.

**What landed.**
- The Vista profile records `scheduler.site_launcher` (`command: ibrun`,
  `overlap_option: null`), bound by `schemas/machine.schema.json`. It replaces
  `site_policy.parallel_launch`, a free-text note no tool read.
- The harness (1.1.0) stubs a recorded site launcher beside the parallel launcher. The stub
  logs each call as a step and refuses a second step unless `--allow-sequential-steps` is
  passed, because a null overlap option means the step can never share. The harness refuses a
  site launcher that would replace the parallel launcher's stub.
- `--launcher-output TEXT` gives every launcher stub output for guards that read it. It is
  delivered through a file, because the inline literal `--stub` uses turns a newline into the
  two characters `\n`. A placement guard in the working project had passed on that only because
  `grep -o` found both hosts on one line.
- Tests: five in `tests/test_dry_run_batch_script.py` and one in
  `tests/test_vista_machine.py`. Each new harness test was made to fail by mutating the
  harness: no refusal for a null overlap option, the inline literal, and no site-launcher stub.

No stack or schema version changed: the profile field is optional and additive, as in X.8.

Reconciliation (§developer-obligations item 11) of every statement about `ibrun`:
- **Amended:**
  - `machines/vista/notes.md`, "Launch MPI deliberately", which said the harness models
    `srun` only, with nothing established about `ibrun`. It is rewritten with the three
    sources above, inline evidence tags and the inferred case labelled.
  - `machines/vista/machine.yaml`, `site_policy.parallel_launch`: moved to
    `scheduler.site_launcher`, and its "Vista-aware replacement" phrasing kept in the notes.
  - `conventions/batch-scripts.md` step 9, "Stub every external effect": now names a recorded
    site launcher and `--launcher-output`.
- **Confirmed:**
  - `tests/test_vista_machine.py`, `test_launcher_is_not_overridden_without_a_modelled_harness`:
    `parallel_launcher` is still not overridden; the new test is added beside it.
  - The three Vista stack records' `launcher: ibrun (Open MPI mpirun, --bind-to none at one
    task per node)` agrees with the source reading.
  - `milc-cuda12-quda-ks-spectrum-2026q3/notes.md` ("At one task per node, TACC's `ibrun`
    launches Open MPI's `mpirun` with `--bind-to none`").
  - `quda-cuda12-milc-cg-2026q3/notes.md` ("passes `--bind-to none` to `mpirun`").
  - `milc-cuda13-quda-ks-spectrum-2026q3/notes.md` ("one rank per node through `ibrun`").
- **Not rewritten:** the earlier DEVLOG entries on `ibrun` ("The launcher was not overridden"
  and "dry-run with `ibrun` stubbed"), which are episodes. This entry supersedes their open
  question.

## 2026-09-28 — Dry-run harness: a refused launcher step fails the run (1.2.0)

A working-project control job was dry-run without `--allow-sequential-steps`. The site
launcher stub refused four of its five `ibrun` calls, and the harness reported POSITIVE
CONTROL PASSED anyway. The script was written the way diagnostic rigs are: independent legs, a
failed launch recorded, and on to the next leg. So it exited 0, and the verdict read only the
exit code. On the machine the same script would have waited on step creation until its
walltime ended, the failure the step model exists to catch.

**The defect predates X.7.** The `srun` stub had the same verdict logic. X.7's tests missed
it because their fixture runs under `set -e` and so stopped at the first refusal. Every
earlier fixture was likewise fail-fast.

**The fix.**
- The launcher stubs record every refusal.
- The positive control fails when any refusal happened, whatever the exit code.
- A negative run that hit a refusal is not counted as fired: its non-zero exit came from a
  script whose launch never ran as submitted.
- Receipts record `step_refusals`.
- The submission guard's minimum harness version is raised to 1.2.0, so a receipt from a
  harness that could false-pass a refusal must be regenerated before its script is submitted.
- Tests:
  - three with a leg-tolerant fixture, each made to fail by a harness mutation (the positive
    verdict ignoring refusals, the negative verdict ignoring them, and the stub not recording
    them);
  - one guard test refusing a 1.1.0 receipt.

The control job that exposed this was unaffected: it launches its legs in turn and was
dry-run with `--allow-sequential-steps`.

Reconciliation of every statement about the positive control and step refusal:
- **Amended:**
  - `conventions/batch-scripts.md` step 9, "Positive control": a refused step now fails it.
  - The harness docstring's stub paragraph.
- **Confirmed:**
  - The same leaf's step-contention account under "Run it as a plain background process":
    step creation retries rather than failing, which is why a refusal must fail the dry run.
  - `machines/vista/notes.md` "Launch MPI deliberately", which describes the refusal and
    `--allow-sequential-steps` and remains accurate.

## 2026-09-28 — QIO parallel single-file writes lose data on NFS (open upstream defect)

The Vista stacks' "multi-rank QIO read-back fails a checksum, cause not established" was
traced in a working-project campaign: two 2-node jobs plus analysis of files earlier runs had
left on disk.
- **Where the damage happens.** The checksum recomputed from each damaged file equals the
  reader's "Found" value, so the damage happens at write time.
- **Its shape.** Every damaged range is all zero, starts exactly on a 64 KiB page and ends
  exactly at another writer's first byte.
- **Why there are several writers.** QUDA writes single-file fields with `QIO_PARALLEL` and
  no I/O-node function, so every rank writes its own range of one file on VAST NFS.
- **The standalone reproducer**, with no QIO, QUDA or GPU:
  - NFS: 184/200 and 350/400 files damaged in QIO's order;
  - a stale-handle write: 200/200 and 400/400;
  - writers taking turns with a reopen: 0/200;
  - page-aligned ranges: 0/200;
  - Lustre (`$WORK`): 0/400 in both modes.
- **QUDA `io_test`:** failed 2/2 as built, and passed 5/5 with `QMP_io_node` overridden to the
  master.

The operator filed usqcd-software/qio#19 and lattice/quda#1655, and asked for prominent
warnings that stay until the defect is fixed.

**What landed.**
- `software/qio/parallel-singlefile-writes.md`, the canonical leaf: the warning, what is
  affected, where, what to do, the mechanism (the zero-fill step labelled inferred), the
  evidence, and what is not claimed.
- Warning callouts before the first section of `software/qio/README.md` and
  `machines/vista/notes.md`, and a storage-section line in the Vista notes.
- An NFS caveat in `software/quda/internals/vector-io-layout.md`, whose portability advice
  recommended single-file.
- **Persistence:**
  - `tests/test_open_upstream_defects.py` fails if the leaf's warning or issue links, any
    pointer, or the prominence of the two callouts is removed. It was shown to fail under
    three mutations: README warning deleted, a stack pointer removed, the Vista warning moved
    below its first section.
  - A ROADMAP deferred-decision row records the removal trigger per issue: closed as fixed
    upstream **and** validated by a multi-node NFS write on Vista.

Reconciliation (§developer-obligations item 11) of every statement about multi-rank QIO:
- **Amended:**
  - `quda-cuda12-milc-cg-2026q3/notes.md`, "QIO read-back corruption": the cause is stated
    and linked, and "unvalidated" is narrowed to "unsafe on NFS, unvalidated elsewhere".
  - `quda-cuda13-milc-cg-2026q3/notes.md`, "Multi-rank QIO still fails ... cause is open":
    cause stated.
  - Both QUDA `stack.yaml` scope limits ("Cause not established"): cause stated.
  - `milc-cuda12-quda-ks-spectrum-2026q3/notes.md` ("see the QUDA stack notes") and
    `milc-cuda13-quda-ks-spectrum-2026q3/notes.md` ("read-back failure ... persists"): now
    point to the leaf and name `save_parallel_*`.
  - Both MILC `stack.yaml` scope limits: likewise.
  - `software/quda/internals/vector-io-layout.md`: single-file portability advice
    conditioned on the filesystem.
  - `machines/vista/notes.md`, "Choose storage by workload": shared-file writes need `$WORK`.
- **Confirmed:**
  - The QUDA `stack.yaml` `io_test` records (`qio_read_status: -14`, the checksum-mismatch
    `failure` text): they are observations and stay as recorded.
  - `software/milc/internals/gauge-read-dispatch.md` (restore paths) and
    `software/milc/internals/gauge-io-cost.md` (`save_parallel` timing unmeasured; its MPI-IO
    path is not QIO): unrelated.
  - The DeltaAI, Frontier and Perlmutter `io_test` passes: other filesystems, not affected by
    this entry.
- **Not rewritten:** the earlier DEVLOG entries recording the failure as open, which are
  episodes. This entry supersedes their open question.

## 2026-09-28 — Horizon onboarded in early access

A developer-mode session on a Horizon login node found `tools/detect-machine.sh` reporting
`unknown`. The operator asked for Horizon as a new machine and said it is in early access, so
parts of it may change before general availability. It moves no schema axis: Slurm and NVIDIA
again, and the CPU-plus-GPU split already exists on Perlmutter and Vista.

**What the profile rests on.** Every value in `machine.yaml` is `evidence: docs`, from TACC's
Horizon guide (last updated 2026-08-12, marked in progress), TACC's conduct guide, and NVIDIA's
compute-capability table for `sm_100`. `review_by` is 2026-12-31 rather than the usual six
months, because TACC is still changing the machine.

**The guide and the live scheduler disagree, and the operator chose the guide for the
profile.** The guide's GB node is half an NVL4 board: one 72-core Grace and two GPUs, about
2,000 nodes, in `gb`, `gb-dev` and `gb-large`. Bare `sinfo` and `scontrol` queries showed
1,008 scheduler nodes, each with 2 sockets, 144 cores and four GB200 GPUs, in `debug`
(exclusive) and `debug-shared` partitions only. Three options were put to the operator:
documented shape with a warning, live shape, or both as node types. They chose the documented
shape, with the live layout as a table at the top of `notes.md`, because the profile should say
what Horizon will be and the leaf should flag what it currently is. The Vera Vera nodes are
documented but absent from the scheduler. The operator chose to include them, which makes
Horizon multi-type, so a session must declare its node type.

**Deliberately left out.**
- GB host memory. The guide gives 120 GiB per Grace in prose and 240 GiB per node in its
  table. Recording either would pick a side nobody has checked.
- An environment variable for `$WORK`. The shell sets it, but the path does not exist during
  early access, and declaring it would let the batch-script checker accept a script that
  references it.
- `logical_cpus_per_node` for Vera Vera. The checker merges that count across node types, so
  recording it for one type only could flag GB scripts.
- `scheduler.node_local_tmp_variable`, `profilers:`, live queue limits (`qlimits` is not
  installed on the login node), and accelerator telemetry. No job was run.

**Login host from the operator.** The guide publishes no login hostname. The operator stated
that login hosts take the form `login1.horizon.tacc.utexas.edu`, so the profile lists that
host, attributed to the operator. The detector matches any host under
`horizon.tacc.utexas.edu`. Slurm lists compute nodes by short names, so the operator checked a
compute node directly: `hostname -f` there returns the fully qualified
`cNNN-NNN.horizon.tacc.utexas.edu` form, which the pattern matches. The test's compute-node host
name has that form but is synthetic, since real node names are internal hostnames.

**The launcher is source-read, not observed.** The installed `ibrun` takes the same Open MPI
path as Vista's: `mpirun` over a hostfile under `$HOME/.slurm`, `-x` environment forwarding, no
step-sharing option, and `PRTE_MCA_plm_slurm_args` unset. So `site_launcher` is `ibrun` with
`overlap_option: null`. That Vista's one-step-per-call behaviour holds here is inferred, and
the leaf says so.

**The QIO NFS warning extends to Horizon, by inference.** `$HOME` and `$SCRATCH` are VAST NFS
mounts, and the guide lists the future `$WORK` as VAST, so Vista's Lustre workaround does not
exist. The defect has not been reproduced on Horizon. The warning is labelled `[inferred]` and
its removal trigger in the deferred-decision register now needs a Horizon pass.

**Sandbox and guard behaviour seen.** A compound `sinfo` command reported that it could not
contact the controller, and a later part hung. The bare command succeeded. `sacctmgr` failed
with the address-family signature. Both match `conventions/agent-sandbox.md`. The submission
guard also refused two commands that submitted nothing: a `command -v` lookup that listed the
submit command among other names, and a heredoc whose text mentioned it. The second refusal
says the guard is doing what it states; the first is a false positive. Both are recorded here
as evidence and were not fixed in this change.

**Reconciliation (§developer-obligations item 11).** This is not incident-driven, but existing
statements about the same objects were checked:
- `software/qio/parallel-singlefile-writes.md` names Vista and "`$WORK` (Lustre) is clean" —
  **confirmed**, unchanged. It is scoped to Vista, where it was observed. The Horizon leaf
  states that the Lustre route is absent there.
- `tests/test_open_upstream_defects.py` — **amended** to require the Horizon pointer and
  prominent warning.
- ROADMAP's QIO deferred-decision row — **amended** in its pointer list and removal trigger.
- `machines/vista/notes.md` on `ibrun` steps and compute-node submission — **confirmed**. The
  Horizon leaf cites it as a Vista observation, not as a Horizon fact.
- `ARCHITECTURE.md`'s directory tree lists machine names ending in "…" — **confirmed**,
  unchanged.
Nothing was deleted. Obligation X.9 records the re-profile owed when early access ends.

## 2026-09-28 — Submission guard: look-ups scoped to their simple command; indirect submissions caught

During the Horizon onboarding the guard refused `command -v qlimits idev <submit> python3;
tools/select-python …`, which submits nothing. A probe of `decide()` then showed two
submissions the guard **allowed**: `bash -c '<submit> job.sh'` and `/usr/bin/<submit> job.sh`.
Those admit an unchecked script to the scheduler, the failure the guard exists to prevent, and
they mattered more than the false refusal.

**Causes.**
- The look-up exemption asked only whether the word directly before the submit command was a
  look-up. The lookup above had several names, so the word before it was `idev`.
- `shlex.split` does not split operators from words, so `python3;` was one token. The script
  search ran past the `;` and took `tools/select-python` for the batch script.
- Only a token equal to the bare name counted, so a quoted `-c` string or a path never matched.
  The hook shim's prefilter also required a non-slash before the name, so the path form never
  reached the guard at all.

**Fix, in `tools/submission-guard.py` and `tools/submission-guard-hook.sh`.**
- Tokenise with `shlex.shlex(punctuation_chars=…)`, splitting `;`, `&`, `|`, parentheses,
  backquotes and newlines even where they touch a word. Redirections such as `>&` may also read
  as separators. That only narrows a look-up or ends a script search early, and both refuse.
- A look-up exempts every argument of its own simple command: `type`, `which`, `whereis`,
  `man`, `command -v`/`-V`, after any `VAR=value` assignments. A submission after an operator or
  a newline is a new simple command and is still checked.
- The submit command counts as a bare name anywhere, as before, and as a path in command
  position: after assignments, `env`, `nohup`, `time`, `exec`, `nice` or `command`. A path
  elsewhere, as in `ls -l /usr/bin/<submit>`, is not a submission.
- The `-c` string of `sh`, `bash`, `dash`, `zsh` and `ksh`, and the arguments of `eval`, are
  judged as command lines, to a depth of three. Arguments of `eval` are left to that pass, so
  `eval which <submit>` stays a look-up.
- The shim's prefilter lets a slash precede the name.

**Deliberately unchanged.** Heredoc and echoed text stay refused, for the reason the earlier
look-up entry gives. The docstring now says the guard is a strong default, not a sandbox. A
submission through a variable, an alias, a script that calls the submit command itself, or a
remote shell is still not seen. There is still no override.

**Installed shims go stale.** The installed hook is a copy of `submission-guard-hook.sh`.
After this change `check-submission-guard.py` reports it `stale` until the operator accepts the
reinstall offer. A stale shim still delegates every command it passes to the handbook's guard,
so every change except the path-form prefilter takes effect without a reinstall.

**Tests.** Three tests were added and two extended in `tests/test_submission_guard.py`:
multi-name and glued look-ups; submissions after a look-up across `;`, a newline and `&`;
indirect submissions (path, `env`, `nohup`, `-c`, a nested `-c`, `eval`, `$(…)`, backquotes);
nested look-ups; and the path and `-c` forms through the real shim. Each new behaviour was
removed on a copy and the suite rerun:
- `shlex.split` restored: the post-look-up and indirect tests fail;
- look-up scope widened to the whole line: the post-look-up test fails;
- look-up restricted to the adjacent word: the multi-name, nested-look-up, post-look-up and
  original look-up tests fail;
- nested command lines disabled, or the bare name alone matched: the indirect and shim tests
  fail;
- the old prefilter restored: the shim test fails.
The first draft refused `eval which <submit>`, and its own nested-look-up test caught it.

Reconciliation (§developer-obligations item 11):
- `conventions/batch-scripts.md` and `ARCHITECTURE.md` §batch-scripts, "refuses the surface's
  submit command unless …" — **confirmed**. More submissions are now checked, and none is
  newly admitted except look-up arguments.
- The 2026-09-28 look-up entry, "the name as the argument of `type`, `which`, … (flags before
  the name are skipped)" — **amended**: the exemption now covers every argument of the look-up's
  own simple command. Its heredoc decision is **confirmed**.
- The guard docstring — **amended** to state the tokenisation, the scope and the limits.
- "No override" — **confirmed**.

## 2026-09-29 — Horizon QUDA and MILC stacks validated (early access)

Two stacks landed on Horizon's `gpu-gb200` node type: `quda-cuda13-milc-cg-2026q3` and
`milc-cuda13-quda-ks-spectrum-2026q3`, both at the same QUDA and MILC commits as Vista's CUDA 13
pair. The current `develop` tips were exactly those commits, so only the machine and toolchain
moved: NVHPC 26.9, CUDA 13.3, Open MPI 5.0.11 with UCX 1.22.0, `sm_100`. The operator submitted
every job; no ceiling was granted, so each was handed off after the checker and the dry-run
harness passed.

**Build.** QUDA configured on a login node, because configure downloads its dependencies, and
built in 11 min 19 s on one scheduler node at 64-way parallelism. MILC built on the login node in
65 s at one job, as on Vista. Two site conditions shaped the recipe: the `cmake/4.4.0` module's
binaries were not executable, so `/usr/bin/cmake` 3.30.5 was used explicitly; and inside the
agent sandbox XALT's link wrapper needs a writable `/tmp`, so `xalt` was unloaded for the
login-node configure and MILC link only. Batch jobs ran with XALT loaded.

**Validation, and what it took to get a valid one.** Three rounds, each fixing the harness rather
than the stack:
- QUDA's CG test reports no verdict without `--enable-testing true`, and with it skips the
  double-sloppy case unless `--prec double`; both skips exit 0. The dslash test takes no such flag.
  gtest output is colour-coded, which broke the first verdict counter. The first multi-rank dslash
  leg also partitioned a dimension with local extent 4, below improved staggered's minimum of 6.
- MILC's four-rank leg ran about 650 times slower than one GPU while staying correct. Three
  diagnostic jobs isolated it as a launcher fault, recorded in its own entry below.

The final rounds passed on every leg: dslash (single GPU; eight ranks at two volumes), CG to 1e-6
on one GPU and eight ranks, single-rank QIO, and MILC in three geometries whose 12 correlators
agree to printing precision after structural checks. Multi-rank QIO failed its read-back checksum
on `$HOME`, which is the first direct observation of the qio#19 defect on Horizon. GDR was
confirmed from tunecache keys and UCX protocol tables, not from QUDA's announcement line.

**Recorded as scope limits rather than claims:** validation ran on the early-access layout, where
a scheduler node is a four-GPU board rather than the documented two-GPU node; the correlators
were compared across this stack's own geometries, not against Vista's files; deflation, the
unexercised MILC paths, and QIO through the application remain unvalidated.

**Reconciliation (§developer-obligations item 11).** Not incident-driven. Checked: the Vista
CUDA 13 stack notes' launch advice ("one rank per node through `ibrun`") — **confirmed** for Vista
and not carried over, because Horizon's node holds four GPUs; `software/quda/runtime-environment.md`'s
default table — **confirmed**, every row set or recorded as deliberately unset in both records;
`software/qio/parallel-singlefile-writes.md` — **confirmed**, unchanged, and both new records point
to it under `tests/test_open_upstream_defects.py`.

## 2026-09-29 — Horizon notes: what the first jobs established

The build, validation and diagnostic jobs behind the Horizon stacks were the first to run on the
machine, and they settled several statements the onboarding had left as inference or gaps. Each
new claim in `machines/horizon/notes.md` carries its own evidence tag.

- **The QIO defect is observed on Horizon.** An eight-rank QUDA gauge write on `$HOME` returned 0
  and failed its read-back checksum (-14); the single-rank test passed. The warning's `[inferred]`
  tag became `[observed]`.
- **The board's shape inside a job.** Four GB200s joined pairwise by NVLink, GPUs 0-1 on socket 0
  and 2-3 on socket 1, from in-job `nvidia-smi topo -m` and `lscpu`. Host memory stays unresolved:
  `free` reports 1692 GiB on a board with 34 NUMA nodes, and attributing the excess to GPU memory
  was not verified, so the note says not to budget from `free`.
- **Submission and the project name.** Submission from a login node works. TACC's submit filter
  rejected the correct allocation spelled in lower case as an unknown project; `taccinfo`'s spelling
  was accepted. The note gives the rule and no project code.
- **`OMP_NUM_THREADS=1`** is exported by TACC's default environment and inherited by jobs.
- **`ibrun` placement.** At several tasks per node it maps ranks alternately to the two sockets
  unless `OPENMPI_AFFINITY` is preset (read from the installed script), which puts two of four ranks
  beside the wrong GPU; a preset `--map-by slot:PE=36 --bind-to core` gave each rank its GPU's
  cores, recorded per rank. A subset launch (`-n`/`-o`) is always `--bind-to none`, which is the
  precondition for the OpenMP pinning collision in its own entry below.
- **Build environment.** The `cmake/4.4.0` module's binaries were not executable, so the system
  cmake was used. Under the agent sandbox XALT's `ld` wrapper, which writes under a hard-coded
  `/tmp`, failed every link including CMake's compiler checks.

**Reconciliation (§developer-obligations item 11).** Existing statements in this leaf about the
same objects:
- The QIO warning's instruction ("write through one writer or as partfiles") — **confirmed**; only
  its evidence tag changed.
- "Size a job from what the scheduler allocates" and the early-access table — **confirmed**; the
  in-job topology adds to them.
- "The guide's GB host memory is ambiguous … read it from the node" — **amended**: it was read,
  and the reading does not resolve it.
- "Whether the batch submit command works from a Horizon compute node has not been established"
  — **confirmed**, unchanged; the new section covers login-node submission only.
- The `ibrun` launch-path paragraph and "never background an `ibrun`" — **confirmed**; the step
  behaviour is still unobserved on Horizon.
- "Compile on a login node only at low parallelism" — **confirmed**; MILC's one-job build fits it.
Nothing was deleted.

## 2026-09-29 — Unbound ranks with OMP_PROC_BIND pin every rank's threads to the same cores

**Symptom.** On Horizon, MILC `ks_spectrum_hisq` with four ranks on one four-GPU board ran its
first solve in 544 s against 0.84 s on one GPU, and its second at the same rate, while converging
correctly. The tunecache showed every multi-GPU dslash policy at 13-27 ms.

**Isolation, one variable per job.** All three diagnostics were operator-submitted, one node or two.
1. QUDA's own CG at MILC's local volume, four ranks: 31-50 ms per 200-iteration solve against 13 ms
   on one GPU, with binding, peer-to-peer and GDR each moved. That is ordinary strong-scaling cost.
   Host-memory MPI latency on the board was 0.26 us. Transport, peer-to-peer, GDR and binding
   alone were cleared. TACC's OSU build lacks CUDA support, so device-memory latency went unmeasured.
2. Launch shape crossed with application, in one two-node allocation. QUDA through the subset launch
   was fast, and so was QUDA through the full allocation. MILC through the full allocation was fast
   (46 us per dslash); MILC through the subset launch was slow (13 ms). The cause was the interaction.
3. MILC, four ranks, one node, `OMP_DISPLAY_AFFINITY=true`. Unbound with `spread`: slow, thread 0 of
   all four ranks on core 0. Unbound with `OMP_PROC_BIND=false`: 42 us. Bound with `spread`: 41 us.
   The prediction written before the job held on every leg.

**Cause.** The launch template carried `OMP_PROC_BIND=spread` from a one-rank-per-node recipe, and
TACC's `ibrun -n/-o` subset launch forces `--bind-to none`. Each unbound rank derives the same place
list from its whole-node mask, so the four threads that drive the four GPUs share one core. QUDA's
CG test takes no OpenMP region on its hot path, which is why it was immune.

**Where it landed.** `conventions/batch-scripts.md` gains a binding subsection stating the rule
(bind the ranks, or leave the runtime unpinned, never both unbound and pinned), with the mechanism
and the measurement. The Horizon notes carry the site trigger and point to it. The rule is universal
in mechanism: nothing in it depends on Horizon, MILC or QUDA beyond the example.

**Follow-up not done here.** Vista's CUDA 13 QUDA stack records a leg of two ranks sharing one
GH200 in an `idev` session. Whether those ranks were bound, and whether `OMP_PROC_BIND` was set,
is not recorded. A test that passes correctness is not evidence either way, so that leg's
performance should not be quoted until it is checked.

**Reconciliation (§developer-obligations item 11).** Statements in `conventions/batch-scripts.md`
about the same object (thread placement with several ranks per node):
- The binding section's "dropping the binding wrapper lets every rank's threads spread across all
  cores and all memory domains and overlap. There is no warning, and the first symptom is a
  performance number nobody can explain" — **confirmed**; the new subsection gives the mechanism,
  the single-core collapse of thread 0, and a controlled measurement.
- "CPU cores, host memory and the network interface: bind them" — **confirmed**; the new rule adds
  the alternative for launches that cannot bind.
- `software/quda/runtime-environment.md`'s `OMP_NUM_THREADS` row — **confirmed**; it says nothing
  about `OMP_PROC_BIND`, and the new rule is placed in the binding convention rather than there,
  because it concerns placement, not QUDA.
Nothing was deleted.

## 2026-09-29 — QUDA test executables can exit 0 without being scored

Validating the Horizon QUDA stack took three submissions because the test harness, not the
stack, was wrong twice. First, a `--gtest_filter` on `staggered_invert_test` was silently
ignored: without `--enable-testing true` it does one unscored run, and CG stopped at the default
100 iterations with no failure reported. Second, with the flag, the filtered double-sloppy case
was skipped (`PASSED 0 tests`) because the default outer precision is single, and it still exited
0. Adding the same flag to `staggered_dslash_test` aborted it as an unexpected argument, and a
counter anchored on `^[` missed every verdict because gtest colours its output. Separately, a
multi-rank dslash leg partitioned a dimension of local extent 4 and aborted: improved staggered
requires at least 6. Every behaviour was confirmed in source at `00c7ef3`, except that `io_test`
runs its suite with or without the flag, which was observed only.

**Where it landed.** A subsection of `software/quda/build.md`'s validation section. It is QUDA
knowledge, not Horizon knowledge: nothing in it depends on the machine.

**Reconciliation (§developer-obligations item 11).** The leaf's existing validation paragraph —
"exercise at least one staggered dslash comparison, one CG solve with a checked host residual,
and QIO write/read tests" — **confirmed**; the new subsection says how to know those checks were
scored. The Vista and Perlmutter stack records list their test filters and figures but not their
arguments; they report converged residuals and iteration counts, so they were scored, and none
was changed.

## 2026-09-30 — milc-compare-fnal-correlators.py

Comparing FNAL correlator files had been done by hand twice: for Vista's CUDA 13 MILC stack
against its earlier runs, and for Horizon's MILC stack across three rank geometries. The
automation checkpoint at the close of the Horizon stack work took it, because its failure is
quiet: a stale appended record, a short time range or a missing correlator all look complete
by eye, and `ks-spectrum.md`'s manifest rules exist precisely because the writers append.

The tool checks every file for JobID, lattice size, a key on every correlator, no duplicate
keys, time indices 0..NT-1 and finite values, then compares each later file against the first,
relative to each reference correlator's own scale so a vanishing component cannot inflate an
error. It reports differences, and judges them only against `--max-relative-difference`. Run
on the Horizon files it reproduces the hand result, 1.669e-7 across all three geometries.

**Tests.** Five tests on synthetic FNAL files generated in the test, each negative first
checking that its perturbation changed the file. Removing the duplicate check, or the
time-index check, each failed the structural-defect test. A first draft of the difference test
used a 3e-7 perturbation, which six printed digits round to 5e-7; the test was corrected to a
size the printed precision resolves.

**Routing.** From the correlator-file section of `software/milc/applications/ks-spectrum.md`,
which names what it does not do: it cannot know the expected correlator identities.

**Reconciliation (§developer-obligations item 11).** `ks-spectrum.md`'s four manifest steps —
**confirmed**, unchanged; the tool implements parts of steps 3 and 4 and the leaf now says which.
The Horizon and Vista MILC stack records report their comparisons as already done — **confirmed**,
not rerun or edited.

## 2026-09-30 — milc-proofread-input.sh 1.1.0: parse-only runs keep the GPU runtime out

On Horizon's GPU-less login node the proofread tool could not start a QUDA-linked
`ks_spectrum_hisq`. The driver's `libcuda.so.1` is absent there. With the toolkit's stubs linked
in under their run-time names, UCX's CUDA transport asked the stub for a device count, got CUDA
error 34 (stub library), and the first MPI collective failed before any input was read. The tool
reported INDETERMINATE, correctly, but no input could be proofread. Disabling Open MPI's
accelerator component, its UCC collectives and UCX's CUDA transports made all three inputs
parse clean. It ran first by hand in the operator's shell and then from inside the agent sandbox.

**Change.** The tool now always runs the parse with those three variables set; other MPI
libraries ignore them, and proofreading returns before `setup_layout()`, so no GPU code runs
either way. When `ldd` reports `libcuda.so.1` or `libnvidia-ml.so.1` missing, the tool links the
stubs from the first `LIBRARY_PATH` entry, or `$CUDA_HOME/lib64/stubs`, that holds `libcuda.so`,
into its private temporary directory. When there is no such directory it stops INDETERMINATE and
says to load the CUDA module, rather than running the executable to a certain failure. The tool
now prints its version, 1.1.0.

**Only the combination was tested.** The three variables were set together and never
individually, so which of them is strictly necessary is not established. They cost nothing in a
parse-only run, so the tool sets all three.

**Tests.** The tool had none. Five tests use a shell stand-in for `ks_spectrum_hisq` that fails as
the real one did unless the accelerator component is disabled, and a stand-in `ldd` that reports
`libcuda.so.1` missing. A good input passes, a bad one still fails, and a copy of the tool without
the accelerator setting reports INDETERMINATE. That copy is a negative control built inside the
test, which checks that its perturbation changed the script. Stubs are supplied from
`LIBRARY_PATH`, and with none available the verdict is INDETERMINATE, never a pass. Removing the
stub link and ignoring input errors were each caught by the matching test.

**Reconciliation (§developer-obligations item 11).** Statements about proofreading on a GPU-less
node:
- `machines/horizon/stacks/milc-cuda13-quda-ks-spectrum-2026q3/notes.md`, "cannot start this
  executable on the login node as it stands" and its manual command — **amended** to say the
  tool handles it from 1.1.0.
- `conventions/batch-scripts.md` review step 3, "go through `tools/milc-proofread-input.sh`" —
  **confirmed**, unchanged.
- The tool's own comment that the exit code is discarded because a GPU-less teardown can fail —
  **confirmed**; the verdict still comes only from the log.

## 2026-09-30 — quda-tunecache-policies.py

During the Horizon stack work the multi-GPU dslash policy rows of QUDA tunecaches were read by
hand four times: for `gdr=`/`p2p=` evidence as `runtime-environment.md` requires, and three times
for the slowest policy time, which is what located the 13 ms dslash of the OpenMP pinning
collision after iteration counts and residuals had shown nothing wrong. The checkpoint took it
because both failures it guards are quiet: GDR read from the wrong row, and a halo exchange that
is slow but correct.

The tool counts only rows whose aux string begins `policy,` (not the `policy_kernel=` rows),
reports the (p2p, gdr) pairs, the commDim masks, and the slowest and fastest policy with kernel and
volume. `--expect-gdr` fails a file with no communicating policy row. Writing it exposed the case
that makes this necessary: QUDA stamps `gdr=1` on a single-GPU policy with `commDim=0000`, so a
one-GPU run would otherwise "show" GDR. `--max-policy-seconds` fails a slow policy. On the
Horizon tunecaches it fails the pre-fix four-rank MILC leg (13-27 ms) and passes the fixed one
(39-42 us).

**Tests.** Seven tests on synthetic tunecaches in QUDA 1.1.0's layout. Counting single-GPU rows
as GDR evidence, and ignoring the ceiling, were each caught by the matching test.

**Routing.** From the GDR section of `software/quda/runtime-environment.md`.

**Reconciliation (§developer-obligations item 11).** `runtime-environment.md`, "verify GDR from
the tunecache keys, never from QUDA's announcement line" — **confirmed**; the tool implements the
key reading. Its "the keys record QUDA's choice; the transport makes its own" — **confirmed**; the
tool reads only keys, and the new paragraph does not claim transport-level evidence.

## 2026-09-30 — NFS shared-file writes: which writers are safe, and why

Three operator diagnostic series on Vista (2, 4 and 8 × `gpu-gh200`, `$SCRATCH`, scored byte by
byte against single-writer references and cross-checked from a node that wrote none of the files)
extended `software/qio/parallel-singlefile-writes.md` from one writer and two nodes to every MILC
writer, propagators, the read side, and the client mechanism. Evidence stays in the operator's
working project; only counts and mechanisms enter the leaf.

**What changed in the leaf.**
- MILC's non-QIO `save_parallel` fails too, so the defect is "several nodes writing a shared file
  without byte-range locks", not QIO alone. The title and summary now say so.
- `save_mpiio` is clean on NFS (about 1,100 files, up to 8 nodes and 1.2 GB) because ROMIO's NFS
  driver locks each write. The single-variable test: OMPIO with its data-write lock 0/200 damaged,
  without it 136/200 with `save_parallel`'s exact shape.
- KS propagators: nearly every file damaged at every setup tested; volume does not protect.
- Read side: damaged SciDAC gauge and KS-propagator files abort MILC (QMP `terminate` calls
  `MPI_Abort`); 15/15.
- Mechanism: the NFS client zero-fills a page beyond its cached size and extends each partial write
  to the page unless the file holds a lock or is `O_DSYNC`. Checked by hand against mainline v5.14
  `fs/nfs/write.c` and `fs/nfs/file.c`; the `vastnfs` 4.0.34 claims come from a session analysis of
  its source tarball and were not re-read line by line. The head-zero trigger stays unexplained.
- QUDA `io_test` labels its vector-test formats backwards at `00c7ef33`; recorded under "Checking
  a fix" because the removal trigger depends on an honest multi-node read-back.
- Timings enter only as a ranking, with the caveat that MILC's save time may precede the server
  write.

**Reconciliation (§developer-obligations item 11).** Statements about multi-node shared-file writes
on NFS, save keywords, and `io_test`:
- Leaf, "Every damaged range starts exactly on a page boundary and ends exactly at another
  writer's first byte" — **amended**: true of the tail shape only; the head shape starts at a
  writer's first byte and ends on a page boundary.
- Leaf, "The trigger is a writing node whose cached end-of-file is stale" and the reopen and
  page-aligned results — **confirmed**, and tied to the client's page extension.
- Leaf, "Not affected: partfile and multifile formats … single-rank and single-node writes" —
  **confirmed** and extended (one I/O node, `save_serial*`, `save_mpiio`, `$WORK`).
- Leaf, "The `save_serial_*` variants … are not validated here either" and "Not claimed: MILC's
  `save_serial_*` and its non-QIO `save_parallel` path were not exercised" — **deleted**; both were
  exercised.
- Leaf, "Only 2 nodes and one geometry were tested systematically" — **deleted**; 2, 4 and 8 nodes.
- Leaf, "the failure appears only as a checksum mismatch on read" (summary) — **amended**: the
  mismatch aborts MILC and QUDA.
- Leaf, "Overriding `QMP_io_node` … is a diagnostic, not a supported configuration" — **confirmed**.
- Leaf, "Treat a multi-rank read-back checksum mismatch on NFS as this defect" — **confirmed**.
- `machines/vista/notes.md` warning, "a multi-node QIO single-file write … MILC `save_parallel_*`
  … `$WORK` (Lustre), or through one writer" — **amended**: covers non-QIO `save_parallel`, names
  `save_mpiio` and partfiles.
- `machines/vista/notes.md`, "Multi-node shared-file writes need `$WORK` … any other shared-file
  writer is exposed the same way" — **amended**: a writer that locks each write is not exposed.
- `machines/horizon/notes.md` warning, "through one writer or as partfiles" — **confirmed**;
  `save_mpiio` added as untested on Horizon.
- `software/quda/internals/vector-io-layout.md`, "On NFS, a multi-rank single-file write is not
  safe at all" and the NFS clause in its options list — **confirmed** (single-file vectors 5/5
  failed, partfile 35/35 passed); unchanged.
- `software/qio/README.md` warning — **confirmed**; unchanged.
- `software/milc/internals/gauge-io-cost.md`, "The write timing does not [transfer], because it
  has not been measured" — **confirmed**: no `save_parallel` versus `save_mpiio` timing pair was
  measured under one leg; a correctness pointer to the leaf added.
- `software/milc/internals/gauge-read-dispatch.md`, `reload_mpiio` reads SciDAC as MILC binary —
  **confirmed**; `save_mpiio` writes MILC binary, so its reload advice in the leaf is consistent.
- Vista and Horizon stack records, "Multi-rank QIO writes, including `save_parallel_scidac` and
  `save_parallel_ildg`, are unsafe on `$HOME` and `$SCRATCH`" — **confirmed**; unchanged.
- Vista and Horizon QUDA stack `io_test` records — **confirmed**: every one used
  `Gauge/GaugeIOTest.*`, which the backwards vector-test labels do not affect.
- `tests/test_open_upstream_defects.py` — **confirmed**; the leaf and all pointers keep the
  warning and both issue links.

## 2026-09-30 — The handbook tool Python

An Aurora session could run neither startup diagnostic: no interpreter on `PATH`, nor the
loaded Python module, carried PyYAML, and the session-logging runner does not search modules.
The logger itself needs only Bash and `jq`, so it was installed through a throwaway
environment, but the checker, the submission guard, the batch-script checker and the
validator all stayed unrunnable. This is the second machine to hit the class — the 2026-08-28
Perlmutter validator episode was the first — and the remedy each time was an environment the
operator assembled outside the session.

`tools/setup-tool-python` now builds a per-user virtual environment from the pinned
`tools/requirements.txt`, and `select-python` probes it before `PATH`. Startup runs `--check`
and offers the build; the operator's only step is accepting it. On Aurora the build selected
the system `python3.11` as its base rather than the module Python, whose prefix names a dated
site release. Rejected along the way: pinning the interpreter into each hook command, since
both Claude hooks already resolve through `select-python` and would only gain a path to
maintain; and a venv inside the clone, which the no-hook-into-`$LQCD_HANDBOOK` rule forbids.
Making the operational tools stdlib-only is owed as ROADMAP X.10.

**Tests.** `tests/test_tool_python.py`, twelve tests. Each safeguard was removed in turn and
its test failed: never probing the tool Python, trusting it without the probe, no rollback
trap, no refusal of a directory the tool did not build, and no stale detection. The three
session-logging runner tests that stub `PATH` now point `LQCD_HANDBOOK_TOOL_PYTHON` at an
absent directory, since a real tool Python would otherwise answer for their stubs.

**Found, not fixed.** On Aurora `BASH_ENV` names the Lmod init script, which every
non-interactive bash sources; under the two runner tests' stubbed `PATH` it writes errors into
their captured output, and both fail with or without this change. The new tests drop
`BASH_ENV`.

**Reconciliation (§developer-obligations item 11).** The Interpreter-selection decision row —
**amended**; its reopen trigger, an interpreter neither `PATH` nor modules expose, is what
occurred. The §session-logging dispatcher paragraphs — **confirmed**, one paragraph added. The
Session-start decision row — **amended** to name all three offers. `playbooks/session-logging.md`
("never loads a module", "requires PyYAML and TOML support") — **confirmed**; the tool Python
is not a module. The test-suite skip banner in `tests/support.py` — **amended** to name the
setup tool. `README.md` and `CONTRIBUTING.md` still invoke the index and validator tools with a
bare `python3` — **left**, a separate fact class.

## 2026-09-30 — Session-logging runner tests drop `BASH_ENV`

The failure recorded as found-not-fixed in the tool-Python entry. The three runner tests that
stub `PATH` now remove `BASH_ENV` from the environment they pass, so a site init file cannot
write into the output two of them compare exactly. The tools keep honouring `BASH_ENV`:
`select-python`'s module discovery runs `module` in a child bash and depends on it. Verified on
Aurora with the Lmod init file set: both tests failed before the change and pass after it.

## 2026-09-30 — Runtime data: operational tools read a generated projection (X.10)

**Why the Encoding decision was reopened.** The tool Python removed the Aurora roadblock for a
developer, but left every operational tool one package away from failing: the batch-script
checker, the dry-run harness and the submission guard parsed `machine.yaml` and the scheduler
surfaces with PyYAML, and the session-logging tools parsed `handbook.yaml`. The guard fails
closed, so on a machine without the package every submission was blocked until someone built
an environment. YAML stays the only written format; operational tools now read
`tools/generated/`, which `tools/build-runtime-data.py` projects from it.

**Layout.** One JSON file per source rather than one bundle, at the operator's direction: a
bundle grows with every machine and a search matching it returns every profile at once. The
projection is pretty-printed, and `.ignore` keeps it out of `rg`, which with it finds one fewer
match for a surface variable and without it one more. It totals about 33 KB for five machines.

**Enforcement.** The validator fails on a stale projection and on any import in a tool listed
under `runtime_data.operational_tools` that is neither the standard library, `tomli`, nor
another listed tool — narrowed during implementation from "another handbook tool", which would
have let a third-party import in through an unlisted local module. `run-change-proposal` gained
a regeneration step (1.1.0). The four operational runners declare no requirement; the
session-logging runner also dropped `tomllib`/`tomli`, which only the Codex TOML merge needs
and imports lazily. The tool-Python offer is now made in developer mode only.

**Tests.** `tests/test_runtime_data.py`, fifteen tests, including every operational tool run
under `python -S` so no installed package is visible, and four `regenerate_runtime_data` tests
in `tests/test_propose_change.py`. Six safeguards were removed in turn and each failed its
test; restoring `import yaml` in the checker failed seven.

**Reconciliation (§developer-obligations item 11).** Statements about what the operational
tools require: the runner header comments — **amended**; `playbooks/session-logging.md`
("requires PyYAML and TOML support") — **amended** to Python 3.10+; `tools/select-python`'s
header — **amended**; `tests/support.py`'s list of tools carrying third-party imports —
**amended**, and it had omitted `install-submission-guard.py`; ROADMAP X.4's "five tools" —
**amended** to a count-free phrase; `playbooks/start-session.md` step 3 — **amended** for the
developer-mode-only offer. `conventions/scheduler-surfaces.yaml` as the canonical surface
(§scheduler-surface) — **confirmed**; the hook shim still reads it with `sed`.

## 2026-09-30 — Aurora onboarded without a PBS surface

A developer-mode session on an Aurora login node found `tools/detect-machine.sh` reporting
`unknown`, and the operator asked for an Aurora machine profile. Aurora is the machine the
build order flagged as moving two axes at once: PBS and an Intel GPU.

**Scope chosen by the operator: the profile now, the PBS surface later.** Naming
`type: pbs` in the profile is cheap, but `conventions/scheduler-surfaces.yaml` records only
Slurm, and a PBS entry is a schema change. The surface schema requires `chdir_option` and
`append_output_option`, and PBS has neither. It also needs a PBS reading in the checker and
dry-run harness. Two options were put to the operator: profile only, with the gap stated, or
profile plus surface in one change. They chose the first. The consequence is recorded where it
binds: `machines/aurora/notes.md` opens with the warning that the checker refuses an Aurora
script and **the submission guard does not intercept `qsub`**, because `submit_commands()`
collects commands from the surfaces alone. `tests/test_aurora_machine.py` ties the warning to
the surface's absence, and ROADMAP X.11 owns the surface.

**What the profile rests on.** Every value is `evidence: docs`, from ALCF's Aurora overview,
getting-started, running-jobs, compiling, and Flare pages. Live reads on the login node
checked them: `qstat -Q`, `-Qf` and `-Bf`, `lscpu`, the Lmod default modules, and `ocloc`'s
device list. The live server agreed on every recorded limit except two, which are tabled in
the notes. `debug-scaling` accepts one node, where ALCF's table says two. `prod-large`, a
routing queue from 1,920 nodes, is absent from the table. The profile keeps the documented
values.

**Choices worth knowing.**
- One node type, `gpu-pvc`, so it is the session default without a declaration.
- `accelerator.arch: pvc` is Intel's ahead-of-time device name, as `ocloc -device pvc`
  accepts it. It is what a build reads, not a marketing name.
- `memory_gb: 137.4` converts ALCF's 128 GiB per GPU (768 GiB per node) to GB, as Horizon's
  profile does.
- `reserved_cpus` records the cores ALCF reserves for system services, because a
  `--cpu-bind=list:` layout that uses them is the obvious mistake.
- Flare has no `environment_variable`, because the site sets none. The profile gives the
  path pattern with a `<project>` placeholder.

**Deliberately left out.**
- PALS `mpiexec` as `scheduler.site_launcher`. It is the parallel launcher of this PBS site,
  not a wrapper beside one, so it belongs in the PBS surface (X.11).
- Home and Flare backup and purge policy, and node-local `/tmp`. The pages read give none,
  and nothing was checked on a compute node.
- Charging rules, the `visualization` queue (by request only), and the site, vendor,
  training and reservation queues the live server lists.
- An Intel branch for the accelerator-memory sampler. `--vendor intel` exits as unknown
  today, so the instrumentation rule cannot be met on Aurora. The notes say so, and X.12
  owns the branch.

**Detection.** The detector matches `aurora.alcf.anl.gov` and any host under it. That
covers the login node's `hostname -f` without committing the internal host name. Whether a
compute node's `hostname -f` ends the same way was not checked, because no job was run.

## 2026-09-30 — The pbs scheduler surface (X.11)

The operator asked for X.11 right after the Aurora profile landed. It was scoped in that
entry as a schema change, and it was one.

**Where the PBS values came from.** The PBS 2026.1 manual pages installed with Aurora's PBS
client supplied `qsub(1B)`, `qstat(1B)` and `pbs_job_attributes(7B)`: the directive prefix,
`-A`, `-o`/`-e`/`-j`, the exported variables, `PBS_O_WORKDIR`, the `sandbox` attribute, and
`qstat -x`. The live server keeps job history for 120 hours (`qstat -Bf`), so `qstat -x -f`
reads a finished job's record. The array variables are absent from those pages. They come
from PBS Professional site guides and stay unconfirmed until an array job runs. ALCF's
example-job-scripts page documents backgrounding several `mpiexec` launches at once.

**The two structural changes, and why each is a field.**
- `chdir_option` and `append_output_option` became nullable, because PBS has neither. The
  checker skips a null option rather than warning that it is unpinned. Leaving it would
  tell every PBS script to pin something PBS cannot pin.
- `unpinned_start_directory` is required in every surface: `submission` for Slurm, `home` for
  PBS. Where a script cannot pin its working directory, the start directory is the fact that
  decides whether `$PWD` resolves. The harness had silently assumed the submission
  directory, which under PBS would test a case the machine never presents. A test pins this:
  set `pbs` to `submission` and two tests fail.

**PALS `mpiexec` is a site launcher that shares.** It is not PBS's launcher, so the `pbs`
surface names none, and Aurora's profile records it as `scheduler.site_launcher`. The
existing model for a `null` overlap option is "never shares", which is right for `ibrun` and
wrong here: the harness would have refused the second of two documented concurrent
launches. The new optional `steps_share_allocation` says so. A test pins it too: set it to
`false` and the concurrent-launch and guard tests fail.

**The guard and `qsub -I`.** Under PBS the interactive command is the submit command, so
the guard now sees `qsub -I` and would have refused it with "submit by absolute path". It
now names the actual reason: an interactive allocation has no script to check. The check
applies only where the two commands are one word, because to Slurm's submit command `-I`
means `--immediate`.

**A duplicate finding fixed on the way.** With submit and interactive the same word, the
checker reported every nested `qsub` twice.

**Statements reconciled.** In `conventions/batch-scripts.md`, the `$PWD` recipe and the
dry-run bullet presumed a working-directory directive. Both are amended, and the leaf's
"schedulers differ" sentence under *Directives and submission* is confirmed as written. In
`ARCHITECTURE.md` §scheduler-surface, the Slurm-count sentence, "Aurora then arrives as one
new entry" and "PBS values arrive with Aurora" are rewritten. The decision-log row gains the
null-option clause. `machines/aurora/notes.md` loses its "tools do not cover Aurora"
warning and keeps the Intel-sampler one.

**Not verified: no job ran.** A probe script is in the operator's working project. It passed
the checker (one warning: no Intel sampler) and the harness's positive control under this
change. X.11 now owns reconciling with its result.

**Seen and left alone.** The checker's truncating-redirection note fires on a `>` inside a
default expansion such as `${VAR:-<x>}`. It is a note rather than a warning, and fixing it
is outside this change.

## 2026-09-30 — The pbs surface meets a real Aurora job

The probe prepared under X.11 ran once. It was one node in `debug` for 32 seconds, submitted
by the operator from their home directory by absolute path. It passed the checker and the
harness's positive control and negative test under harness 1.3.0 before submission. The
account took three tries. Two suballocations the operator named were each checked against
`sbank` first. The first was rejected. The second was accepted and ran, although `sbank`
listed it with a negative balance and without the submitter as a user. The notes record that
contrast rather than either number.

**Confirmed against the surface and profile:** the job started in `$HOME`, with `PBS_JOBDIR`
the same; `$0` was a copy in the PBS spool directory; two backgrounded single-rank PALS
launches both started and exited 0; `qstat -f` worked inside the job; `qstat -x -f` gave the
final record afterwards; a compute node's `hostname -f` falls under the detector's
`*.aurora.alcf.anl.gov`; and `ZE_FLAT_DEVICE_HIERARCHY=COMPOSITE` inside a job.

**New, and where each went:**
- `PBS_JOBID` is the full identifier, including the PBS server's internal host name.
  `PBS_JOBID_SHORT`, absent from the manual, carries the sequence number alone. The Aurora
  notes say to key run roots on the short form. The surface is unchanged: the short variable
  is not PBS's, and the convention's rule — key on the job id — is still right.
- A compute node's `/tmp` is a tmpfs of about 504 GiB, so the profile gains a
  `node_local_tmp` filesystem saying so. PBS set `TMPDIR` to a per-job directory under
  `/var/tmp`, whose backing store the probe did not check. So
  `scheduler.node_local_tmp_variable` stays absent rather than declaring a node-local
  directory nobody established.
- `xpu-smi` is not on a compute node's default `PATH` either, so X.12 now starts from a
  module search.

**Not established:** `PBS_O_WORKDIR` equalled `$HOME` here because the submission ran from
the home directory, so this run does not separate the submission directory from the start
directory. The manual does. The array variables remain unconfirmed; X.11 now owns only
them.

**Statements reconciled in `machines/aurora/notes.md`:** the start-directory bullet's "not
yet observed" is replaced by the observation. The concurrent-launch and device-hierarchy
bullets gain their observations. The account bullet is amended with the suballocation
syntax. The storage bullets are confirmed and extended.

## 2026-09-30 — An Intel accelerator-memory monitor (X.12)

Three single-node Aurora debug jobs were submitted by the operator. Each passed the checker
and the dry-run harness first.

**Job 1: establish `xpu-smi` before parsing it.** The job recorded both installed versions'
discovery and dump CSVs while a small SYCL program held 8 GiB on all of GPU 0 and 4 GiB on
tile 1 of GPU 3. Under 1.3.5, metric 18 (GPU memory used, MiB, per device, the sum of its
tiles) moved by 8,203 and 4,106 MiB, attributed the second to the right tile, and left the
other GPUs at an idle baseline of about 80 MiB. Version 1.2.43 prints `N/A` for every
device's size and for the first sample of each query, so it cannot serve. The unversioned
module loads 1.2.43.

**Job 2: the first monitor, which polled, was wrong in a way its own file could not
show.** It ran the real draft tools and caught the allocation. But one sample took 7.2 s,
so with a 2 s interval it sampled about every 9 s while its header said 2 s. The
batch-script convention treats the recorded period as what makes a peak a bound, so the
header was the defect. Two changes followed, and the operator chose the first.
- The Intel monitor streams: discovery once, then one long-lived `xpu-smi dump -i`, each
  line stamped as it arrives.
- `tools/extract-gpu-telemetry.py` 1.1.0 measures the achieved period for every vendor,
  from the samples' own timestamps, and warns when it exceeds the recorded interval. Job
  2's telemetry is its first true positive: 9 s against 2 s.

**A defect the tests caught before job 3.** Stopping the streaming monitor at first killed
only its downstream reader, relying on SIGPIPE to reach `xpu-smi`. A test showed the query
outliving the monitor. The fix is ownership: the monitor stops the helper, and the helper
stops its own `xpu-smi`. The test fails without the fix. Two processes left by the failing
run were stopped by hand, and later runs leave none.

**Job 3: the streaming monitor on the hardware.** At a 1 s interval the achieved period was
1 s. GPU 0 read 8,282 MiB for exactly the 10 s held, and the other five GPUs stayed at 79.
One `xpu-smi` process ran while monitoring and none remained 3 s after each stop. The 1.2.43
leg wrote no rows and said so. The first sample arrived about 9 s after start, which the
notes now say.

**Where each fact went.** The one parse of `xpu-smi` is `tools/xpu-smi-memory-rows.sh`,
shared by `tools/monitor-gpu.sh <interval> intel` and the sampler's `intel` branch. The
sampler still polls and says so, and the reader flags its period. The checker recognises
`xpu-smi`. Dry-run harness 1.4.0 stubs `xpu-smi` in the recorded layout. The extractor is
otherwise unchanged, because the monitor emits the same seven fields, rounding used memory
up to a whole MiB. X.12 is removed from ROADMAP. X.5 (AMD) stands.

**Reconciled in `machines/aurora/notes.md`.** The sampler warning is deleted, since the
monitor now exists. The run-root bullet is amended: the previous change recommended
`PBS_JOBID_SHORT`, and the dry-run harness aborted the job-1 probe on it, because no profile
declares it. The bullet now derives the short id as `${PBS_JOBID%%.*}`. The
device-hierarchy bullet is confirmed. In `conventions/batch-scripts.md` the monitor
requirements gain the vendor argument, and *Presence is not periodicity* gains the
achieved-period paragraph.

## 2026-10-01 — Aurora SYCL QUDA and MILC stacks validated

Two stacks landed on Aurora's `gpu-pvc` node type: `quda-sycl-milc-cg-2026q4` and
`milc-sycl-quda-ks-spectrum-2026q4`. They are the first SYCL stacks. The operator granted a
campaign ceiling and declared the account, so for the first time on Aurora the agent submitted
the jobs itself, each after the checker and the dry-run harness.

**The upstream sample scripts were the starting point, and four things in them did not hold.**
They are `systems/Aurora` at MILC `6b9b8a0`, last changed seven months earlier.
- QUDA's SYCL backend exists only on `feature/sycl`, 494 commits ahead of `develop` and none
  behind. `develop` accepts `QUDA_TARGET_TYPE=SYCL` but has no `lib/targets/sycl`. The script
  clones `feature/sycl` on a first run and switches an existing checkout to `develop` on a
  second.
- The script's `--depth=16 --cpu-bind depth` for twelve ranks covers logical CPUs 0 to 191. That
  includes reserved core 0 and doubles up ranks 6 to 11 on the hyperthreads of ranks 0 to 5.
  This is inferred from the CPU numbering and was not run. The stacks use ALCF's explicit list.
- `OFFLOAD=SYCL` is inert, because the Makefile tests lowercase `sycl`. The value is kept.
- The MILC link flags load two OpenMP runtimes. That has its own entry below.

The script's `QUDA_HOME` pointed at the QUDA build tree while QMP and QIO came from the install
prefix. The stack uses the install prefix for all three, so the linked and loaded `libquda.so`
are one copy. The oneAPI linker writes `DT_RUNPATH`, not the `DT_RPATH` the linkage leaf
observed on Cray, which that leaf already says to confirm rather than assume.

**`QUDA_ENABLE_MPS=1` was kept, with a reason.** The sample gives each rank one tile through
`ZE_AFFINITY_MASK`, and that needs MPS to clamp QUDA's per-host `gpuid`. The rank-placement leaf
records this clamp as corrupting the peer-to-peer decision on CUDA and HIP. On `feature/sycl`,
`comm_peer2peer_possible` returns false and the whole peer-to-peer setup is gated on
`QUDA_ENABLE_P2P`, which the sample sets to 0, so the corrupted branch is never reached. The
stack notes say not to set MPS without P2P=0.

**Build.** QUDA built on the login node in 8 min 36 s at 16 jobs, all tests included, with
`pvc` device code compiled ahead of time. MILC built on the login node in 51 s at one job.

**Validation.** On one node with twelve ranks, and then on two nodes with twenty-four, every
leg passed:
- QUDA's staggered dslash, double-precision CG with a checked host residual, and QIO gauge
  read-back, each scored by its gtest verdict lines.
- The MILC upstream sample: 24 of 24 solves converged.

One-node correlators were bit-identical across a repeat. Two-node correlators agreed with them
to 1.2e-7 relative, which the 1e-8 solver residual allows. A per-rank record on two nodes
confirmed the tile wrapper's compact mapping. The tunecache carried `p2p=0,gdr=1`, with
`commDim` 0111 on one node and 1111 on two.

**Recorded as scope limits, not claims:** GPU-to-GPU transfer over the fabric, since the test
messages are small and no transport log was taken; deflation; QIO through MILC; and the
smearing and force paths.

**Two tests pinned the old inventory and were updated with the stacks.** The schema-object
count went from 39 to 41. The slice-2 vendor-target test now expects `{CUDA, HIP, SYCL}`: Aurora
arrived as a value with no schema change, which is what that test exists to allow.

**Reconciliation (§developer-obligations item 11).** Not incident-driven. Checked:
- `software/quda/internals/rank-placement.md` on MPS: **confirmed**, and the stack notes say why
  this backend is the exception.
- `software/quda/runtime-environment.md`: **confirmed**. Every row is set or recorded as
  deliberately unset. `MPICH_GPU_SUPPORT_ENABLED` is recorded as unset because this is not Cray
  MPICH. The leaf's `p2p=7` witness does not apply with P2P disabled, and the notes say to read
  `gdr=` alone.
- `software/milc/quda-linkage.md`: **confirmed**. Its scope already says the dynamic tag is a
  linker-default property.

## 2026-10-01 — The complete-LDFLAGS rule, a third time, and the Intel case

The MILC link on Aurora failed on 870 undefined OpenMP symbols. `build.md` passes every option
as a make command-line argument, and a command-line `LDFLAGS` replaces the Makefile's
`LDFLAGS += -fopenmp ... -lgomp`. The DeltaAI wilson-flow stack and the Vista CUDA 12 stack had
each hit and fixed the same failure, but the rule lived only in the wilson-flow guide and in
stack notes, so `build.md` never carried it.

**The upstream form exposed a second defect.** The sample passes `LDFLAGS` through the
environment, so the append survives. With `icx` behind `mpicc`, `-fopenmp` links Intel's
`libiomp5`, and the appended `-lgomp` adds GNU's runtime ahead of it. A minimal program linked
that way reported thread id 0 on all eight threads; linked with `-fopenmp` alone it reported
eight. In a contrast leg run in the same job as the stack validation, the mixed binary placed
all eight threads of every rank on one CPU. Compute-propagators time was 22.7 s against 13.3 s,
one observation each. Its correlators were nevertheless bit-identical to the corrected
binary's. `ks_meson_cont_mom` indexes per-thread accumulators by that id, so the collapse makes
a race possible. That it stays latent at the sample's geometry is an inference, because each
time slice is probably handled by one thread there.

`build.md` now owns the rule: a command-line `LDFLAGS` is the complete value, and it must name
the runtime of the compiler actually behind the wrapper, verified with `readelf -d`. The
wilson-flow guide points to it.

**Reconciliation (§developer-obligations item 11).**
- `software/milc/build.md:63`, on whitespace in values: **confirmed**.
- `software/milc/applications/wilson-flow.md`, the GNU/OpenMP paragraph: **amended** to a
  pointer, keeping the DeltaAI value.
- The DeltaAI wilson-flow stack and notes, and the Perlmutter wilson-flow notes: **confirmed**.
  Both use `-fopenmp -lgomp`. The compiler behind their Cray `cc` wrapper was not rechecked.
- The Vista CUDA 12 and CUDA 13 notes: **confirmed**.
- The `LDFLAGS=-g` stacks on Perlmutter and DeltaAI: unchanged. The Vista notes attribute
  DeltaAI's link to its Cray wrappers supplying OpenMP. Perlmutter's was not rechecked; its
  executables' OpenMP runtimes are unexamined.

## 2026-10-01 — milc-proofread-input.sh 1.2.0: SYCL executables and core files

Run against the Aurora executable on a login node, 1.1.0 failed in three ways:
- It aborted before reading input, because the SYCL QUDA library constructs a static device at
  load and the site default selects `level_zero:gpu`.
- The abort wrote a 342 MB core file into the caller's directory.
- Its indeterminate verdict named a log the exit trap had already deleted.

A by-hand parse with `ONEAPI_DEVICE_SELECTOR=opencl:cpu` reached `EOF on input`. 1.2.0 sets that
selector when the executable links `libsycl`, runs under `ulimit -c 0`, and prints the log tail
on an indeterminate verdict. Three tests were added. The SYCL and core-dump tests each failed
against a tool with their guard removed. The core test raises the caller's limit first, so a
shell already at 0 cannot pass it vacuously. Against the real executable, 1.2.0 passed the
upstream sample and rejected a malformed input, leaving no core file.

The change is in commit `c0f559d`, whose subject line is the dry-run harness's. That message
was a mix-up; the operator chose not to rewrite pushed history. The harness change is
`a703ef8`, and its message says so.

## 2026-10-01 — Dry-run harness 1.5.0: module environment changes

The Aurora validation script checks its executables with `ldd` after `module reset`. Under the
harness that check failed. `module` was an executable stub, and a child process cannot change
its parent's environment, so the oneAPI library path a real reset establishes never appeared.
The workaround, `--env LD_LIBRARY_PATH=...`, sets the value before the script's own reset, a
state the machine never presents.

1.5.0 defines `module` as a shell function over the stub, in a harness-owned file passed through
`BASH_ENV`. On `module reset` or `module load` it exports each `--module-env KEY=VALUE`.
`PATH`, `BASH_ENV` and `DRYRUN_*` are refused, so real commands cannot come back ahead of the
stubs. The receipt records the keys. Four tests were added, one of them showing `--env` caught
setting the value too early. The positive test failed against a harness whose function skipped
the exports. The two-node Aurora job was the first submission checked with `--module-env`.
`conventions/batch-scripts.md` step 9 gained one sentence.

**An unexplained suite failure.** The first full run after the two-node stack update reported a
test failure. The harness keeps no suite output, so the test is unidentified. Four reruns on the
unchanged tree passed all 605 tests. The change touched only YAML and notes, so an intermittent
test is the likely cause, but this is not established.

## 2026-10-01 — Four intake items from a QUDA pull-request review

A QUDA pull-request review on DeltaAI ran in user mode and recorded five candidates in its own
working directory. The operator switched to developer mode and approved four: items 1, 2, 3 and 5
below. Item 4, a billing observation, was not taken up.

1. **Dry-run harness 1.5.1: a perturbed directive now reaches the run.** `main()` read the
   script's directives from the original text before the job copy was perturbed. So a `--negative`
   that edited the working-directory directive ran unperturbed and was recorded as a guard that
   never fired. Directives are now read from the perturbed copy. A missing working directory is
   refused with the reason, since the scheduler's fallback is not modelled. Two tests were added,
   and both failed against 1.5.0. The submission guard's minimum harness version is unchanged:
   a 1.5.0 receipt was never wrongly marked fired, only wrongly marked unfired.
2. **QUDA ctest's absolute launcher.** `QUDA_CTEST_LAUNCH` is built from the MPI launcher that
   CMake resolves, and every registered case records it as an absolute path. A dry run of a
   ctest-driven job therefore called the real `srun` on the login node. Nothing was allocated,
   because each call failed against the harness's fake job id. The universal half went into the
   batch-script leaf's stub bullet; the QUDA half went into `software/quda/build.md`.
3. **DeltaAI `ghx4-interactive`: one job per user, queued or running.** NCSA's running-jobs page
   states it, and three same-moment submissions were rejected with `QOSMaxSubmitJobPerUserLimit`.
   Recorded as `maximum_submitted_per_user: 1`, using the key `machines/vista` already uses, with
   the consequence in the notes. The same page gives the partition a charge factor of 2.0, against
   1.0 for `ghx4`; the operator approved recording it after the review's ledger had counted
   interactive GPU-hours at 1.0. It is recorded as `charge_factor: 2.0`, with a sentence in the
   notes. The profile's `charge_basis` still describes the fraction that is charged, and the factor
   multiplies it.
5. **Refuse non-finite values before scoring.** A comparison tool's `max()` dropped a NaN, so a
   NaN-carrying leg scored as agreement. Added to the diagnostic-rig leaf with its IEEE mechanism.

**Reconciliation (obligation 11).**
- Batch-script leaf: the step 9 "Present the scheduler's environment" bullet says the working
  directory is what the directive pins. *Confirmed*: 1.5.1 now holds it for negative runs too.
  The "Negative test" bullet was *amended*, and the "Make sure the stubs win" bullet *amended*.
  No other statement in the leaf concerns directive perturbation or absolute launch paths.
- `software/quda/build.md`: no prior statement about ctest's launcher.
  `software/quda/development.md` says to "run the relevant CTest registration". *Confirmed*:
  the new text says how to do that from a batch script, not whether to.
- DeltaAI notes and profile: the interactive-limit sentence was *amended*. The profile's three
  existing interactive limits are *confirmed* unchanged. The notes' statement that oversized CPU
  or memory requests can raise the charged fraction, and the profile's `charge_basis`, are both
  *confirmed*: the factor multiplies the fraction and replaces neither.
- Diagnostic-rig leaf: the "Evidence and limits" statement that the rules are empirical was
  *amended*, to name this rule's mechanism.

## 2026-10-02 — Ten intake items from a closed staggered-MG tuning campaign at 0.06 fm

A staggered-MG tuning campaign at 0.06 fm closed and carried staged entries to the handbook. The
operator declared developer mode and approved items 1-8, asked whether item 9 still had anything to
add (it had), and approved item 10, a defect found while running the suite. For items 6-8 the
operator decided the publishability class: iteration counts, contraction rates, memory figures
and cost ratios measured on this spacing may be published, without the ensemble's identity. That
decision is recorded in the working directory under §ensemble-numbers rule 4, not here.

1. **MMA colour pairs.** With `use_mma true`, QUDA's coarse-to-coarse UV/VUV kernels exist only for
   ten listed (fine, coarse) colour pairs (`lib/coarse_op_mma_launch.h`, identical at `b6998853`
   and `00c7ef33d`). The leaf's colour rule and the decomposition tool's colour check both passed
   `nvec 1 = 32, nvec 2 = 96`, which then aborted at the first coarse-to-coarse build, after the
   level-1 generation had been paid for. The tool gains `QUDA_MMA_COARSE_COLOR_PAIR`. Two existing
   memory tests had used the uninstantiated pair `64 -> 32` with `--mma`. Their `nvec 2` moves to
   `64`; neither asserted a value that depends on it.
2. **`quda-mg-observables.py` 1.5.0: unbatched level-1 setup streams.** At a batch width of 1
   (`nvec % 16 != 0`) QUDA prints no `n = <j>`, so the tool reported `setup_l1_capped_fraction
   unavailable` for a build whose 24 streams had all stopped at the cap. The tool had no test
   file; one is added. Against the old tool, 7 of its 9 cases fail. Over 65 real logs, the only
   pre-existing field that changed is that build's.
3. **`quda-mg-observables.py` 1.6.0: `first_cycle_contraction`.** The contract defines it and the
   tool never emitted it. It is now emitted per solve, `;`-joined, matching an independent trace
   extractor on every log compared.
4. **`milc-proofread-input.sh` 1.3.0: the I/O-node geometry rule.** MILC terminates in layout
   initialisation when an `ionode_geometry` extent does not divide the matching `node_geometry`
   extent, after the parse has passed. It is now checked statically, before the parse. The source
   is `generic/layout_hyper_prime.c`, identical at `32e18069` and `6b9b8a06`.
5. **`milc-compare-fnal-correlators.py` 1.1.0: one `--job-id` per file.** A tested run compared
   against a separate reference run carries two `JobID`s, and the single value made that
   comparison impossible without editing copies.
6. **Hierarchy-and-setup: the coarsest-volume ordering fails at 0.06 fm.** Three four-level
   hierarchies; the KD pseudo-fine coarse solve decided the outcome. Two of them share the second
   block and the coarsest grid, so the first block's shape alone moved the result.
7. **Memory: a width-1 setup sits `27.6%` below the model.** Recorded as a scoped observation, not
   a refit.
8. **Tuning: a coarsest-degree scan through MILC measures a (degree, basis) pair.**
9. **GPU-aware MPI device contexts: when the first-sample check can be read.** Includes a 36-node
   confirmation of the budget.
10. **`milc-proofread-input.sh` 1.2.1: core files from the `ldd` probe.** On a Perlmutter login node,
    `ldd` on the suite's shell-script stand-in ran `/lib/ld-linux.so.2 --verify`, which crashed and
    left a 32-bit core file in the caller's directory. Running the suite from the handbook root
    would therefore have left an untracked file, which the next session's freshness gate stops on.
    The probe now runs under `ulimit -c 0`. A test records the probe's core limit, with the
    caller's limit raised first; it fails against the unfixed tool.

The pre-commit harness ran without the handbook tool Python: its runner selected a
module-provided interpreter carrying `yaml` and `jsonschema`. All 625 tests passed.

**Reconciliation (obligation 11).**
- `staggered-multigrid.md`, geometry constraints. The MMA colour bullet is *confirmed* as a
  necessary condition, and the pair rule is added beside it. The tool paragraph, which named only
  `QUDA_MMA_COARSE_GAUGE_COLOR`, was *amended*. The `QUDA_MULTIGRID_NVEC_LIST` statements are
  *confirmed*: the pair check is independent of them. No other statement in the leaf, or in
  `tuning.md`, concerns MMA legality.
- `diagnostics.md`, extraction contract. The `setup_l1_iters` bullet was *amended* to name both
  line shapes. The `first_cycle_contraction` bullet is *confirmed*, with one sentence on the
  tool's output form. The "one-cycle screen" section is *confirmed* unchanged.
- `ks-spectrum.md`, proofread section. Line 99 says the input's `node_geometry` is read but never
  acted on: *confirmed*, since that is why the check is static. "What it does not cover" names a
  wrong `node_geometry`: *confirmed*; a non-dividing pair is now covered, and a merely wrong one is
  not. `ks-measure.md`'s parallel section is *amended* with a pointer. The QIO leaf's one-I/O-node
  workaround is *confirmed* consistent: `1 1 1 1` divides every geometry, and it is the intended
  coarser partition the new default exempts.
- `ks-spectrum.md`, correlator comparison paragraph: *amended* for per-file `JobID`s.
- `hierarchy-and-setup.md`. The 0.09 fm paragraph is *confirmed*: that population kept the
  ordering. The new 0.06 fm paragraph sits beside it. The inadequate-coarsest-grid signature
  bullet was *amended* with a pointer to the upstream case. The aspect counter-evidence paragraph
  is *confirmed*.
- `staggered-memory.md`. "The floor at a fixed placement is phase A" was *amended*: its 4% figure
  for `nvec_1` 64 against 24 is the model's, and a measured pair differs by about a third. Its
  invariance to blocks, coarse counts, deflation and MMA is *confirmed*. The three-level
  over-prediction at `nvec_1` other than 64 is *confirmed*: it points the same way. The
  setup-workspace paragraph is *confirmed*, and the observation follows it.
- `tuning.md`. The `maxiter`/basis-size sentence is *confirmed*; the new paragraph states its
  tuning consequence. The terminal-side-optimum paragraph is *confirmed* and cited.
- `gpu-aware-mpi-device-context.md`. The first-sample check was *amended* to say when it can be
  read. The mechanism section ("created during `MPI_Init`") is *confirmed* unchanged: the new
  observation fixes when the surplus is visible, not when it is created. The scope section is
  *confirmed*.

## 2026-10-02 — Three build facts from a DeltaAI QUDA/MILC rebuild

A debugging session on DeltaAI reviewed and rebuilt the operator's QUDA and MILC build scripts
on a `gpu-gh200` login node: QUDA `00c7ef3` (`develop`) as an all-tests `milc-cg`-shaped build,
then MILC `6b9b8a0` `ks_spectrum_hisq` and a baryon target against it. The operator switched to
developer mode and approved three findings, applied as five commits.

1. **DeltaAI also installs `libquda_test.so` to `lib64`.** Without `CMAKE_INSTALL_LIBDIR`,
   `GNUInstallDirs` chose `lib64` under CMake 3.28.3, and `ldd` on an installed
   `usqcd/bin/staggered_invert_test` reported the library `not found`. This is the mechanism
   `software/quda/build.md` already gave, observed on a second machine. That leaf now names
   DeltaAI. The DeltaAI `quda-cuda12-milc-cg-2026q3` notes add the option to their configure
   command, with a paragraph. Its `stack.yaml` is unchanged, because the validated build did not
   use the option. The validated run executed build-tree tests, so it could not have seen this.
2. **QUDA's configure reaches three hosts, and one is a redirect target.** `cmake/CPM.cmake`
   downloads CPM from a GitHub release URL, which redirects to
   `release-assets.githubusercontent.com`. Under a sandbox allowing only `github.com`, configure
   failed in `CPM.cmake` with an HTTP error, then `Unknown CMake command "CPMAddPackage"`.
   `curl -sSIL` showed the redirect, and the sandbox's denial report named the refused host.
   With that host allowed, configure and the build completed. The host list went into
   `software/quda/build.md`, with QMP, QIO and CCCL from `github.com` and Eigen from `gitlab.com`
   read from `CMakeLists.txt`. The software-independent half — an allowlist matches the request
   host, not a redirect target — went into `conventions/agent-sandbox.md` as an `[observed]`
   section, and that leaf's `load_when` now names network-service faults.
3. **`QUDA_MAX_MULTI_RHS_TILE` is a staggered-dslash register tile.** The operator said it is a
   performance option that applies beyond multigrid. Read at `b699885` and `00c7ef3`: it sets
   `StaggeredArg`'s default `n_src_tile`; the kernel falls back to smaller tiles when fewer
   right-hand sides remain; `n_rhs_tile` is part of the dslash tuning key; and multi-source
   solves reach the same dslash through `invertMultiSrcQuda`, which the MILC interface's
   `qudaInvertMsrc` calls. The source makes no claim about speed, so none was recorded. Added to
   `software/quda/project.yaml` with three citations. The `milc-cg` profile was not changed,
   because no stack validates the tile there.

Not proposed: the run-time `libgomp` resolving from the NVIDIA HPC SDK directory ahead of
GCC's, because nothing has shown a consequence; the dead `/usr/uumath` link path in MILC's
`Makefile`; `make clean` keeping MILC executables; and the session's build times, which were
measured on a heavily loaded login node.

The pre-commit harness ran without the handbook tool Python, through the runner's fallback
interpreter. All 625 tests passed on each of the five commits.

**Reconciliation (obligation 11).**
- `software/quda/build.md`, install-libdir paragraph: "observed on Vista" was *amended* to name
  DeltaAI. The mechanism and the reinstall-without-reconfigure sentence are *confirmed*.
- Stack notes setting `CMAKE_INSTALL_LIBDIR=lib` — Vista CUDA 12 and 13, Horizon, Aurora — are
  *confirmed*. The Frontier and Perlmutter QUDA notes do not set it and were *left unchanged*,
  because the `lib64` choice has not been observed there.
- The three DeltaAI notes and the Frontier and Perlmutter notes that put `usqcd/lib64` on
  `LD_LIBRARY_PATH` are *confirmed*: harmless with the option set, and needed without it.
- Every stack's "configuration downloads Eigen, QMP, QIO and CCCL" sentence is *confirmed*: CPM
  is the fetcher, not a dependency. Every `network_required_at_configure: true` is *confirmed*.
  The build playbook's clone-authorization rule is *confirmed* and does not concern configure.
- `conventions/agent-sandbox.md`: no prior statement concerned network redirects. The
  credential-lock and placeholder sections are *confirmed* unchanged.
- `software/quda/build-profiles.yaml` (`mg-staggered` sets the tile to 3) and the Perlmutter
  `quda-cuda13-mg-staggered-2026q3` notes are *confirmed*. `internals/autotuning.md`, whose key
  description already lists "right-hand-side count and tiling", is *confirmed*.

## 2026-10-05 — Kill-on-bad-exit and a time limit for every launcher step

A second intake from the DeltaAI QUDA pull-request review (the first is the 2026-10-01 entry). In
one job, every two-rank step followed a one-rank leg. In each of them one rank aborted at QUDA's
device selection while the other stayed blocked until the twelve-minute step limit. The job reached
its walltime and lost two GPU-hours, charged at the interactive factor of 2.0. Every later script
passed `-K` and a per-step `--time` set from measured leg times, and those jobs completed: one
two-rank rig ran twelve legs with no step left waiting. Later, a QUDA error path hung instead of
exiting. Its ten-minute step limit stopped it, and the remaining legs ran.

The option semantics were read from the installed `srun(1)`, Slurm 25.11.8. `--kill-on-bad-exit`
overrides the site's `KillOnBadExit`, and `--time` "applies to job and step allocations". DeltaAI
runs Slurm without a local configuration file, so its `KillOnBadExit` value was not read; the job's
behaviour shows the step was not ended. The rule went into the batch-script leaf, and the option
names went into the Slurm surface as four optional keys, so the leaf names no scheduler's flags.
PBS has no parallel launcher in its surface, so it gains nothing.

Not recorded: why the rank aborted. A probe using the same launch line as the job's first step saw
both GPUs, and the review's explanation (the previous step's GPU not yet released) was never shown.
So the explicit per-step GPU request the review also added is not a rule. A checker note for a
multi-task step without kill-on-bad-exit was not added.

**Reconciliation (obligation 11).**
- Batch-script leaf, "`set -e` does not reach inside a job step": *confirmed*. The new paragraph
  says how to make the launcher's status report a partial failure.
- "Step creation retries rather than failing … bound that retry": *confirmed*. It concerns a step
  that cannot start, not one that started and stalls.
- Step 9 positive control, "that step waits for the allocation until the walltime ends":
  *confirmed*. A refused step is a different cause.
- "Do not fail fast when independent legs sit behind a queue wait": *confirmed*. The new paragraph
  names the step time limit as what makes that policy safe against a hang.
- Monitor sections ("never as a job step"; the per-node sampling paragraph's overlap option):
  *confirmed*. Neither concerns task failure or step time.
- `diagnostic-rigs.md` "Let an independent leg fail alone" and `running.md`'s step exit codes:
  *confirmed*.
- The DeltaAI `milc-cuda12-quda-wilson-flow-2026q3` notes already launch with `srun -K`:
  *confirmed*, and consistent.
- `scheduler-surfaces.yaml` had no field for launcher failure or step time. The Vista and Aurora
  site launchers' equivalents are left unrecorded, as unestablished.

## 2026-10-05 — The DeltaAI login node's per-user memory cap

From the same QUDA pull-request review. Two QUDA builds at `-j16` on a DeltaAI login node stalled
at 84%, on the same files, and each time the agent session stopped responding. The user's control
group on the login node has `memory.high` 16 GiB and `memory.max` 20 GiB: read on 2026-10-03, and
again on 2026-10-05 on `gh-login02`. One compile process of that configuration reached 13.4 GB of
maximum RSS in an earlier build. The kernel's documented behaviour above `memory.high` is to
throttle and reclaim from every process in the group, which fits a stall of the build and the agent
together. It is still an inference, because the group's event counters had been reset by the time
they were read. The same configuration built on a compute node at `-j6`.

The value went into the notes with an inline evidence tag, not into `machine.yaml`. The profile's
evidence is site documentation and this is a reading of the system. No tool consumes it, so the
notes are its one home. The configuration that needed 13.4 GB per process belongs to an unmerged
QUDA branch, so the notes give no figure for it; they point to the per-process peaks the
validated stacks already record.

**Reconciliation (obligation 11).**
- DeltaAI notes, "Place builds deliberately": the compiler-wrapper paragraph and "A compute-node
  build is a scheduler job" are *confirmed*.
- `machine.yaml` `build_environment`: login is `intended_for` compilation, and compute's `use_for`
  includes memory-intensive builds. Both *confirmed*. The new paragraph says where the boundary
  sits on the login side.
- `playbooks/build-lqcd-stack.md`, "use the machine profile … to cap build parallelism" and "Do
  not describe maximum per-process RSS as aggregate build memory": *confirmed*. The new sizing
  rule uses per-process RSS as a per-job factor, not as an aggregate figure.
- `software/quda/build.md`, "respecting the machine's build-placement and parallelism": *confirmed*.
- The DeltaAI `quda-cuda12-milc-cg-2026q3` and wilson-flow stack costs (login, `--parallel 8`,
  recorded per-process maximum RSS): *confirmed*. Eight jobs at that peak stay under 16 GiB.

## 2026-10-05 — Sandbox: the controller-contact message, bare queries that still fail, a full home

From the same QUDA pull-request review, four observations about the agent sandbox, each seen once
and tagged `[observed]` in the leaf.

1. The submission client reported that it could not contact the controller three times from inside
   a shell loop, and twice more on first attempts whose shape the workspace log does not record.
   Nothing was submitted, and a bare retry succeeded each time. The leaf named that message as what
   a real outage looks like, as the counterpart to the sandbox's address-family signature. That
   half was wrong, and it is removed.
2. A bare `sacct` that had worked failed later with the address-family signature, and every later
   re-query in that campaign failed. The leaf's table said the bare form works. That stays true as
   the necessary shape, and the leaf now says it is not sufficient. It points to the batch-script
   leaf's teardown capture, which the review relied on throughout.
3. `accounts` (NCSA's account listing) and `sacctmgr` failed even as bare commands, and `quota`
   reported `Connection refused`. The operator ran them.
4. Bisection builds exhausted the home quota. The sandbox then could not write its settings-file
   placeholder, and no command could start. The operator freed space from their own shell.

**Reconciliation (obligation 11).**
- "A real outage does not look like this — it reports an inability to contact the controller":
  *amended*. The address-family rule is kept, and the converse is withdrawn.
- The invocation table and "It succeeds only when the query is the entire command": *confirmed*.
  The new paragraph adds that the bare shape can still fail.
- "The submission client fails differently again" (ownership complaint, segmentation fault):
  *confirmed*. A second face is added beside it, not in place of it.
- "Submission usually still works … Retry bare before concluding anything": *confirmed*. It
  covers the new face unchanged.
- "A hang is the same cause wearing a different face": *confirmed*.
- The placeholder section: *confirmed*. The new section follows from it.
- `batch-scripts.md`'s teardown accounting section: *confirmed*, and now pointed to.
- The DeltaAI notes and `running.md` make no statement about the sandbox: nothing to reconcile.

## 2026-10-05 — First QUDA incident: errorQuda's exit path corrupts the heap

From the same QUDA pull-request review, and the first file under `software/quda/incidents/`. The
review attributed a glibc `double free or corruption` after `errorQuda` to the base commit
`00c7ef33` (`develop`), and recorded one float-float run that hung instead of aborting. Rereading
the outputs for this entry widened both points. All thirteen recorded `errorQuda` exits printed
the heap error: six eigensolver-test legs, and seven MILC `ks_spectrum_hisq` aborts on solver
divergence. In the hanging leg, QUDA's own allocator reported an invalid host-pointer free in
`ColorSpinorField::destroy()` before the garbage-named tunecache file appeared.

Filed as an incident because no mechanism is known. It is graded `reproduced` with thirteen
observations, and the file says that only one is on `develop` and that the rest are builds of an
open pull request. The only source claim is the `errorQuda_` save-then-abort order, read at
`00c7ef33`. No upstream issue was searched for beyond the review's own records; the file asks for
a report.

**Reconciliation (obligation 11).**
- `modes/debugging.md` rule 16, an error path that is itself what dies: *confirmed*. This is an
  instance, and the incident points to the first `ERROR` line accordingly.
- `software/quda/solvers/eigensolver.md`, TRLM exhausting `max_restarts` calls `errorQuda`, "the
  fatal handler": *confirmed*. The incident says what that handler then did.
- `software/quda/solvers/staggered-memory.md`, "a silent abort with no error text is a device
  out-of-memory": *confirmed*. It concerns aborts with no `ERROR` line; this one always has one.
- `software/quda/development.md` on always-on `errorQuda` checks: *confirmed*. It concerns where
  to call `errorQuda`, not what happens after.
- `software/quda/internals/autotuning.md` on tunecache files: no statement concerns a
  garbage-named file. Nothing to reconcile.
- `conventions/batch-scripts.md`, the step time limit from the 2026-10-05 entry: *confirmed*, and
  pointed to.

## 2026-10-05 — Bisecting with one job when builds are free

From the same QUDA pull-request review. A double-double result changed deterministically between
two heads of the pull request, nine commits apart. Builds on the login node cost no allocation,
while the interactive queue admits one job per user. So the review built the variant at each of the
seven library-changing commits, plus fresh rebuilds of both endpoints, and ran one ten-leg job in
history order. A scorer, negative-tested beforehand, required a single old-to-new transition and
named one commit. Both fresh endpoints reproduced their references bitwise.

Filed as a section of the diagnostic-rig leaf, not as a debugging-mode rule, because the mode
document is loaded at the start of every debugging session and the rig leaf only on demand. The
leaf's `load_when` now names bisection, so routing finds it from that word. The named commit's
change was algebraically exact, and a host test of it found no difference; the mechanism was
inferred but not demonstrated. That gave the section's closing rule. No figure from the case is
recorded beyond the leg and round counts.

**Reconciliation (obligation 11).**
- Rig leaf, "A positive control" and "A matched control at the same work count": *confirmed*. The
  fresh endpoint rebuilds are this section's positive controls.
- "Let an independent leg fail alone, and put the controls first": *confirmed*. The endpoint legs
  sit at the ends of history order, and the scorer reports a missing leg rather than skipping it.
- "A clean result the rig did not earn" (completeness before negative checks): *confirmed*. The
  scorer's missing-leg refusal is the same rule.
- "Evidence and limits": *amended*, to name this section's source and mechanisms.
- `measurement.md`, "A deterministic-looking observable is not a determinism claim": *confirmed*,
  and pointed to rather than restated.
- `modes/debugging.md` rule 3 (reproduction fingerprint) and rule 19 (single-variable results):
  *confirmed*. A bisection is a single-variable experiment over revisions, and its endpoint
  rebuilds are a fingerprint check.
- `software/milc/quda-linkage.md` (each MILC binary loads the QUDA it was linked against):
  *confirmed*. The section states the check generically.
- `conventions/agent-sandbox.md`, full home quota: *confirmed*, and consistent with the
  quota-sizing sentence.

## 2026-10-05 — Float-float findings from the lattice/quda#1654 review parked until merge

The review's findings about QUDA's float-float storage and reductions concern an open pull request
(state checked on GitHub on 2026-10-05; head `14fd699d8`). Its commits can still be rebased or
dropped, which is the reason the split-grid row parks unmerged work. So this session admitted
none of them, and added a §5 row with "the pull request merges" as the trigger. The row names the
classes of knowledge waiting there and the first admissions to make. Everything from the review
that did not depend on the branch landed in the five entries above.

**Reconciliation (obligation 11).**
- The split-grid deferred row: *confirmed*. Same reasoning, a different branch.
- The QIO / QUDA #1655 deferred row: *confirmed*. Unrelated defect, and no overlap.
- `software/quda/development.md`: no statement concerns float-float storage. Nothing to reconcile
  until merge.

## 2026-10-05 — A sixth work mode: engineering

The operator proposed a work mode for developing software such as QUDA and MILC. None of the five
fitted. Debugging forbids broadening a fix into a feature or refactor. Tuning owns source changes
only when they are kept because they measured better. Performance, benchmarking and production do
not change source at all. The lattice/quda#1654 review, a review and validation of another
author's change, had no natural mode. The operator first proposed the name *development* and then
chose *engineering* from two candidates. *Development* was rejected because it is a near-homonym
of developer mode, so a work-mode declaration could be read as a grant of handbook write access.
*Implementation* was rejected because the handbook already uses the word in 41 lines for a
software's realization of a solver. The mode document points to `modes/debugging.md` for the
state table, the independent-reference rule and layered validation, rather than restating them.
It also defers software-specific rules to `software/<name>/development.md`. Tier 0 had 23 bytes
of headroom before the change.

`tests/test_work_modes.py` now holds the mode list in `AGENTS.md`, the question in
`playbooks/start-session.md` and the documents in `modes/` to one set. It also refuses a work
mode that shares a stem with a handbook mode, and requires every work mode to route to the
batch-script and repeated-work conventions. Its first test was run against the tree with only
`modes/engineering.md` added and failed, as intended.

**Reconciliation (obligation 11).**
- `modes/debugging.md`, "Do not broaden a correctness fix into a feature, optimization, or
  refactor": *amended*, to name engineering and tuning as the modes that work belongs to.
- The transition sentences closing `modes/debugging.md`, `modes/tuning.md`,
  `modes/performance.md`, `modes/benchmarking.md` and `modes/production.md`: *amended*, to list
  engineering.
- `modes/tuning.md`, "Trials that change source": *confirmed*. It still owns source changes
  selected by measurement, and the engineering mode points to it.
- `modes/benchmarking.md`, "Do not modify project code or parameters to improve a measured
  result": *confirmed*. It recommends tuning, performance or debugging, and an optimisation is
  still not engineering.
- The `ARCHITECTURE.md` decision rows "Work mode", "Performance and tuning boundary" and
  "Development conventions": *confirmed*. A new row records the engineering mode and its
  boundaries.
- `software/quda/development.md` and `software/milc/development.md` ("independently of work
  mode"): *confirmed*. They remain the home of software-specific code-change rules.

## 2026-10-05 — Where a MILC-facing QUDA change belongs: `software/quda/interface-layers.md`

The operator asked for engineering-mode knowledge about the boundary between QUDA's core and its
interface code. They relayed upstream maintainer guidance from the lattice/quda#1654 review: the
MILC adapter is the boundary and must speak IEEE host types, so anything that touches QUDA's
native storage belongs inside QUDA, and some adapter loops should eventually move. The session
read QUDA `develop` (`00c7ef33d`) and MILC `develop` (`6b9b8a06`) to establish what is true there
rather than on the reviewed branch.

What source showed:
- The layering is core, then the public `quda.h` API in `interface_quda.cpp`, then application
  adapters. A public entry point converts host data to QUDA storage by assigning a CPU reference
  field to a device field.
- At that revision four adapter functions compute inside the adapter.
- `qudaExactCurrent` decodes a raw device buffer by precision. Its own comment says this is
  because the generic spinor copy lacks the one-colour shape.
- `QUDA_INTERFACE_MILC` gates only the MILC gauge orders and not the adapter source. That
  corrects the `project.yaml` meaning, and it was also checked at the record's own commit
  `b699885`.
- MILC signals link refresh in band with `num_iters = -1`.
- `QudaInvertArgs_t` has no size guard.
- QUDA `develop` defines `qudaExactCurrent`, while MILC `develop` has no caller of it.

Nothing specific to float-float was admitted: the reviewed branch's move of the exact current
into the core, its storage type, and its division fix stay parked under the §5 row, which now
also names this leaf for re-reading on merge. The maintainer guidance is cited descriptively
without quotation or attribution, and the operator cleared that at the approval step. The claim
that a direct `quda.h` call leaves the adapter's statics stale is labelled inferred, because it
was read from source and not exercised.

**Reconciliation (obligation 11).**
- `software/milc/development.md`, "Calling into QUDA from the application" (a public `quda.h`
  entry is reachable without a new include, so prefer an application-side line to a QUDA change):
  *confirmed* against `include/generic_quda.h`. A sentence was added naming where new device work
  goes, and the leaf qualifies direct `quda.h` calls that touch adapter-managed resources.
- `software/quda/development.md`, "Preserve interface and build contracts" (`quda.h` changes
  update `check_params.h` and the Fortran mirrors): *confirmed*. The leaf points to it rather
  than restating it. A pointer section to the leaf was added before it.
- `software/quda/project.yaml`, `QUDA_INTERFACE_MILC` ("Builds the MILC application interface and
  MILC field ordering"): *amended*. The adapter source is compiled unconditionally.
- `software/quda/internals/milc-deflation-space.md`, "Exact-current preconditions": *confirmed*.
  It describes the same function's preconditions and host-precision handling, and no statement
  conflicts.
- `software/milc/quda-linkage.md` (an executable binds the QUDA it was linked against):
  *confirmed*, and cited for the relink a signature change forces.
- The stack notes and solver leaves that pass `-DQUDA_INTERFACE_MILC=ON`: *confirmed*. Their
  builds need the MILC gauge orders, which is what the option provides.

## 2026-10-05 — MILC's QUDA host-side helpers, and two corrected MG build claims

The operator asked for engineering-mode knowledge of MILC's `generic_quda.h` helpers. The session
read MILC `develop` `6b9b8a06` (the commit every MILC stack here pins) together with QUDA
`develop` `00c7ef33d`, and wrote `software/milc/quda-host-helpers.md`. All of it was read from
source and none of it was exercised.

What it records:
- Which header helpers are live. Five have no caller, and two carry swapped comments.
- `make_lattice()` initializes QUDA and pins the whole site array.
- QUDA reads the site struct in place through runtime offsets. The momentum offset is 0 without
  `MOM_SITE`.
- `qudaAllocateManaged` silently becomes pinned memory unless QUDA's own header defines
  `USE_QUDA_MANAGED`, which happens only for CUDA at compute capability 6.0 or higher.
- `WANT_*_GPU` acts through both object selection and `USE_*_GPU` defines, and
  `USE_KS_CONT_GPU` is read by no source.
- `ks_meson_mom_quda.c` keeps unchecked local copies of QUDA's contraction declarations. They
  match QUDA today.

`software/milc/project.yaml` now names the define each switch produces. It also gains
`WANT_EIG_GPU`, `WANT_KS_CONT_GPU`, `WANT_CL_BCG_GPU`, `WANT_GA_GPU` and `WANT_MULTIGRID`.

Two existing claims were wrong at the same commit, and both were corrected:
- **"`MULTIGRID` is a `KSCGMULTI` define, not a `WANT_*` switch."** At `6b9b8a06` the top-level
  Makefile adds `-DMULTIGRID` from `WANT_MULTIGRID=true` in a `WANTQUDA` build, and `CGPU` reaches
  `CFLAGS` through `DARCH`. The 2026-09-02 entry above states the original claim; it stays as
  written, being an episode.
- **"`-DMULTISOURCE` selects the dispatch that reaches `qudaInvertMsrcMG`."** No source reads the
  macro (only the unrelated `MULTISOURCE_SET` enumerator), and the Makefile lists it as
  deprecated. The block MG path is guarded by `HAVE_QUDA && MULTIGRID` and chosen at run time.

The stack note's phrase that a missing `-DMULTIGRID` surfaces only when "a run silently takes the
CG fallback" was removed rather than corrected, because source does not support it: both MG
solve paths print an error and terminate without the define, and `rebuild_type` is not parsed.
That too was read from source, not exercised. The stack's own build, and its validation, are
unaffected: it did carry `-DMULTIGRID`.

**Reconciliation (obligation 11).**
- `machines/perlmutter/stacks/milc-cuda13-quda-ks-spectrum-mg-2026q3/notes.md` item 2:
  *amended*, as above. It also no longer cites a `WANT_MULTIGRID` row that `project.yaml` never
  had.
- `software/milc/build-profiles.yaml`, `ks-spectrum-hisq-quda-mg` notes 1–3: *amended*. Note 1
  keeps the profile's actual `KSCGMULTI`. Notes 2 and 3 state the two sources of `-DMULTIGRID`
  and the real guard.
- `software/milc/build-profiles.yaml` and `software/quda/build-profiles.yaml`, "`WANT_FN_CG_GPU`
  forces `WANT_EIG_GPU`": *confirmed*.
- `software/milc/development.md`, "Confirm which object the target actually builds": *confirmed*.
  The leaf cites it for object selection. A pointer to the leaf was added under "Calling into
  QUDA".
- `software/quda/interface-layers.md`, "MILC reaches QUDA through one header and one
  initializer": *confirmed*, and it now points to the leaf.
- `software/quda/internals/managed-memory.md` (`qudaAllocateManaged` bypasses the prefetch
  gate): *confirmed*. The leaf adds that MILC reaches that path only on CUDA, and cites the
  managed-memory leaf for the cost.
- `software/milc/applications/wilson-flow.md` (cites `generic_quda.h` lines 43–82, the link-copy
  helpers): *confirmed*. Those helpers are live.
- `software/milc/project.yaml`, the existing `WANT_*` meanings: *amended* to name each define.
  The "QUDA ..." wording became "accelerated ...", because Grid reads some of the same switches.

## 2026-10-07 — MILC PR #93: multi-shift mixed precision, and a wrong precision claim

MILC `develop` merged six pull requests on 2026-10-06; the handbook's MILC leaves were observed
on `6b9b8a06`, the parent of the first merge. This entry covers PR #93 (`a5f8f9fa`), which
makes the QUDA multi-shift solver pass `mixed_precision 2` under `MAX_MIXED` when the zeroth
residual exceeds 3e-5 and the shifted residuals' min/max ratio exceeds 4e-3, and 1 otherwise.
Before the merge it passed 1 under either setting. Read from source, not run.

Checking what `2` means found a claim wrong since the profiles were written:
`software/milc/project.yaml` said `WANT_MIXED_PRECISION_GPU` value 2 is "double-single", and
both `ks_spectrum` profiles claimed "double with double-single QUDA solves". The Makefile
maps 2 to `-DMAX_MIXED`, the CG call sites pass that as `mixed_precision 2`, and QUDA's MILC
interface maps 2 to half-precision sloppy fields (QUDA `00c7ef33d`,
`lib/milc_interface.cpp`). Value 2 is double-half. `software/quda/solvers/staggered-memory.md`
already fitted "double precise, half sloppy", so the handbook contradicted itself.

**Reconciliation (obligation 11).**
- `software/milc/project.yaml`, `WANT_MIXED_PRECISION_GPU`: *amended* as above, with the
  multi-shift exception version-scoped to the merge.
- `software/milc/build-profiles.yaml`, both `precision` capabilities: *amended* to double-half.
- `software/quda/solvers/staggered-memory.md`, "double precise, half sloppy": *confirmed*.
- `software/milc/applications/ks-spectrum.md`, tadpole note naming `ks_multicg_offset_quda.c`:
  *confirmed*; it concerns the tadpole argument, which PR #93 does not touch.
- No validated stack record restates the sloppy precision.

## 2026-10-07 — MILC PR #95: a CMake build beside Make

PR #95 (merge `d2fd151f`, 2026-10-06) extends MILC's CMake build to most application
directories and documents it in `README_CMAKE.md`. The handbook keeps building MILC through
Make and no profile changes; `software/milc/project.yaml` now lists CMake as a build system,
links the README, and records the one thing a reader switching between them must know: the
GPU switches are spelled `GPU_*` there, not `WANT_*_GPU`.

The README's "known issues inherited from Make" table was checked against the Makefile path
for the one item that touches the handbook's profiles. It holds, and it held at `6b9b8a06`:
`WANTQUDA=true` drops `-DDBLSTORE_FN`, and a staggered target with no accelerated, Grid, or
QPhiX CG switch still selects `dslash_fn_dblstore.o`, whose first lines refuse to compile
without the define. Read from source, not compiled.

**Reconciliation (obligation 11).** `project.yaml` `WANTQUDA`: *amended*. `software/milc/build.md`
(Make invocation contract): *confirmed*, it makes no build-system claim. No other leaf names
the CMake build.

## 2026-10-07 — MILC PR #98: layout coordinates, no handbook change

PR #98 (merge `641f9253`) makes `setup_layout` take a rank's machine coordinates from QMP's
logical topology under `HAVE_QMP`, as `get_even_sites_on_node` and `io_node` already did;
before it, `setup_layout` used the lexicographic map. No handbook statement depends on the
rank-to-coordinate map, and no stack launcher passes QMP map options, so nothing changes.
Recorded so the next reader of `generic/layout_hyper_prime.c` citations knows the three
functions now agree.

## 2026-10-07 — MILC PR #100: the rebuild_type defect is fixed, and the grammar moved

PR #100 (merge `db6adc7d`, 2026-10-06) fixes the defect `staggered-inverter-types.md` had
recorded: the per-set `rebuild_type` of a `multisource` or `multicolorsource` set is now copied
into every propagator's control block, so `THIN` reaches the solver for every set type. Two
further changes ride with it. `single` sets with the `MG` inverter now read `rebuild_type` per
propagator, which an input written for `6b9b8a06` lacks, so such inputs fail to parse. And the
first solve after `qudaMultigridCreate` no longer runs a redundant MG update: the create
consumes the fresh-link signal and prints a line saying so. All read from source, not run.

The leaves keep the old behaviour as a version-scoped recipe rather than deleting it: the
validated `ks_spectrum` MG stack is pinned at `6b9b8a06`, where the recipe still applies.
`observed_on` stays at `6b9b8a06` in all three leaves; the PR #99 entry bumps it, because that
PR changes other statements in the same files.

**Reconciliation (obligation 11).**
- `software/milc/internals/staggered-inverter-types.md`, "Only a multimass set's
  `rebuild_type` reaches the solver": *amended* into a version-scoped section; the "Multigrid
  rebuild modes" table above it (`FULL`, `THIN`, `CG`, and the `CGREBUILD` default without
  `-DMULTIGRID`): *confirmed* at `a5f8f9fa`.
- `software/quda/solvers/staggered-multigrid.md`, "that signal is sent on the very first solve",
  "which is the first-solve case", and "a field the input can only set for one set type":
  *amended*, each scoped to the merge.
- `software/milc/applications/ks-spectrum.md`, input-structure item 4: *amended* with the
  grammar change and a pointer; its "Solver-dispatch heads-up" on `multimass` dispatch:
  *confirmed*.
- `software/quda/solvers/staggered-memory.md` and `software/quda/internals/milc-gauge-reconstruct.md`,
  "a thin update pays nothing": *confirmed*; neither says which set types can request one.
- `DEVLOG.md` 2026-09 entries describing the defect: episodes, left as written.

## 2026-10-07 — MILC PR #101: the baryon double reduction fix is on develop

PR #101 (merge `bcab3de7`, 2026-10-06) merges `6bd16fce`, which the `ks_spectrum` guide
already cited from the operator's rank-count comparison: it removes the second per-timeslice
`g_complexsum` in `spectrum_ks_print_baryon`, so `NUCLEON` and `DELTA` amplitudes no longer
scale with the rank count. The guide's statement needed only its version scope sharpened: the
fix is now an ancestor of every later `develop` checkout, while the validated `ks_spectrum`
stacks at `6b9b8a06` still carry the defect and still need the rank-count division.

**Reconciliation (obligation 11).** `software/milc/applications/ks-spectrum.md`, "Baryon
amplitudes scale with the rank count before `6bd16fc`": *amended* to name the merge.
`tools/milc-compare-fnal-correlators.py`: *confirmed*, it compares files and makes no
normalization claim. No stack record restates the baryon normalization.

## 2026-10-07 — MILC PR #99: exact current, a rewritten deflation flow, and three build changes

PR #99 (`feature/quda-exact-current`, merge `d17e9559`, 2026-10-06) is the largest of the six
merges. Everything below was read from the tip `a5f8f9fa` and QUDA `00c7ef33d`; nothing was
compiled or run.

What changed, and where it landed:
- The Gaussian-origin fix `9683296c` is on `develop`. `quark-source-types.md` is rescoped; the
  scalar and legacy loops still lack the guard.
- The QUDA CG wrapper now wraps the multi-source entry, deflates every parity a propagator asks
  for, disables deflation under a relative-residual request, and builds the space up front at
  mass zero through `load_evecs_quda`. `staggered-deflated-cg.md`, `staggered-inverter-types.md`
  and `milc-deflation-space.md` carry the before/after.
- Neither application cleans the QUDA deflation space between input sets, and QUDA's
  deflatable inverter restores an existing space with no link check, so a second gauge
  configuration in one process reuses the first one's eigenvectors. Recorded as a source-read
  hazard in the deflation-space leaf and both application guides; worth an upstream issue.
- The Makefile no longer forces `WANT_EIG_GPU` from `WANT_FN_CG_GPU`. Both `ks_spectrum`
  profiles now set it explicitly, which reproduces what the validated stacks compiled; five
  leaves restating the forcing were rescoped. `WANT_CURRENT_GPU` is new in `project.yaml`.
- `libraries/Make_vanilla` forces `CC = mpicc` after its `COMPILER` mapping, through merge
  `87e4529d`, and the application never passes `CC` to it. `build.md` records it; worth an
  upstream issue, since Cray environments lack the wrapper.
- `LDFLAGS += ${OPT}` joins the complete-LDFLAGS rule in `build.md`.
- `ks_measure` grammar: fat/long-link reload directives, `deflate` per mass set,
  `eigensolver_prec` on reload; the five-mass current writers add a strange-mass record.
- Debug output left in: per-rank lines around every GPU contraction, QIO debug verbosity during
  the eigenvector load. Both in `ks-spectrum.md` and `quda-host-helpers.md`.
- A single-precision build with host eigenvectors mismatches `double` declarations against
  `Real` APIs; recorded in `ks-spectrum.md` as read, not compiled.

Reviewed and not admitted: the `STAGE_EIG_TMP` define that copies eigenvector partfiles to
`/tmp` (no profile uses it); the stderr positional-argument fix in `remap_stdio_from_args.c`
(no leaf documents the positional arguments, and a new leaf is not owed by this review); the
partfile-directory name detection added to the serial gauge open and the `reload_serial` hint
on a failed parallel open (the dispatch asymmetry `gauge-read-dispatch.md` records is unchanged);
the Grid build script; the QIO serial/parallel argument added to the color-matrix reader.

**Reconciliation (obligation 11).**
- `software/milc/project.yaml`, `WANT_FN_CG_GPU` and `WANT_EIG_GPU`: *amended*;
  `WANT_CURRENT_GPU`: *added*; every other `WANT_*` meaning: *confirmed* at `a5f8f9fa`.
- `software/milc/build-profiles.yaml`, both forcing notes: *amended*; `WANT_EIG_GPU: true`:
  *added* to both profiles.
- `software/quda/build-profiles.yaml`, the forcing note: *amended*.
- `software/quda/solvers/staggered-deflated-cg.md`, even-parity-only (twice) and "build logic
  forces eigensolver support": *amended*; runtime-confirmation list: *amended* with the new
  lines; memory model "optionally both even- and odd-parity preserved spaces": *confirmed*, and
  now the ordinary case for a deflated odd solve.
- `software/quda/internals/milc-deflation-space.md`, `finalize_quda` and the lifecycle
  boundary: *amended*; exact-current preconditions: *confirmed*, with the MILC caller named.
- `software/milc/internals/staggered-inverter-types.md`, deflation interaction: *amended*;
  the four-inverter table: *confirmed*.
- `software/quda/solvers/eigensolver.md`, "MILC's non-multigrid deflation path is a third
  convention": *confirmed*; the unprefixed struct members are unchanged.
- `software/milc/applications/ks-spectrum.md`, the `u0` exception: *amended*; `total_iters`
  not an acceptance signal: *confirmed* (`solve_ksprop` untouched); output section: *amended*.
- `software/milc/applications/ks-measure.md`, input structure items 1, 2, 4 and the timing
  paragraph: *amended*; "no named `ks_measure` profile": *confirmed*.
- `software/milc/quda-host-helpers.md`, `static` helpers, `finalize_quda`, CGPU rule, local
  declaration copies: *amended*; the copies themselves still match QUDA's header: *confirmed*.
- `software/quda/interface-layers.md`, the forcing and the missing caller: *amended*; the
  adapter-debt list naming `qudaExactCurrent`: *confirmed*.
- `software/milc/build.md`, complete-LDFLAGS rule: *amended*; library section: *added*.
- `software/milc/internals/gauge-read-dispatch.md`: *confirmed*, no change.
- `software/quda/internals/milc-shift-interface.md`, consumer reachability through
  `f_meas_current.c`: *confirmed*.
- `tools/quda-mg-observables.py`, `CONGRAD5` regex: *confirmed* to tolerate the new `srcs`
  field.

## 2026-10-07 — The upstream-drift triage: reviews on drift, per merge, both directions

The operator proposed reviewing the handbook whenever a tracked software's `develop` moves.
The day's review of six MILC merges had cost most of its time reading diffs and re-verifying
claims; the worklist itself had come mechanically from the leaves' `sources`. So the review
became a triage tool and the cadence became "on drift", not "on every merge":
`tools/upstream-drift.py` compares each leaf's cited files, lines, commits, and pull requests
with a checkout's HEAD, measured from the leaf's `observed_on` when the citation is older,
and rolls the flagged leaves up per merge. The other direction — a cited feature-branch
commit or pull request becoming an ancestor of HEAD, the trigger several roadmap rows write
in prose — is checked the same way.

First live run, MILC `a5f8f9fa` and QUDA `00c7ef33d`, 15 s: 114 leaves, 617 citations, 72
leaves to review, 0 unresolvable. The MILC side is exactly the leaves this morning's review
did not re-observe (the two application guides, `timing.md`, `wilson-flow.md`, the gauge I/O
internals, `README.md`, `development.md`, `quda-linkage.md`), which is the honest state: they
were read against the merges but not re-pinned. The QUDA side is the backlog since
`b6998853`, led by PR #1446 (35 leaves) and #1651 (18), and is now obligation 7.4.

A first version measured drift from the cited revision and flagged every leaf re-observed
today, because their older blob citations name files that changed before the re-observation.
Measuring from `observed_on` removed those and left the worklist above. The test suite's
perturbation control disables the hunk-overlap check and expects the finer "cited lines
changed" status to vanish; it did. The test's fake Git identity first carried an
e-mail-shaped string, which the deny-list caught in the validator — the privacy check
reading the suite is what it is for.

**Reconciliation (obligation 11).** `ARCHITECTURE.md` §staleness "once per load": *confirmed*
and extended with the per-file mechanism; `playbooks/start-session.md` step 6: *amended*;
`modes/developer.md` while-editing list: *amended*; `ROADMAP.md` deferred rows whose triggers
read "the pull request merges": *confirmed*, now mechanically checkable. No leaf restates a
review cadence.

## 2026-10-07 — QUDA PR #1446: reproducible reductions, quad scalars, and a TRLM change

The first merge drained from the drift backlog, chosen because it touched the most leaves
(35). It is 139 commits and 356 files, but filtering the cited files' diffs for pure
`double`→`real_t` and `Complex`→`complex_t` renames and casts left a short residue: three
build options for the scalar and reduction types and the reduction algorithm, an advanced
nvcc-flags option, a second Gram-Schmidt pass per scalar-TRLM step, debug output for the
first two restarts of both Lanczos variants, and a per-component true-residual copy in the
block solve path. No `quda.h`, `enum_quda.h`, `check_params.h`, or MILC-interface
declaration changed. All read from source at the merge, nothing built or run.

What landed: `project.yaml` gains the four options, with the reproducible algorithm's
mechanism (binned accumulators on the device, bins gathered across ranks) stated as the
source states it and no claim beyond reductions. `eigensolver.md` records the two-pass
orthogonalization and the new debug output, version-scoped. Thirteen leaves whose citations
were touched by no earlier merge are re-pinned to `f2df42ac4`, not to HEAD, because the
merges after it have not been reviewed.

What the sequencing taught: `observed_on` can only move forward along first-parent history,
so a leaf also touched by an earlier merge (#1644, #1648) keeps its pin until that merge is
reviewed, however clean its #1446 residue. Six leaves are in that state. The two commits
`development.md` cites as "merged since observation" belong to #1644, not here.

Not admitted: the `blocksolve` true-residual fix (no leaf describes that path); the blas
instantiation cleanup; the CI pipeline rework; the fetched-dependency tag bump in the CUDA
target. The 14 validated-stack records the tool still lists are a tool defect, not drift:
their citations are pinned by design. Follow-up: skip `machines/*/stacks/` by default.

**Reconciliation (obligation 11).**
- `software/quda/project.yaml`: options *added*; every existing option meaning: *confirmed*.
- `software/quda/solvers/eigensolver.md`: search-space section *amended* (two-pass TRLM);
  block-silence paragraph *amended* (debug output); `Deflating <N>` forms, `Preserving
  deflation space of size`, completion-only eigenvalue printing: *confirmed*.
- `software/quda/solvers/staggered-cg.md`, `staggered-deflated-cg.md`, `staggered-memory.md`,
  `staggered-solver-selection.md`, the five `staggered-multigrid/` leaves,
  `internals/milc-deflation-space.md`, `internals/managed-memory.md`, `profiling.md`,
  `build-profiles.yaml`: *confirmed* at the merge and re-pinned.
- `software/quda/solvers/staggered-multigrid.md`, `internals/autotuning.md`,
  `internals/milc-shift-interface.md`, `development.md`,
  `software/milc/applications/wilson-flow.md`: *confirmed* for this merge's changes, pin
  unchanged pending #1644.
- `conventions/diagnostic-rigs.md`, "a repeat of the same binary reproduces it, bitwise or
  within a measured floor": *confirmed*; the new option is one way to narrow that floor and
  is routed from `project.yaml`, not restated there.

## 2026-10-07 — upstream-drift 1.1.0: stack records are not drift

The first live runs listed validated-stack records among the leaves to review: 34 of the 66
flagged after the PR #1446 review were `machines/*/stacks/*` files. A stack record cites the
commit it was built at and never moves, so upstream changes are not drift for it, and
counting them hid the real backlog. The tool now skips those paths unless `--include-stacks`
is passed, says which in its summary line, and the test suite's synthetic handbook carries a
stack record that must be absent by default and present with the flag. The backlog at QUDA
`00c7ef33d` / MILC `a5f8f9fa` is 32 leaves. The PR #1446 entry above counted 14 stack
records for that merge alone; the roadmap row now carries the corrected figure.

## 2026-10-07 — QUDA PR #1644: the split-gauge enum collision, now public history

The first merge after the observed commit, and the smallest: two commits, ten lines. The
enum `QUDA_UPDATE_SPLIT_GAUGE_OFF` had the value 0, the same as `_FALSE`, so freeing the
split-gauge buffers was indistinguishable from reusing them; and `check_params.h` used
`QUDA_BOOLEAN_FALSE` as the "undefined" sentinel for `use_split_gauge_bkup`, so the field
could not be set false. `development.md`'s rule on enum-value repairs was written from these
commits while they lived on a branch; the leaf now names the instance, since the citations
resolve on `develop`. No leaf gains a split-grid fact: the MILC interface does not reach
`callMultiSrcQuda`'s split path, and the deferred decision on split-grid solver knowledge
stands. Read from source, not run.

Pins: `development.md` to `d220bf72d`, blocked from going further by #1648; `eigensolver.md`,
`milc-shift-interface.md`, `staggered-multigrid.md` and the QUDA block of
`wilson-flow.md` to `f2df42ac4`, since this merge and #1446 are now both reviewed for them
and #1648 touches none of their citations. QUDA backlog after this entry: 16 leaves, led by
#1651 (12) and #1645 (8).

**Reconciliation (obligation 11).** `development.md`, enum-repair bullet: *amended* with the
instance; `interface-layers.md` size-guard paragraph ("`check_params.h` rejects a mismatch"):
*confirmed*, it concerns `struct_size`, not boolean sentinels. `ROADMAP.md` deferred row on
split-grid deflation knowledge: *confirmed* as written; whether this fix bears on its open
correctness question is the operator's call, not a source fact.

## 2026-10-07 — QUDA PR #1648: multi-architecture HIP builds and the tunecache header

One commit, nine lines in `target_hip.cmake`: a HIP build may now name several
architectures, and the list, joined by `+`, goes into the `QUDA_HASH` `gpu_arch` field and the
Git descriptor. The consequence for the handbook is the header gate `autotuning.md`
describes: a multi-architecture build and a single-architecture build of the same source on
the same device have different headers, so neither accepts the other's cache without
`QUDA_TUNE_VERSION_CHECK=0`. Recorded in the leaf, version-scoped, read from source; the
Frontier stack is a single-architecture build and is unaffected. `autotuning.md` moves to
`f2df42ac4`, three merges reviewed for it. QUDA backlog unchanged at 16 leaves.

**Reconciliation (obligation 11).** `autotuning.md` header paragraph: *amended*;
"`QUDA_TUNE_VERSION_CHECK=0` disables all three header comparisons together": *confirmed*.
`machines/frontier/stacks/quda-rocm7-milc-cg-2026q3/stack.yaml` (`QUDA_GPU_ARCH` single
value): *confirmed*, a stack record. `internals/milc-gauge-reconstruct.md` on cache
re-tuning: *confirmed*, it concerns keys, not the header.

## 2026-10-07 — QUDA PR #1645: NVSHMEM 3.7.0, a shared CCCL, and finalization at endQuda

Five commits, five files. NVSHMEM 3.x ships a CMake config package with split host and
device libraries, and 3.7.0 defers its transport-plugin `dlclose` to an `atexit` handler, so a
process that never finalized NVSHMEM segfaulted at exit when the progress thread outlived the
module. The fix finds NVSHMEM as a config package, links it privately (a public link had
leaked `nvshmem::nvshmem_host` into QUDA's exported targets and broken MILC's CMake
configure), adds `QUDA_DOWNLOAD_CCCL` so a build can take CCCL from the toolkit and share it
with NVSHMEM, and calls a new `pool::destroy()` from `endQuda` that finalizes NVSHMEM before
device teardown; the HIP target's `destroy()` is a stub. `project.yaml` gains the three
options, two of which predate this merge and were never listed. `build.md`'s network
paragraph notes the download the option removes. Read from source, not built; no stack here
builds with NVSHMEM.

Pins: four leaves whose citations nothing later touches go to HEAD; `milc-shift-interface.md`,
`staggered-multigrid.md`, `development.md`, `project.yaml` and `build.md` to `243bcc71e`
ahead of #1651; `autotuning.md` to `2c45a60ae` ahead of #1652. `development.md` keeps one
permanently flagged citation, `include/gauge_backup.h` at `8a6fecc5`, a commit on no line of
`develop`; the tool is right to say so, and whether to re-cite or drop it is a separate
decision. QUDA backlog: 12 leaves, all under #1651.

**Reconciliation (obligation 11).** `project.yaml`: options *added*; `build.md` network
paragraph: *amended*; `internals/device-memory-pool.md`, "the memory is not released until
the owning field is destroyed ... that is `endQuda`": *confirmed*, `pool::destroy` finalizes
NVSHMEM and frees nothing; `internals/managed-memory.md` and `solvers/staggered-memory.md`
(`malloc.cpp` citations): *confirmed*, the file gained only `destroy()`;
`internals/autotuning.md`, NVSHMEM state in policy keys: *confirmed*;
`runtime-environment.md`, the `nvshmem=<0|1>` key suffix: *confirmed*.

## 2026-10-07 — QUDA PRs #1652 and #1651: indexing width, a legal untuned launch, the tip reached

PR #1652 (merge `243bcc71e`) drops a hard-coded hipfft include path from the HIP target and
changes no claim; it is folded in here. PR #1651 (`hotfix/prefetch_overflow`, merge
`00c7ef33d`, 2026-09-04) is the QUDA tip the stacks and leaves now compare against. Of its
46 files, the cited ones change by index-type widening (`int` to a global `index_t`),
clang-format reflow, and no-op guards that keep a build with no spin component enabled from
recursing; the two facts admitted are the `QUDA_64BIT_INDEXING` option, which makes the
accessor index width one build property in place of the old per-accessor huge-allocation
template, and the coarse-operator default launch that now grows its block until the
coarse-colour-wave grid fits the device limit when tuning is disabled. Also in the merge, not
admitted: the direct-load template parameters removed from the staggered dslash mappers,
which change those kernels' demangled names between revisions as `profiling.md`'s standing
rule already allows for; a 16-byte per-site host RNG for the tests' large-volume cases; a
`json.hpp` refresh. Read from source, not built.

With this entry the QUDA rollup is empty. What remains flagged is MILC-side: the nine MILC
leaves read against the 2026-10-06 merges but not re-pinned, and six QUDA leaves whose MILC
citations those merges moved. `development.md` keeps its one branch citation.

**Reconciliation (obligation 11).** `project.yaml`: option *added*; `autotuning.md` step 6:
*amended*; `profiling.md`, "read the enumeration in the revision that built the binary":
*confirmed*, and it now also covers the dropped mapper parameters; `staggered-multigrid/tuning.md`
and `staggered-multigrid.md` (`coarse_op.cuh` citations): *confirmed*, formatting and
indexing only; the eight other re-pinned leaves: *confirmed* against the option addition in
`CMakeLists.txt` and the recursion guards in the blas and reduction sources.

## 2026-10-07 — MILC-side drift drained: fifteen leaves re-pinned to a5f8f9fa, one branch citation re-pointed

The MILC rollup of `tools/run-upstream-drift` listed 15 leaves after the QUDA drain, every one
read against the 2026-10-06 merges in the earlier sessions but left at its old pin because its
cited line ranges had moved. This session re-read each cited range at `a5f8f9fa`, remapped the
line citations, and bumped `observed_on.milc`. Nothing was compiled or run; QUDA stays at
`00c7ef33d`.

What the re-read found beyond the earlier reviews:
- **The CMake build still forces the eigensolver switch.** At `a5f8f9fa` `CMakeLists.txt` sets
  `GPU_EIG` whenever `GPU_FN_CG` is on, while PR #99 commented the equivalent Makefile rule out.
  The PR #99 review recorded the Makefile half only. `staggered-cg.md` now carries both build
  systems version-scoped, and `project.yaml` and `quda-host-helpers.md` are reconciled; the
  `build-profiles.yaml` and `staggered-deflated-cg.md` statements already said "the Makefile" and
  stand. The forcing is a reason the explicit `WANT_EIG_GPU` in the profiles matters: a CMake
  build gets it either way, a Make build only when asked.
- **`staggered-multigrid.md` named the pre-#95 CMake controls.** `WANT_FN_CG_GPU` and
  `WANT_MULTIGRID` were CMake options through `6b9b8a06`; from `d2fd151f` they are `GPU_FN_CG`
  and `GPU_MULTIGRID`. Version-scoped in place.
- **The GPU spin-taste wrapper honours the refresh flag only with links.** From `d17e9559`
  `general_spin_taste_op` reads and clears `refresh_links` only when `links` is non-null, so a
  helper that passes no links never requests a refresh and leaves the flag pending. One sentence
  in `milc-shift-interface.md`'s resident-gauge section.
- The `reload_serial` hint PR #99 added to a failed parallel gauge open is printed after
  `terminate(1)` and never reaches a log. Not admitted (the earlier decision not to admit the
  hint stands; this is why it would have been wrong to), recorded here as evidence.

Three of the fifteen are `experiment` leaves whose measurements ran at `6b9b8a06`:
`quda-linkage.md`, `gauge-io-cost.md`, and `qio/parallel-singlefile-writes.md`. Their source
claims — which lines emit the rpath, which keyword reaches which reader or writer — were
confirmed unchanged at `a5f8f9fa`, so the pin moved; each now names `6b9b8a06` in prose as the
commit its numbers were taken at, so the pin says what was judged and the text says what was
measured.

`software/quda/development.md` cited `include/gauge_backup.h` at `8a6fecc5`, a commit on no
line of QUDA `develop` and absent from the checkout. The header exists on `develop` at
`00c7ef33d`, last touched by `6b8491093` (2024-05-30), and its `backup` deep-copies every
non-aliased field with `new GaugeField(*...)` while `setupGaugeFields` deletes the old precise
field — the content the leaf's lifetime rule rests on. Re-pointed; the tool no longer flags it.

Line remaps worth recording because the first-line match was ambiguous: `spectrum_ks.c`
`L1360-L1665` → `L1357-L1662`; `generic_quda.h` `L43-L82` → `L46-L85`; `Makefile` `L916-L939`
(at `32e18069`) → `L976-L999`; `eigen_stuff_QUDA.c` `L172-L208` → `L407-L442`; `ks_measure/setup.c`
`L55-L651` → `L58-L628`. Unchanged ranges were re-cited at the tip as they stood.

**Reconciliation (obligation 11).**
- `software/quda/solvers/staggered-cg.md`, "CMake and Makefile logic also enables `USE_EIG_GPU`":
  *amended* to both build systems version-scoped; "QUDA receives no `eig_param`": *amended*,
  every CG call now passes one; maxiter product, zero-norm handling, tadpole `1.0` for HISQ,
  parity mapping: *confirmed* at `a5f8f9fa`.
- `software/milc/project.yaml`, `WANT_FN_CG_GPU`: *amended* with the CMake clause;
  `software/milc/quda-host-helpers.md`, switch-coupling item: *amended*.
  `software/milc/build-profiles.yaml` (two notes), `software/quda/build-profiles.yaml`,
  `software/quda/solvers/staggered-deflated-cg.md`, `software/quda/internals/milc-deflation-space.md`,
  `software/milc/applications/ks-spectrum.md` (`u0` exception): *confirmed*, each already
  scoped to the Makefile or to the `USE_*` defines.
- `software/quda/solvers/staggered-multigrid.md`, CMake control names: *amended*; first-solve
  update, `rebuild_type` grammar, cleanup that does not null the static pointer, undetected
  `mgparamfile` change: *confirmed*.
- `software/quda/internals/milc-shift-interface.md`, resident-gauge trap: *amended* with the
  refresh-flag sentence; build contract (independent switches), selector contract, consumer
  reachability (`ext_src`, `f_meas_current.c`, `ks_meson_mom*.c`, `flavor_ops2.c`): *confirmed*.
  No other leaf states the refresh-flag behaviour.
- `software/milc/applications/ks-spectrum.md`: every "at the observed revision" statement
  re-read at `a5f8f9fa` — `iseed` truncation, the `continue` gauge-fix no-op, FNAL append mode
  and the `forget_corr` fallback, the first interval before `setup()`, `total_iters`,
  `ionode_geometry` check, baryon reduction: *confirmed*; sources remapped.
- `software/milc/applications/ks-measure.md`: top-level interval before `readin()`, ending save
  before `RUNNING COMPLETED`, PR #99 grammar items: *confirmed*; sources consolidated at the tip.
- `software/milc/applications/wilson-flow.md`: coverage sentence *amended* to name both reads;
  every other claim *confirmed* (the `generic_quda.h` change is `static inline` only).
- `software/milc/timing.md`: `CTIME` default and the three includes: *confirmed*; the
  single-source QUDA CG line's `srcs = 1` is already in `ks-spectrum.md`.
- `software/milc/README.md`, `software/milc/development.md` (one-line difference between the two
  link-load files, `fermion_links_fn_load_quda.o` bound to both variables, the HISQ file still
  unreferenced), `software/milc/internals/gauge-read-dispatch.md` (dispatch asymmetry),
  `software/quda/internals/milc-gauge-reconstruct.md` (seven sample scripts at `13`/`9`),
  `software/quda/solvers/staggered-solver-selection.md`: *confirmed*, pins only.
- `software/milc/quda-linkage.md`, `software/milc/internals/gauge-io-cost.md`,
  `software/qio/parallel-singlefile-writes.md`: source paths *confirmed*; measurement commit
  *added* in prose.
- `ROADMAP.md` 7.4: *removed*. The tool and its first drain both exist, so the row had become
  a log entry; its figures are in the two drift-tool entries above and in this one. The
  Slice 7 heading in §open-obligations now reads "partly landed", matching the slice table.

## 2026-10-07 — upstream-drift 1.2.0: the re-cite proposal

The automation checkpoint after the MILC-side drain named one candidate: re-mapping a cited
line range onto the tip. The drain had done it about thirty times with a shell function that
matched the range's first and last lines in the new file; five matches landed on an earlier
identical `#endif`, `IF_OK {` or `}` and had to be corrected by eye, and a wrong range reads
exactly like a right one. It passed all four tests in `conventions/repeated-work.md`, so it is
now `--suggest-remap`.

The mode aligns the cited revision's text with HEAD's using difflib's matching blocks with
autojunk off, maps each cited line inside a block to its counterpart, and reports `moved`
(all lines identical, contiguous, shifted), `unmoved`, `split` (all survive, lines inserted
inside the range, and the proposal spans them because they are what to read), `partial` (some
survive; the range runs between the outermost survivors and the detail says to re-read),
`elsewhere` (nothing survives in place but the exact text occurs once elsewhere in the file,
the deleted-twin case), or `unresolved` (nothing survives, nothing distinctive survives — a
line needs eight non-blank characters to anchor — or the text recurs at several places). It
proposes and never judges: the summary line still ends in `claims NOT judged`, and `split`,
`partial` and `elsewhere` are reading jobs by construction.

Exercised as the convention requires. Known-good input: the handbook at `f3cb6ca^`, before
the drain, against the same two checkouts, thirty line citations. The proposals agreed with
the hand remaps on twenty-four. On five the hand pass had put an endpoint one line off — the
`CTIME` block in `Makefile` (`L975-L998`, not `L976-L999`), `ks_measure/setup.c` twice
(`L59`, not `L58`), `eigen_stuff_QUDA.c` (`L443`, not `L442`), and the per-set `rebuild_type`
block (`L577`, not `L578`) — and those five citations are corrected in this commit; none
changes a claim, which is the point: a wrong range reads like a right one. On the thirtieth,
`d_congrad5_fn_quda.c#L127-L131`, the tool refused where the hand had re-cited `L130-L134`:
the cited copy of the tadpole block was deleted with its function and the surviving copy is
the other function's, which is `elsewhere` exactly, and the hand re-cite stands because the
claim was re-read there. Negative control in the test suite: with the alignment offset removed
the shifted range collapses to its old numbers, so the test is shown to read the alignment. A
deleted range and a bare brace are refused, so a refusal is not a no-op path.

**Reconciliation (obligation 11).** `ARCHITECTURE.md` §staleness and the layout comment:
*amended*; `modes/developer.md` drift bullet: *amended*; `playbooks/start-session.md` step 6:
*confirmed* unchanged, orientation runs the triage and does not re-cite; the five corrected
citations: *amended*, claims *confirmed*; the `conventions/repeated-work.md` checkpoint record
for this candidate lives in the working directory, as the convention says, not here.

## 2026-10-07 — X.13 settled on DeltaAI: the rebuild past d17e9559, and what it overturned

ROADMAP X.13 asked the first rebuild past MILC `d17e9559` to settle the claims the 2026-10-06
merge review had read from source. It ran on DeltaAI `gpu-gh200` against fresh `develop` clones,
MILC `a5f8f9fa` and QUDA `ba501e4f8` (one merge past the reviewed `00c7ef33d`: PR #1660, a
peer-to-peer handle `sizeof` fix in `comm_target.cpp` that no leaf cites). Builds ran on the login
node; four one-node jobs on `ghx4-interactive` used under half a node-hour of a five-node-hour
campaign grant. The evidence is the operator's working-directory record of the campaign; nothing
raw is committed.

What the runs established:
- **The forced `mpicc` (claim 1): confirmed.** Every `su3` library compile line used `mpicc`
  although `APP_CC=cc` was passed. DeltaAI ships an `mpicc` wrapping plain `gcc`, so the library
  built there; the outright failure on a system without one remains source-only.
- **The explicit `WANT_EIG_GPU` (claim 2): the leaf consequence was wrong.** The leaves said a
  build without it would terminate at input on a fresh-eigenvector request and could deflate only
  with MILC-supplied host eigenvectors. At `a5f8f9fa` such a build does not compile:
  `load_quda_default_eig_args` reads eigensolver-only `ks_eigen_param` fields unguarded (the
  `eigPrec` use from `3ff7a96e`, reached `develop` via PR #99). Neither path the leaves described
  is reachable from Make.
- **The stale deflation space (claim 3): confirmed, and worse than recorded.** An A/B on two
  random-field input sets, moving only a `qudaCleanUpDeflationSpace()` call before each
  `load_evecs_quda`: the unmodified build ran one eigensolve where the control ran two, as
  predicted from source by counting `TRLM computed the requested` lines; the first set agreed
  between builds; in the second, 6 of 12 deflated solves stalled at true residuals of 1 to 3e4
  while the run reported completion and exited 0, and its correlators were wrong. The leaves had
  said this costs `ks_spectrum` convergence only.
- **The single-precision type mismatch (claim 4): confirmed** with GCC 14.2, in `control.c` and
  also in `mat_invert.c`, which the review had not listed. The matched `PRECISION=2` build compiles.
- **CMake forcing `GPU_EIG` (claim 5): confirmed.** An explicit `-DGPU_EIG=OFF` is cached and then
  shadowed by a normal variable. Given claim 2, the forcing is what keeps CMake building today.

Found along the way and admitted: a non-QIO `ks_spectrum_hisq` does not compile at `a5f8f9fa`
(unguarded QIO constants in `io_lat_utils.c`, from PR #99); a parallel `make` races on the
generated `quark_action.h`; `Restoring deflation space` never prints at MILC's default QUDA
verbosity; and the DeltaAI `2026q3` MILC stack's recorded `LDFLAGS=-g` no longer links. That last
one was bisected by control rather than by reading: the stack's own MILC and QUDA commits, rebuilt
the same day, failed identically (625 undefined OpenMP references), and neither `libquda.so` lists
`libgomp`, so it is no source change in either project. Whether the site toolchain moved or the
recorded value never matched the link that worked is undetermined; the new record names the
runtime. New stack records: `quda-cuda12-milc-cg-2026q4` (the `2026q3` contract plus one deflated
inverter case, the first QUDA-native deflated solve any stack has run) and
`milc-cuda12-quda-ks-spectrum-2026q4`, which supersedes the `2026q3` MILC record.

Not admitted: the Chebyshev window that converged on the random test field (its lowest 32
eigenvalues lie between 1e-9 and 6.2e-6; `Chebyshev_alpha` 1 to 10 never converged), because it
is a property of an unphysical field and would read as guidance for an ensemble — it stays in the
stack record as a test choice only; QUDA's eigensolver gtest suite, whose smallest-real case did
not converge without polynomial acceleration and whose `errorQuda` then aborted the rest of the
suite; a `double free or corruption` seen once on rank 0 after `errorQuda`, secondary to an
intended abort and not investigated.

X.13 leaves the list; X.14 carries what this machine could not reach. 5.1 is amended: the DeltaAI
`2026q4` stacks are the first to exercise a deflated solve.

**Reconciliation (obligation 11).**
- `software/milc/project.yaml`, `WANT_FN_CG_GPU` "a build without it can deflate only with
  eigenvectors MILC reads … or computes on the host": *amended* to the compile failure; its CMake
  clause: *confirmed* and amended with the observed override of an explicit OFF. `WANT_EIG_GPU`
  "MILC supplies host eigenvectors to it (unset)": *amended*, that branch is unreachable from
  Make. `WANTQUDA` (the dblstore constraint and the CMake spelling): *confirmed*, untouched.
- `software/milc/build-profiles.yaml`, `ks-spectrum-hisq-quda` note "without it a
  fresh-eigenvector request terminates at input": *amended*; the `ks-spectrum-hisq-quda-mg` note
  ("explicit here for the same reason"): *confirmed*, it points at the amended one.
- `software/quda/build-profiles.yaml`, `milc-cg` note (the Makefile forcing through `6b9b8a06`,
  stopped at `d17e9559`): *confirmed*.
- `software/quda/solvers/staggered-deflated-cg.md`, "a build without `USE_EIG_GPU` can deflate only
  with eigenvectors MILC reads … a fresh-eigenvector request then terminating at input":
  *amended*; "for reuse, look for messages such as `Restoring deflation space`": *amended* with
  the verbosity condition and the eigensolve count to use instead; the mass-shift and
  `load_evecs_quda` paragraphs: *confirmed*.
- `software/quda/solvers/staggered-cg.md`, "`WANT_EIG_GPU` must be set explicitly": *amended* with
  the compile failure; runtime deflation inactive at zero count: *confirmed*.
- `software/milc/quda-host-helpers.md`, switch-coupling item: *amended* with the compile failure
  and a guard rule for new readers; the other four items: *confirmed*.
- `software/quda/internals/milc-deflation-space.md`, "Read from source, not run: hold one gauge
  configuration per process": *amended* to the measured A/B; the cleanup and exact-current
  sections: *confirmed*; the debugging checklist item on cleanup: *confirmed*.
- `software/milc/applications/ks-spectrum.md`, the one-configuration rule: *amended* to measured;
  the `PRECISION=1` bullet "Read from source, not compiled": *amended* to compiled, with the
  `mat_invert.c` errors; the `d17e9559` output paragraph: *amended*, its `srcs`, load and
  per-solve deflation lines now observed, the QIO-debug and contraction lines still source; the
  `u0` exception for a `USE_EIG_GPU`-only build: *confirmed*, untouched.
- `software/milc/applications/ks-measure.md`, the one-configuration rule: *confirmed* as
  source-only for `ks_measure`, with the `ks_spectrum` measurement added.
- `software/milc/build.md`, the `mpicc` section "Read from source, not built": *amended* to
  observed on DeltaAI, the failure half kept source-only; the OpenMP `LDFLAGS` paragraph:
  *confirmed* and amended with the DeltaAI wrapper observation; new section on serial builds and
  non-QIO builds: *added*. No other leaf states the `make -j` or non-QIO constraints;
  `machines/perlmutter/stacks/milc-cuda13-quda-ks-spectrum-mg-2026q3/notes.md` treats
  `quark_action.h` as a copy step for reproduction, a different fact: *confirmed*, untouched.
- `machines/deltaai/stacks/milc-cuda12-quda-ks-spectrum-2026q3/notes.md`, "call the
  site-recommended Cray `cc` and `CC` wrappers directly instead of the interception-layer `mpicc`":
  *confirmed* for the application, and the `2026q4` notes record that the library step ignores it.

## 2026-10-07 — References in software changes must be durable and public

An operator correction during a MILC change: the comment above a new function named a design
note kept in the working directory, which would never be committed, so the reference would
have dangled for every other reader of the code. The first draft of the rule forbade any
reference outside the repository's history; the operator narrowed it before approval. Durable
public sources (a published paper, DOI or arXiv identifier, an upstream issue, pull request or
commit, public documentation) remain allowed. Working-directory notes, plans, validation or run
directories, local paths, and the handbook do not. The test the leaf states is reachability by
every later reader.

The rule is software-independent, so it is a new universal leaf, `conventions/code-changes.md`,
not a paragraph in each software's `development.md`. Following the batch-script lesson that a
correctly indexed leaf does not fire on its own, it is pointed at from both `development.md`
files and from the routing sections of the three work modes that change source: engineering,
debugging and tuning. There is no tool: one occurrence is below the threshold in
`conventions/repeated-work.md`. A diff check for working-directory filenames is the candidate if
it recurs.

The session ran the change-proposal harness on the system `python3.11`, which carries the pinned
PyYAML and jsonschema. The per-user tool Python was not needed: the startup check reports only
whether that optional environment exists, not whether a usable interpreter does.

**Reconciliation (obligation 11).** Searched `conventions/`, both `software/*/development.md`,
`software/quda/interface-layers.md`, `modes/` and `AGENTS.md` for statements about what a
comment, message or commit message in a software change may reference: none existed.
`software/quda/interface-layers.md` cites a code comment as evidence, a different fact:
*confirmed*, untouched. `modes/engineering.md` on review comments and the suggested commit
message: *confirmed*, consistent with the new rule. `software/quda/development.md` "Prepare a
reviewable diff": *confirmed*, pointer added. `software/milc/development.md`: *confirmed*, a
pointer section added.

## 2026-10-07 — The tool Python is offered only when no interpreter qualifies

The operator reported that sessions repeatedly offered to build the tool Python although the
system interpreter worked. This session reproduced it on DeltaAI. `setup-tool-python --check`
reported `missing` and startup made the offer, while the system `python3.11` carried exactly the
pinned PyYAML and jsonschema. The dispatcher selected it for the validator, and the
change-proposal harness and all 650 tests ran on it. The check asked whether the optional
per-user environment existed, never whether the developer tools could run, and the dispatcher
that answers the second question was not consulted.

`--check` now asks it. When the per-user environment is not `ready`, the check runs
`select-python` with the developer tools' requirements (PyYAML, jsonschema, and `tomllib` or
`tomli`, the same set as the tool's own import probe) and `--allow-module-load`, as the
developer-tool runners do. If an interpreter qualifies, the state is `not needed`, naming it and
the environment's own state. Otherwise the environment state stands, and only `missing`,
`stale` or `broken` produce the developer-mode offer. A stale environment that still imports
cleanly qualifies, so `stale` is normally reported as `not needed`, which is correct: the tools
run. A developer tool that later fails for want of a package on the interpreter it selected is
the remaining trigger for the offer.

Exercised as `conventions/repeated-work.md` asks of any new check. Against the unmodified tool,
the three tests that encode the new behaviour (absent environment with a qualifying `PATH`,
broken environment with a qualifying `PATH`, and stale) failed, while their controls (the same
cases with a `PATH` whose only `python3` fails) passed. All fourteen pass after the change. The
check tests strip exported `BASH_FUNC_*` functions, so a site `module` function cannot supply an
interpreter outside the `PATH` the test controls.

**Reconciliation (obligation 11).** `ARCHITECTURE.md` decision row "Session start" and
§session-logging's setup paragraph: *amended*. `playbooks/start-session.md` step 3: *amended*.
`tools/setup-tool-python` header and check branch: *amended*. `ARCHITECTURE.md` "Interpreter
selection" row, built on request: *confirmed*. `tools/select-python`'s failure message, which
names the setup tool only when nothing qualified: *confirmed*. `CONTRIBUTING.md` item 7, already
conditional on no interpreter carrying the packages: *confirmed*. The `tests/support.py` skip
banner, printed only when no interpreter carries a requirement: *confirmed*. The previous entry's
sentence that the startup check reports only whether the optional environment exists described
the tool before this change, and is superseded here rather than edited.

## 2026-10-07 — X.14, first item: ks_measure's exact current is wrong from the second gauge configuration

X.14 named `ks_measure` with `WANT_CURRENT_GPU` as the one item DeltaAI could settle. It ran the
same A/B as the `ks_spectrum` deflation test: `ks_measure_current_hisq`, two random-field input
sets with 32 fresh QUDA eigenpairs each, unmodified MILC `a5f8f9fa` against the same build with
`qudaCleanUpDeflationSpace()` before each `load_evecs_quda(fn, 1)`. QUDA was `ba501e4f8`. One
one-node job, about a tenth of a node-hour. The evidence is the operator's working-directory
campaign record; nothing raw is committed.

Two things had to be settled before the run, and both are now leaf facts. **No `ks_measure` build
profile exists**, so the binaries are a debugging option set (the `ks_spectrum` profile plus
`WANT_CURRENT_GPU`), recorded in the working directory and deliberately not proposed as a profile.
And **the exact current needs QUDA's covariant derivative**: `qudaExactCurrent` constructs a
`GaugeCovDev`, which the `milc-cg` profile, with `QUDA_DIRAC_DEFAULT_OFF` and no
`QUDA_DIRAC_COVDEV`, does not compile. Such a build links the entry point and would stop in
`errorQuda` at the first application. That failure is read from source, not run; the test used a
second QUDA build, identical apart from `QUDA_DIRAC_COVDEV=ON`.

Result. The prediction from source held: the unmodified build ran one eigensolve, and its second
set's space "loaded" in 2 ms. The first set agreed between the builds (exact current within 1.4e-4
of scale, every solve near 1e-8). In the second set the exact low-mode current was wrong by about
1.5e4 times its scale, the stochastic part by about 2e8 times, and one 16-source block of deflated
solves diverged, 15 of 16 above tolerance, worst true residual 3e9. The run reported completion and
exited 0. The control converged everything. The same cleanup call is now a measured remedy in both
applications, and the upstream report carries both A/Bs.

Not admitted: the debugging option set as a `ks_measure` profile, which would rest on one
correctness run on a random field; the run's iteration counts and timings.

**Reconciliation (obligation 11).**
- `software/milc/applications/ks-measure.md`, "Read from source, not run here … do not read its
  absence from this application's logs as evidence": *amended* to the measured result, with the
  `QUDA_DIRAC_COVDEV` requirement added; "no named `ks_measure` build profile": *confirmed*,
  untouched.
- `software/quda/internals/milc-deflation-space.md`, "`ks_measure`'s exact-current path was not
  run": *amended* to the second `[experiment]` paragraph; exact-current preconditions: *amended*
  with the covariant-derivative build requirement; "not a validated machine-specific exact-current
  build": *amended*, still true that no stack covers the path; checklist item 7: *confirmed*.
- `software/quda/project.yaml`, `QUDA_DIRAC_COVDEV` "used by shift and spin-taste interface paths":
  *amended* with the exact-current consumer and the run-time failure mode.
- `software/quda/build-profiles.yaml`, `milc-cg`: capability list *confirmed*, untouched (it never
  claimed the exact current); a note *added* that the profile leaves the covariant derivative off.
- `software/milc/project.yaml`, `WANT_CURRENT_GPU`: *amended* with the QUDA build requirement.
- `software/quda/internals/milc-shift-interface.md`, "`QUDA_INTERFACE_MILC=ON` and
  `QUDA_DIRAC_COVDEV=ON`", "set `QUDA_DIRAC_COVDEV=ON` explicitly when `QUDA_DIRAC_DEFAULT_OFF=ON`":
  *confirmed*, untouched; it states the same requirement for the shift and spin-taste paths.
- `ROADMAP.md` X.14: the `ks_measure` item *deleted*; three items remain.

## 2026-10-08 — Why HISQ passes tadpole 1.0 to QUDA, and the eigensolver exception is latent

A debugging session asked whether MILC's QUDA path dropping `u0` for HISQ solves is a bug. Read
from source at MILC `a5f8f9fa` and QUDA `ba501e4f8`; nothing was built or run.

It is not a bug. QUDA's MILC interface uses the tadpole argument to form the long-link scale
−(1+ε)/(24·tadpole²), and the native compressed formats (reconstruct 13 and 9) rebuild their
dropped rows with it, so the argument must equal the normalization MILC actually built into the
long links. Asqtad defines `TADPOLE_IMPROVE` and divides the Naik coefficient by u0², so it passes
`u0`; the HISQ action header does not, so it passes `1.0`. Every staggered `QudaInvertArgs_t` site
in MILC follows that rule (`d_congrad5_fn_quda.c`, `ks_multicg_offset_quda.c`, `dslash_fn.c`,
`mat_invert.c` twice, `f_meas_current.c`, `eigen_stuff_QUDA.c`'s `load_evecs_quda`). The
smearing path's `tadpole = 0` in QUDA passes no long links and never forms the scale.

New: the one exception the leaf already named, `ks_eigensolve_QUDA` setting `tadpole_coeff = u0`,
loads every link field with reconstruct 18, which does not read the scale, so it is latent rather
than live. Still not run with `u0 ≠ 1`. The leaf's action-header path was also corrected to the
full `generic_ks/imp_actions/hisq/hisq_u3_action.h`, and it gained QUDA citations and a QUDA
`observed_on`, following `wilson-flow.md`.

**Reconciliation (obligation 11).** Searched every leaf for `tadpole` and `u0`.
- `software/milc/applications/ks-spectrum.md`, the `u0` bullet: *amended* as above.
- `software/milc/applications/ks-spectrum.md`, input section listing the tadpole factor, and
  "What it does not cover … A wrong tadpole factor": *confirmed*, untouched.
- `software/milc/applications/ks-measure.md`, "What it does not cover … A wrong tadpole factor":
  *confirmed*, untouched.
- `software/milc/applications/ks-imp-rhmc.md`, input section listing the tadpole factor:
  *confirmed*, untouched.
- `ensembles/milc-hisq.yaml`, gauge action "tadpole improved": *confirmed*; consistent, since for
  HISQ `u0` belongs to the gauge action.
- `software/quda/internals/milc-gauge-reconstruct.md`: no statement about the scale or tadpole;
  now linked from the bullet for how long-link compression is selected.

## 2026-10-08 — Eigenvector ownership and Grid eigenpacks across MILC build switches

A debugging session preparing an upstream fix for the `WANT_EIG_GPU=false` QUDA build asked what
`USE_EIG_GPU` is for, whether that build is meant to work, and how `HAVE_GRID` fits in — in
particular whether a Grid eigenpack can deflate a QUDA solve. Read from source at MILC `a5f8f9fa`
and QUDA `ba501e4f8`; nothing was run.

Established, and landed as `software/milc/internals/eigenvector-sources.md`:
- `ks_eigen_param`, `ks_eigensolve` and `read_eigen_param.c` are chosen by one precedence chain —
  PRIMME, ARPACK, Grid with `USE_EIG_GPU`, QUDA with `USE_EIG_GPU`, QDP, Kalkreuter-Ritz — and only
  the QUDA row carries the fields `load_quda_default_eig_args` reads.
- In any QIO build `reload_ks_eigen` reads a directory argument as a Grid multi-file eigenpack and
  sets odd parity; the reader needs no Grid library. QUDA's `vec_infile` reader is QIO only.
- So the one route from a Grid eigenpack to QUDA deflation is the QUDA CG build without
  `USE_EIG_GPU`, which `QUDA_MILC_EIG_LOAD` serves — the build that does not compile at
  `a5f8f9fa`. The fix under preparation guards those reads on `USE_EIG_GPU`, compiled on DeltaAI in
  both settings of `WANT_EIG_GPU`; it is not on `develop`, so the leaf states the requirement
  rather than citing it.
- Grid plus QUDA plus `WANT_EIG_GPU` selects Grid's struct while the QUDA readers still compile, so
  it is expected not to build. Inferred, not built.
- The precision the fix falls back to without `USE_EIG_GPU` is MILC's own: `load_evecs_quda`
  already forces it there, and it was the function's default from `52d6ac0a` until `9fdf5b57`,
  which tied it to `eigensolver_prec` for loading eigenvectors from file.

**Reconciliation.** Searched every leaf and record for `USE_EIG_GPU`, `WANT_EIG_GPU`, `GPU_EIG`,
`EIG_LOAD`, `eigenpack`, the eigen reload keywords, `HAVE_GRID`, `WANTGRID` and `ks_eigen_param`.
- `software/milc/project.yaml`, `WANT_FN_CG_GPU` and `WANT_EIG_GPU`: *confirmed*, untouched; the
  new leaf points to them for the compile observation.
- `software/milc/build-profiles.yaml`, the explicit `WANT_EIG_GPU` notes: *confirmed*, untouched.
- `software/milc/quda-host-helpers.md`, the forcing bullet and "guard any new reader on
  `USE_EIG_GPU`": *confirmed*; the new leaf adds that the guard is insufficient when PRIMME,
  ARPACK or Grid also matches.
- `software/quda/solvers/staggered-cg.md`, the explicit-switch paragraph: *confirmed*, untouched.
- `software/quda/internals/milc-deflation-space.md`, the load-mode table: *confirmed*, untouched;
  linked from the new leaf.
- `software/quda/solvers/staggered-deflated-cg.md`, "MILC reads or computes host eigenvectors":
  *amended* — that build refuses a fresh eigensolve, so MILC only reads them — and linked to the
  new leaf.
- `software/milc/applications/ks-spectrum.md`, the `USE_EIG_GPU` tadpole exception: *confirmed*,
  unrelated.

## 2026-10-08 — The Grid eigenpack route to QUDA deflation, run once

The route `software/milc/internals/eigenvector-sources.md` described from source was run on
DeltaAI the same day: one rank on one GH200, `ks_spectrum_hisq` built from the
`ks-spectrum-hisq-quda` profile with `WANT_EIG_GPU=false` from MILC `a5f8f9fa` plus the
`load_quda_default_eig_args` guard (no other change to the eigenvector path), QUDA `ba501e4f8`,
and a 500-vector Grid multi-file eigenpack for one gauge configuration of a public 16³×48 HISQ ensemble.
A deflated and an undeflated leg ran the same two-mass UML solve.

- MILC read all 500 vectors as odd parity. Its host check of that parity and QUDA's Rayleigh
  quotients at load matched the stored eigenvalues, with one uniform residual across the pack.
- MILC's host check of the rebuilt even parity was far off for the lowest modes; source shows the
  rebuild normalizes by √λ, which amplifies the stored residual there.
- Every solve on both parities converged under the requested true residual; deflation cut the
  even-parity iteration counts several-fold. The pion correlators agreed to solver precision.
- Reading the pack, serial and one file per vector, took most of the run.

Measured iteration counts and timings stay in the working directory; the leaf states only the
qualitative result. The leaf also gained `eigensolver_prec` in the reload row, which the first
version omitted.

**Reconciliation.** The statements listed in the previous entry were re-checked against this run:
none is contradicted. `software/quda/solvers/staggered-deflated-cg.md` still says the branch is
unreachable at `a5f8f9fa`, which remains true of `develop`.

## 2026-10-08 — The stale deflation space: the host-eigenvector mode, and a cleanup awaiting merge

The upstream fix for the stale QUDA deflation space was moved from the two applications'
`control.c` files to the start of `load_evecs_quda` and measured on DeltaAI, each case against the
same MILC branch without it: `milc-qcd/milc_qcd` branch `misc-patches`, commit `e476b8bf`, forked
from `develop` `a5f8f9fa`, with QUDA `ba501e4f8`. Three A/B pairs ran in one job.

- `ks_spectrum`, QUDA eigensolver, two `warm` sets: one eigensolve and 6 of 12 second-set solves
  above tolerance without the fix; two eigensolves and all converged with it.
- `ks_measure_current_hisq`, two `warm` sets: 16 of 32 second-set solves above tolerance without;
  all converged with.
- `ks_spectrum` without `USE_EIG_GPU` (the operator's design: set 1 a physical gauge configuration
  with an externally computed eigenpack, set 2 a `warm` field reloading the same eigenpack): the
  second set diverged to NaN and aborted without the fix; all converged with it.

First-set correlators agreed within each pair to solver precision. `load_evecs_quda` loads every
parity it is asked for in one call, and each application calls it once per input set, so the
cleanup there removes nothing the same set loaded. A `continue` input set now recomputes its
space; the operator accepted that cost.

**What was admitted, and what waits.** The branch is unmerged and its commits may be squashed, so
the leaves cite none of them. Admitted now: the QUDA source facts at `ba501e4f8`
(`QUDA_MILC_EIG_LOAD` replaces only its own parity; both load modes overwrite the preserved space
without freeing it), the host-eigenvector exposure stated conditionally on the mode compiling, and
the general advice to clear the space whenever a new one is loaded. The measurement of the
cleanup's placement, and the version-scoping of every leaf the pull request affects, wait for the
merge under `ROADMAP.md` X.14. Iteration counts and timings stay in the working directory.

**Reconciliation (obligation 11).** Searched every leaf and record for
`qudaCleanUpDeflationSpace`, `one gauge configuration per process`, `Restoring deflation space`,
preserved or stale deflation spaces, and `load_evecs_quda`.
- `software/quda/internals/milc-deflation-space.md`, the invalidation paragraph: *amended* with the
  host-eigenvector exposure, its observation and the unfreed spaces; the closing count of labelled
  measurements *amended* to three.
- `software/milc/applications/ks-spectrum.md`, the one-configuration-per-process bullet: *amended*
  with the host-eigenvector exposure.
- `software/milc/internals/eigenvector-sources.md`, the Grid route: *amended* with a pointer.
- `software/milc/applications/ks-measure.md`, the one-configuration-per-process sentence:
  *confirmed*, untouched.
- `machines/deltaai/stacks/milc-cuda12-quda-ks-spectrum-2026q4/notes.md` and its `stack.yaml`
  scope limit: *confirmed*, untouched; they record `a5f8f9fa`.
- `software/quda/solvers/staggered-deflated-cg.md`, the reuse messages and `TRLM` counting:
  *confirmed*, untouched.
- `software/quda/interface-layers.md`, the in-band link signal and adapter state: *confirmed*,
  untouched; the signal invalidates the resident gauge, not the deflation space.
- `software/quda/internals/device-memory-pool.md`, the preserved space's oversized array:
  *confirmed*, untouched.
- `ROADMAP.md` X.14, the upstream-fixes clause: *amended* to name the pull request, the leaves to
  version-scope at its merge, and the measurement to admit then.

## 2026-10-08 — `extract-milc-timings.py solves`: the first part of obligation 4.1

An automation checkpoint (`conventions/repeated-work.md`) at the close of a debugging phase found
MILC solve summaries derived by hand about six times in one day, and wrong twice in the same way:
the zero-iteration dummy inversion that `load_evecs_quda` runs to trigger an eigensolve was
counted as a failed solve, once in a job's own results block. That is the quiet failure the
convention says to automate, and 4.1 already owed the one reader of MILC output, so the summary
landed there rather than as a second tool.

Version 1.0.0 implements the `solves` subcommand only. A solve is a `CONGRAD5` record; it is
judged by both convergence signals the output prints, QUDA's per-right-hand-side true residual
against its requested residual and MILC's `OK`/`NOT converged` status, and a disagreement between
them is reported. Input sets are delimited by `RUNNING COMPLETED`. The record formats were read
from `ks_spectrum` and `ks_measure` output at MILC `a5f8f9fa` (and a branch on it) with QUDA
`ba501e4f8`: single-source QUDA solves, 16-source `ks_measure` solves, CPU solves with no QUDA
lines, and a run that aborted mid-set. On those logs it reproduced the hand tallies of the
stale-deflation A/B: 6 of 12 and 16 of 32 second-set right-hand sides above tolerance, the crashed
run's incomplete set, `ERROR` line and missing exit record, and clean fixed runs. The timing series
under the first-solve rule and the untraced-control comparison are not implemented, and the
tool's output says so.

The suite, `tests/test_extract_milc_timings.py`, uses synthetic logs only. It was made to fail on
purpose before the tool was trusted: removing the true-residual check, the MILC-status check, the
incomplete-set check or the dummy-inversion count each failed it. A first mutation that bypassed
the dummy handling changed nothing the tests exercise, because the dummy is consumed at the
deflation-load line before any `CONGRAD5`; it was replaced by one on the code that does the work.

## 2026-10-08 — errorQuda's exit path: the mechanism, and the incident becomes an internals leaf

The 2026-10-05 incident recorded the glibc heap error after `errorQuda` with no mechanism known.
A debugging session on DeltaAI read the abort path at QUDA `develop` `ba501e4f8` and predicted a
static-destruction-order fault before running anything. The prediction rested on three things:
the QMP backend's abort reaches `exit()`; `endQuda` is the only thing that empties QUDA's static
field owners; and in the built `libquda.so`, `malloc.cpp`'s static constructors run after
`field_cache.cpp`'s (`.init_array` order), so the allocation-tracking maps are destroyed first.

One single-node interactive job then tested it. It had three legs of
`staggered_eigensolve_test`:
- a four-rank control without a debugger, which reproduced the heap error;
- four ranks with every rank under `gdb -batch`;
- one rank under gdb.

The gdb command file was first checked on a login-node toy with the same shape. It had to record
a post-exit free and not a pre-exit one, and to catch the SIGABRT from a double free.

Both gdb legs showed the predicted chain:

```text
errorQuda_ -> comm_abort -> QMP_abort -> MPI_Abort -> exit -> _dl_fini -> __cxa_finalize
-> FieldTmp<ColorSpinorField>::cache destructor -> ~ColorSpinorField -> host_free_
-> track_free -> free -> malloc_printerr
```

Three findings went against the prediction or added to it:
- `exit()` is called by Cray MPICH's `MPI_Abort` itself: through `PMI2_Abort` under the launcher,
  through `MPL_exit` as a singleton. QMP's own fallback `exit()` is never reached.
- The `host_free_` breakpoint was capped at 20 recorded calls. All 20 came from the test
  executable's own `GaugeField` statics, which were destroyed harmlessly before libquda's
  teardown.
- At one rank the TRLM case converged, and the run aborted at BLOCK TRLM instead. That gave a
  third `errorQuda` site.

The rig's scoring gated on the TRLM message and labelled that leg indeterminate. The leaf's
advice to match any `ERROR:` line comes from that mislabelling.

Not confirmed:
- the destruction of `alloc[]` itself was not observed; it is inferred from the init order and
  the crash inside `track_free`;
- the hang variant was not reproduced; its explanation (a second `errorQuda` from the
  invalid-pointer branch, re-saving through an already-destroyed `static std::string`, then
  re-entering `MPI_Abort`) is read from source and labelled `inferred` in the leaf.

**Placement.** With a mechanism, the file no longer meets the `incidents/` definition (an
unexplained occurrence). It moves to `software/quda/internals/error-exit-teardown.md`, graded
`reproduced` with 22 observations: the incident's 13, plus 9 aborts at `ba501e4f8`, 8 of which
printed the heap error. The incident file is deleted rather than kept beside it, so that the
handbook has one home for this fact.

**Reconciliation (obligation 11).**
- `software/quda/incidents/2026-10-01-errorquda-exit-heap-corruption.md`: *deleted*, superseded
  by the internals leaf. All of its guidance is carried over: read the first `ERROR` line; expect
  a hang and set a step time limit; a garbage-named tunecache file is evidence; report the
  `ERROR` line and the exit-path message together.
- `conventions/batch-scripts.md`, "a library's error path can hang instead of exiting" and the
  per-step time limit: *confirmed*. The leaf now names the mechanism behind that hang.
- `software/quda/solvers/eigensolver.md`, exhausting `max_restarts` with `require_convergence`
  terminates the job through `errorQuda`: *confirmed*.
- `machines/deltaai/stacks/quda-cuda12-milc-cg-2026q4/notes.md`, the eigensolver gtest's
  `errorQuda` aborts every rank: *confirmed*.
- `software/quda/solvers/staggered-memory.md`, a silent abort with no error text is a device
  out-of-memory: *confirmed*, different object — it concerns aborts with no `ERROR` line.
- `modes/debugging.md` rule 16, an error path that is itself what dies: *confirmed*, and this is
  an instance.
- `ROADMAP.md`, the float-float deferral row listing "the `errorQuda` exit incident" as landed:
  *amended* to name the leaf, since the incident file no longer exists.

The fix is proposed upstream as the never-destroyed-owner idiom for the field cache, the other
static field owners, the tracking and pool maps, and the resource path. It was not built.

## 2026-10-09 — ks_spectrum host memory is per input set; splitting a separable set

A Horizon tuning session asked whether a host-memory-bound `ks_spectrum` workflow could run on
fewer nodes by dividing its input sets. The operator declined the change for their campaign,
because the reordered correlator records would cost analysis changes, and asked that the option
be recorded as tuning knowledge.

Read from source at MILC `a5f8f9fa`: propagator allocation and solve before any sink operator,
quark creation and scan-ahead propagator freeing, quark lifetime to the end of the input set, the
`KS_LEAN` save-and-reread path (no Makefile or header defines it), and `random_color_wall`'s draw
from the per-site generator. Admitted as `source` into the `ks_spectrum` guide, with the two
scaling consequences labelled `[inferred]`. Tuning mode gained one software-independent sentence.

Not admitted: the campaign's memory figures and its estimate of node-hours on fewer nodes. Those
are unpublished measurements and stay in the operator's working project.

**Reconciliation (obligation 11).**
- `ks-spectrum.md`, "a workflow may split different sources or source times for the same gauge
  configuration across several input sets": *confirmed*. The new subsection states when such a
  split repeats no solve.
- `ks-spectrum.md`, "`coulomb_gauge_fix` on an input set that starts with `continue` is a
  no-op": *confirmed*. A split set starting from `continue` inherits the already-fixed field.
- `modes/tuning.md`, method item 1, minimum viable resource setup: *amended*, to name workflow
  restructuring as a candidate.
- `conventions/measurement.md`, reporting two comparisons when a constraint bars a placement:
  *confirmed*, no conflict.

## 2026-10-09 — Horizon: ibrun creates a step only for the nodes beyond the batch node

Six spectroscopy jobs on Horizon gpu-gb200, all launched with ibrun at four ranks per node:
two two-node jobs and four one-node jobs. Their accounting records showed a `prted` step on the
second node of each two-node job, the batch node's ranks inside the batch step, and no step for
the one-node jobs. This replaces the notes' "[inferred], not yet observed on Horizon".

**Reconciliation (obligation 11).**
- `machines/horizon/notes.md`, the inferred step claim: *amended*. The background rule is kept,
  because concurrent launches were not tested.
- `conventions/batch-scripts.md`, the teardown accounting record as a per-step maximum reported
  against its node: *confirmed*. The new note says which step holds which node on Horizon.
- `conventions/running.md`, host-memory attribution per node: *confirmed*.

## 2026-10-09 — Horizon: scheduler-configured host memory per board

Read from the live scheduler on 2026-10-09: `sinfo` configured memory per board, the
`--mem=0` grant and per-GPU memory in a job record, and the GPU request accepted on six jobs.
These are site configuration, not campaign measurements. The board's physical host memory is
still not settled: no `numactl -H` was run in a job.

**Reconciliation (obligation 11).**
- `machines/horizon/notes.md`, "Do not budget host memory from `free`": *confirmed*, and
  extended with the figure to budget against.
- `machines/horizon/machine.yaml`, host memory omitted from `sizing`: *confirmed*. The profile
  holds documented values, and the guide is still ambiguous.
- `ROADMAP.md` X.9, reconcile the ambiguous GB host memory when early access ends: *confirmed*,
  unchanged.

## 2026-10-09 — MILC: what the CONGRAD5 mflops field measures

Read from source at MILC `a5f8f9fa` while comparing per-GPU solver throughput across two
machines at different rank counts. The figure divides by the number of ranks, and its flop
constants are nominal. Admitted as `source` to `software/milc/timing.md`. The cross-machine
throughput figures themselves are campaign measurements and were not admitted.

**Reconciliation (obligation 11).**
- `software/milc/timing.md`, timing layer 5 (component timers characterize individual
  implementations): *confirmed*.
- The universal example "`mflops` is not comparable across solvers" in the scope-level table:
  *confirmed*. The new section gives the source reason.

## 2026-10-09 — ks_spectrum: first-run autotuning shows in the link and gauge-fix phases

Six cold/warm pairs, from three spectroscopy workflows on Horizon (MILC a5f8f9fa, QUDA
ba501e4f) and DeltaAI (MILC 6bd16fce, QUDA 00c7ef33). In every cold run the excess sat mainly
in fermion-link creation and gauge fixing, not in the solves. The mechanism is inferred, not
traced. The per-phase seconds are campaign measurements and were not admitted.

**Reconciliation (obligation 11).**
- `ks-spectrum.md`, "Exclude or include first-use cost according to the declared warm-state
  contract": *confirmed*. The new paragraph says where that cost appears.
- `modes/benchmarking.md`, excluding the first solve by default in a steady-state solver
  series: *confirmed*. That rule concerns a solver series; this paragraph concerns workflow
  phases, and neither changes the other.

## 2026-10-09 — extract-milc-timings 1.1.0: heavy-quark solves judged by QUDA's own rule

`solves` 1.0.0 judged each right-hand side by its L2 true residual alone. A `ks_spectrum` run
with heavy-quark propagators requests an L2 residual of 1e-16, which is unreachable, and a
heavy-quark residual of 1e-7. Every such solve was therefore reported as above its request and
inconsistent with MILC's OK status: 96 false PROBLEM lines per input set in one fpi log. QUDA
`ba501e4f8` requires both residuals, but switches to the heavy-quark residual alone after an L2
breakdown (`Solver::convergence`; `inv_cg_quda.cpp`, `L2breakdown`). The tool now parses the
heavy-quark pair and applies that rule. It counts right-hand sides met by the heavy-quark
residual alone separately, and it now catches a heavy-quark residual above its request, which
1.0.0 could not see. One positive control and two negative tests were added.

**Reconciliation (obligation 11).**
- `software/milc/applications/ks-spectrum.md`, the tool's verdict: *amended*.
- `software/quda/solvers/staggered-deflated-cg.md`, the tool judges deflated solves by true
  residual and MILC status: *confirmed*. Deflated light solves carry no heavy-quark request.
- `ROADMAP.md` 4.1, solve accounting landed: *confirmed*, unchanged.

## 2026-10-09 — extract-milc-timings 1.2.0: `phases`, the per-phase timing summary

A benchmarking and tuning session aggregated `ks_spectrum` phase records by hand four times,
across six Horizon and sixty DeltaAI logs, to build phase-by-phase cost tables. That is past the
by-hand threshold, so the aggregation ships as a `phases` subcommand of the existing MILC reader.
It stays one canonical reader, as obligation 4.1 asks.

Read from MILC `a5f8f9fa`: `ks_spectrum` and `ks_imp_rhmc` print PRTIME phases as `Aggregate
time to <phase> <s>`, each closing one interval of a single timer, so they add. `ks_measure`
prints them as `Time to <phase>`, the same prefix as component timers. This version reports that
case as a problem instead of guessing. `Machine = ..., with <n> nodes` (`ks_spectrum/setup.c`)
supplies the rank count for the aggregate `CONGRAD5` rate.

A draft caught by its own negative test: it added the phases of a crashed trailing input set,
which had no `Time =` record, to the totals. That made the remainder negative, and the
incomplete set went unreported. Phase records are now held until their set's `Time =` record
closes them. An unclosed set is reported, and a negative remainder is a problem in its own
right. On the session's logs the tool reproduced the hand tables exactly.

**Reconciliation (obligation 11).**
- `software/milc/timing.md`, "never add a parent phase to its child component timers" and
  "report the residual as unaccounted time only after confirming compatible boundaries":
  *confirmed*. The tool never adds `Time to` records and labels the remainder as time outside
  named phases, not as unaccounted cost.
- `software/milc/timing.md`, the `CONGRAD5` throughput section's weighting rule: *confirmed*.
  The tool implements it.
- `ROADMAP.md` 4.1: *amended*, the phase summary has landed and the first-solve series is
  still owed.
- `tests/test_extract_milc_timings.py`: one overlong docstring line from the 1.1.0 change,
  *reflowed*.

## 2026-10-09 — MILC PR #102 merged: the misc-patches fixes version-scoped, X.14 closed

PR #102 (`milc-qcd/milc_qcd` branch `misc-patches`, merge `ab5011f5`, 2026-10-09) is the one merge
on `develop` past `a5f8f9fa`. Its tree is identical to the branch commit `e476b8bf` that the
2026-10-08 A/B measured, and the `load_quda_default_eig_args` guard is the patch the Grid
eigenpack route ran with, so the branch evidence holds for the merge. The branch was merged
unsquashed, so its commits now resolve on `develop`; the leaves still cite the merge.

`tools/upstream-drift.py` against a fresh `develop` clone listed 19 leaves for the merge. Each
was worked from the full `a5f8f9fa..ab5011f5` diff, which is small enough to read whole. Every
flagged leaf but one was observed at `a5f8f9fa`, so a claim that touches no hunk is confirmed at
`ab5011f5`. `ks-imp-rhmc.md` was observed at `32e18069`, and its cited files other than
`Make_template` are unchanged from there to the merge. Every flagged citation was re-cited at
`ab5011f5`, or kept at `a5f8f9fa` beside a new one where it evidences a "through `a5f8f9fa`"
claim. `observed_on` moved to `ab5011f5` in all 19 leaves. Afterwards the tool reported 0 leaves
to review.

What the merge changes, and how each fact is now scoped:
- `load_evecs_quda` clears QUDA's preserved deflation space at every call. The
  one-gauge-configuration-per-process rule is now "through `a5f8f9fa`". The measurement of this
  placement is admitted as a fourth labelled measurement in `milc-deflation-space.md`: three A/B
  pairs, merged tree against its parent commit. Their iteration counts and timings stay in the
  working directory.
- `load_quda_default_eig_args` guards its eigensolver-only reads on `USE_EIG_GPU`, so the Make
  QUDA CG build without `WANT_EIG_GPU` compiles. The host-eigenvector mode is reachable from
  `develop`.
- CMake honours `GPU_EIG` and links `eigen_stuff_QUDA.c` into every QUDA build.
- `libraries/Make_vanilla` no longer forces `mpicc`.
- The application `make -j` races are fixed in 31 `Make_template`s. Nine legacy applications are
  not covered. Stacks still record `-j1`.
- Non-QIO builds compile (CPU `ks_spectrum_hisq`, compiled not run).
- The eigenpair globals are back at build precision, and `PRECISION=1` builds compile, with QUDA
  too. Nothing at single precision was run.
- `ks_meson_mom_quda.c` loses its per-rank debug prints.

Admitted alongside, read from source at `ab5011f5`: PRIMME and ARPACK define `double *eigVal`
against the `Real *` prototype, so their `PRECISION=1` builds are still expected to fail. Not
compiled.

Reviewed, not admitted: `r_serial_i` now stops on a failed gauge-file open instead of failing
later. The `reload_serial` hint now prints before `terminate`; it was already declined in
the PR #99 review. CMake no longer links `must_specify_HAVE_QUDA_or_HAVE_GRID.c` for an eigensolver
request with neither back end. No leaf states the old behaviour of any of the three.

The evidence is the operator's working-directory record of the PR and its DeltaAI runs. Nothing
raw is committed.

**Reconciliation (obligation 11).** Searched every leaf and record for `WANT_EIG_GPU`,
`USE_EIG_GPU`, `GPU_EIG`, `load_quda_default_eig_args`, `load_evecs_quda`,
`qudaCleanUpDeflationSpace`, `one gauge configuration`, `Restoring deflation space`, `mpicc`,
`make -j`, `-j1`, `quark_action.h`, `libmake`, `HAVE_QIO`, `QIO_verbose`, `eigVal`, `eigVec`,
`PRECISION=1`, `qudaContractFT` and `r_serial_i`.
- `software/milc/project.yaml`, `WANT_FN_CG_GPU` compile failure and CMake forcing: *amended*,
  version-scoped. `WANT_EIG_GPU` "unset branch unreachable": *amended*. `WANTQUDA` CMake
  spellings: *confirmed*.
- `software/milc/build-profiles.yaml`, `ks-spectrum-hisq-quda` explicit-switch note: *amended*.
  `ks-spectrum-hisq-quda-mg` note: *confirmed*, points at it.
- `software/quda/build-profiles.yaml`, `milc-cg` note on the Makefile forcing: *confirmed*,
  untouched.
- `software/milc/build.md`, the `mpicc` section: *amended*, rewritten as the `COMPILER` rule with
  the `d17e9559`–`a5f8f9fa` exception. Serial-build and non-QIO bullets: *amended*,
  version-scoped. The shared `make -j "$jobs"` invocation: *confirmed*.
- `software/milc/quda-host-helpers.md`, switch-coupling item 3: *amended*. Per-rank contraction
  prints: *amended*. The other items and the pinned-lattice order: *confirmed*.
- `software/milc/internals/eigenvector-sources.md`, "At `a5f8f9fa` this build does not compile":
  *amended*. The Grid route run: *confirmed*, with the guard identified as the merged one. The
  several-configurations paragraph: *amended*. The fresh-eigensolve refusal and the precision
  row: *confirmed*.
- `software/milc/applications/ks-spectrum.md`, the one-configuration bullet: *amended*. The
  `PRECISION=1` bullet: *amended*, with the PRIMME/ARPACK source note added. The `d17e9559` output
  paragraph, contraction prints: *amended*. QIO debug lines and saved-file precision: *confirmed*.
  The `u0` exception: *confirmed*.
- `software/milc/applications/ks-measure.md`, the one-configuration sentence: *amended*. The
  `QUDA_DIRAC_COVDEV` requirement: *confirmed*.
- `software/quda/internals/milc-deflation-space.md`, "at `d17e9559` neither application takes
  it": *amended*, with the merged cleanup added. The host-eigenvector paragraph and "hold one
  gauge configuration per process": *amended*. The two `[experiment]` paragraphs: *confirmed*. The
  placement measurement: *added*. The closing count of labelled measurements: *amended* to four.
  The debugging checklist: *confirmed*.
- `software/quda/solvers/staggered-cg.md`, the explicit-switch paragraph: *amended*.
- `software/quda/solvers/staggered-deflated-cg.md`, "the switch must be set" and "unreachable
  there": *amended*. The single-eigensolve count in a two-set run: *amended*, scoped to
  `a5f8f9fa`. The reuse messages: *confirmed*.
- `software/quda/interface-layers.md`, "from `d17e9559` it does not": *amended* to name both
  build systems.
- `software/quda/solvers/staggered-multigrid.md`, `software/quda/internals/milc-shift-interface.md`,
  `software/milc/applications/ks-imp-rhmc.md`, `wilson-flow.md`,
  `software/milc/internals/gauge-io-cost.md`, `gauge-read-dispatch.md`, `quark-source-types.md`,
  `software/qio/parallel-singlefile-writes.md`: no claim touches a hunk. Each is *confirmed* and
  re-cited.
- `machines/deltaai/stacks/milc-cuda12-quda-ks-spectrum-2026q4/notes.md`, "Build serially" and the
  `mpicc` paragraph: *confirmed*, pinned to `a5f8f9fa`, with a pointer *added* that the merge
  removes both. Its `stack.yaml` scope limits (`-j1`, first-set-only deflation): *confirmed*,
  untouched. The other stacks' `make -j1` commands and `mpicc` compilers: *confirmed*, records of
  their builds.
- `machines/perlmutter/stacks/milc-cuda13-quda-ks-spectrum-mg-2026q3/notes.md`, `quark_action.h`
  as a copy step: *confirmed*, untouched.
- `ROADMAP.md` X.14: *deleted*. The fixes merged and are version-scoped, and the placement
  measurement is admitted. The `mpicc` failure on a system without the wrapper is confined to
  `d17e9559`–`a5f8f9fa` and stays source-only in `build.md`. A `PRECISION=1` build with QUDA now
  compiles; running one is not owed.

## 2026-10-09 — batch scripts: pipelines hide unbound variables; sourced PATH prepends defeat stubs

Two defects from a Horizon MPI trial, both caught by dry runs before submission. A record line
`echo ... | tee` hid an unbound `UCX_TLS`: the campaign template's deliberate `unset` followed
the trial's export, and the error killed only the pipeline stage, so the positive control
passed. And a script that sourced HPC-X's `hpcx_load` put the real `mpirun` ahead of the
harness stub; the dry run executed it on a login node, which refused to launch. ROADMAP X.17
records the harness-side detection.

**Reconciliation (obligation 11).**
- `batch-scripts.md`, `set -uo pipefail` unconditionally: *confirmed*. The new paragraph
  states the gap in `-u`.
- `batch-scripts.md`, command substitution and teardown: *confirmed*, a different mechanism.
- `batch-scripts.md`, "Make sure the stubs win": *amended*.

## 2026-10-09 — Horizon: nsys fails on GB nodes; UCX device defaults; the HPC-X stack's traps

nsys: a capture job and an eight-leg probe failed identically, including a lone process
with `-t cuda`, while `nsys status -e` reported OK on the node. Device and UCX facts come from
the login shell, the jobs' recorded environments, `ucx_info -c`, and `nvidia-smi topo -m` in a
colleague's job logs. HPC-X: the module's Tcl `exec` fails under the sandbox; the init script
fails under `set -u`; the library resolution follows `LD_LIBRARY_PATH` over the run path,
confirmed by `ldd` in both environments and by a negative dry-run test. Not admitted: the
trial's timings, including a probable but unconfirmed two-node solve slowdown with
`UCX_TLS=^dc,dc_mlx5` and `CUDA_NIC_INTEROP=1` on TACC's stack (one run, network placement
confounded).

**Reconciliation (obligation 11).**
- `notes.md` "Launch MPI deliberately": *confirmed*; it covers `ibrun` and Open MPI from TACC
  only.
- `notes.md` "Place builds deliberately", unload `xalt` in a sandbox: *confirmed*; it applied to
  this build too.
- `machine.yaml` `site_launcher`: *confirmed*, unchanged; HPC-X's `mpirun` is not the site
  launcher.
- `conventions/profile-capture.md`, validate the artifact: *confirmed*.

## 2026-10-09 — QUDA: what QUDA_ENABLE_TUNING_SHARED_CARVE_OUT adds

Read from source at QUDA 00c7ef33 (identical at ba501e4f8) and tested once on Horizon
(one-board spectroscopy run, tune leg plus measure leg): 7 non-dslash keys chose carve-out 100; the BLAS keys
were swept, taking twice their tuning time, and kept 0. The solve showed no measurable change.
The variable came from a colleague's scaling template. The leaf's `observed` date moves to
2026-10-09; its `observed_on` revisions are unchanged.

**Reconciliation (obligation 11).**
- `runtime-environment.md`, the defaults table: *amended* (new row).
- `internals/autotuning.md` L55, the carve-out as a tuned parameter: *confirmed*.
- `profiling.md` L151, the carve-out absent from kernel names: *confirmed*.

## 2026-10-09 — ks_spectrum: the QUDA contraction path's per-call costs

Read from `generic_ks/ks_meson_mom_quda.c` at MILC a5f8f9fa and ab5011f5, and from QUDA's
`qudaContractFT` and `contractFTQuda` at 00c7ef33. Tested on Horizon at a5f8f9fa against a CPU
baseline on the same gauge configuration: a vector-current-heavy workload slower, a pion5-only
one modestly faster. QUDA's `contractFTQuda` timer attributed most
of the phase to host-side work and the per-call sum (`perf_kscont.md` in the operator's
project). The per-rank prints are version-scoped to the PR #102 merge, which removed them
between drafting and applying this change; the per-call allocation, re-upload and global sum
remain at ab5011f5. Not admitted: the per-call times and percentages, which are campaign
measurements.

**Reconciliation (obligation 11).**
- `ks-spectrum.md`, "through `a5f8f9fa`, in a `WANT_KS_CONT_GPU` build, several lines from every
  rank around each contraction call, which `ab5011f5` removes": *confirmed*; the new subsection
  scopes its print bullet the same way.
- `quda-host-helpers.md`, `USE_KS_CONT_GPU` read by no source and the swap at link time:
  *confirmed*.
- `project.yaml` `WANT_KS_CONT_GPU`: *confirmed*, unchanged.

## 2026-10-09 — QUDA: interface-timer categories are host time

From `contractFTQuda` at 00c7ef33 (identical at ba501e4f8) and two QUDA-contraction
spectroscopy runs on Horizon. In both, the `compute` category was dominated by time outside
the kernel. Admitted as the reading rule only; the figures stay in the operator's project.

**Reconciliation (obligation 11).**
- `profiling.md`, the sections on kernel names and the cold tunecache: *confirmed*; the new
  section concerns host-side timers.
- `conventions/profile-metrics.md`: *confirmed*, no conflict (no trace was involved).

## 2026-10-09 — ROADMAP: X.15–X.17 from the Horizon tuning campaign

Two tools past the hand-use threshold (correlator directory comparison, four uses; QUDA
interface-timer extraction, three) and one harness gap (a sourced `PATH` prepend defeating the
stubs) recorded as obligations. X.14 was closed by the PR #102 entry above; its number is not
reused.

## 2026-10-10 — Horizon per-user job limits; sandbox squeue shapes

From an operator production campaign on Horizon. An unattended submission loop, run with a cap of
80 jobs, reached 40 of the user's jobs; the next submission was refused with
`QOSMaxSubmitJobPerUserLimit`, while jobs past 20 had been accepted and waited with
`QOSMaxJobsPerUserLimit` (the operator's report). The operator read the QOS records
(`sacctmgr show qos`): `qdebug` holds MaxJobsPU 20, MaxSubmitPU 40, MaxTRESPU node=1000, MaxWall
2 days, and no `GrpTRESMins`. Admitted to the Horizon notes: the limits, how each one fails, and
the cap rule for a loop. Separately, `timeout`-prefixed `squeue` queries worked repeatedly under
the agent sandbox while a redirected one hung, and `squeue -u <user>` once failed with
`Invalid user`; admitted as a scoped refinement to the sandbox leaf.

The operator also reported that the allocation balance is enforced at submission against the
reserved cost of every project member's queued and running jobs, whether or not those jobs have
been debited from it.
Admitted to the Horizon notes as the operator's observation, without the balance figure, which
is campaign state and not durable; whether running jobs count at their full or remaining time is
recorded as unknown.

**Reconciliation (obligation 11).**
- `machines/horizon/notes.md`, the early-access table's `qlimits` row ("not installed"):
  *confirmed*; the new row gives the limits it would have shown.
- `machines/horizon/notes.md`, "Submit and account" (project spelling, `--gpus-per-node`):
  *confirmed*, no conflict.
- `machines/horizon/machine.yaml` `partition_limits` (documented `gb*`/`vv*` queues, no per-user
  job limits): *confirmed*, unchanged; `debug` is early-access drift, which the notes own.
- `machines/deltaai/notes.md`, `QOSMaxSubmitJobPerUserLimit` rejected at submit and not queued:
  *confirmed*; the same behaviour on Horizon.
- `conventions/agent-sandbox.md`, the table row "a pipe, a `timeout` wrapper, or one command among
  several in a script — fails": *amended* by a scoped paragraph, not rewritten; the row came from
  `sacct`, and the `timeout` part did not hold for `squeue` on Horizon.
- `conventions/agent-sandbox.md`, "a hang is the same cause wearing a different face":
  *confirmed* by the redirected query that hung.
- `ARCHITECTURE.md` §no-escape-hatch, `squeue -u $USER` as an example of runtime state: *confirmed*,
  unaffected (it is about paths, not sandbox shapes).
- `machines/horizon/notes.md`, "Submit and account", the project name exactly as `taccinfo`
  prints it: *confirmed*; the new paragraph reads the balance from the same command.
- `machines/horizon/notes.md`, "Run agent sessions on compute nodes", every SU charged to the
  allocation: *confirmed*, no conflict (it concerns what is charged, not the submission check).
- `machines/horizon/machine.yaml` `accounting.charge_rate_per_node_hour` (documented queues
  only): *confirmed*, unchanged; the notes say `debug` has no recorded rate.

## 2026-10-10 — Performance references: the design decision

The operator asked, during a Horizon spectroscopy campaign, for per-machine benchmark details so
that later work on a machine can tell when performance is worse than it should be. Discussed
before any leaf was written; the outcome is the locked decision *Performance references* and
§performance-references in `ARCHITECTURE.md`, with obligation 4.8 in `ROADMAP.md`.

**Settled with the operator:**
- rows in schema-validated `machines/<name>/performance.yaml`, with `performance.md` carrying a
  generated table (operator's choice over a hand-written page);
- one probe tier for small node counts: one device, one full node, two and four nodes, at one
  hypercubic local volume, with 1 and 12 right-hand sides;
- three legs at every point: the QUDA dslash and invert tests and the MILC `ks_spectrum` CG, so
  a drop can be localized;
- the MILC leg on a generated, disordered gauge field (`warm` start, fixed seed) with its mass
  calibrated once, then frozen;
- the classes of Horizon campaign figures the first rows will carry were cleared by the operator
  for publication.

**Rejected or set aside:**
- copying the campaign's timing tables: workload-specific run records, which stay in the
  working directory;
- a reference block inside `stack.yaml`: a stack is written once at validation, while reference
  rows accumulate;
- a unit-gauge probe: degenerate free spectrum, so CG converges in a few iterations for
  structured sources, and identical links make cross-geometry correctness checks vacuous;
- a multi-shift leg: same dslash and halo exchange as single-mass CG, and a sloppy-precision
  rule that depends on the input's residuals, so a probe field would not represent production;
- a host-side contraction leg: not needed for the probe's purpose (operator);
- a scaling tier to sixteen nodes with a local-volume sweep, which extrapolation to large jobs
  would need: set aside by the operator in favour of one small-node-count tier. The limit is
  stated in §performance-references.

**Reconciliation.** `ARCHITECTURE.md` §profile-analysis, "Measured profile numbers are not
handbook facts": *amended* with a sentence distinguishing a performance reference from profile
figures; the rule itself stands. §records-in-working-directory: *confirmed*; the per-run evidence
behind a row stays in the working directory. §ensemble-numbers: *confirmed*; campaign rows need a
class decision. §stacks: *confirmed*, unchanged; rows reference stacks rather than living in them.

## 2026-10-10 — Stack build provenance: complete passed-options records, validated pairing, library hashes

While drafting the build-profile change for the Horizon production build (a QUDA `milc-cg`
build plus `QUDA_MAX_MULTI_RHS_TILE=3`), the operator set the requirement that governs
performance references: a performance number in the handbook must never exist without a way to
recover every build flag behind it. Defaults need not be recorded, since the tested commit
settles them; what was passed must be known exactly, and the number must reach it through one
unambiguous stack reference.

**What the stacks did not guarantee.**
- A stack's passed options are its profile's plus its `machine_options`, transcribed by hand and
  never checked against the build. The tile would have been exactly the omission that goes
  unnoticed, had the stack been written from `milc-cg`.
- Of the twelve MILC stacks, seven name their QUDA stack in `validated_stack`, Aurora's in
  `composed_stack`, and four name none, leaving it to be inferred from machine and commit. On
  Perlmutter that inference is not unique: the CUDA 12 and CUDA 13 QUDA `milc-cg` stacks pin
  the same commit. Where the field exists, nothing checks it.
- MILC loads QUDA as a shared library (`QUDA_BUILD_SHAREDLIB=ON`; `ldd` resolves `libquda.so` to
  the install), so an in-place rebuild changes later runs while both records still read as
  correct.

**Decided with the operator.**
- §stacks: a stack's build block is the complete record of what was passed, checked against the
  build tree when the stack is written by a new tool; a composing stack names its dependency in
  `validated_stack` and the validator checks the pairing; library stacks record shared-library
  hashes and measured runs record what they loaded.
- §build-profiles: composition lists its accepted dependency profiles (`composes` plus
  `also_accepts`).
- §performance-references: a row names exactly one stack, the application's, and restates no
  build option.

**Rejected.**
- Recording every resolved default (the full CMake cache and compile defines): unnecessary for
  provenance, since the tested commit settles defaults (operator).
- Restating compiled options in performance rows, which the first draft of §performance-references
  required: a second home for a stack fact.
- Rows naming both the application stack and the library stack: the pairing would then live in
  two places that could disagree.
- Composition by capability alone, drafted for this change and not applied: a library build
  narrowing `QUDA_PRECISION` or `QUDA_RECONSTRUCT` would declare the same capabilities as
  `milc-cg` and still fail MILC at run time.
- An explicit `QUDA_MAX_MULTI_RHS_TILE: "1"` in `milc-cg`: the default (1 at every QUDA commit a
  `milc-cg` stack pins, read from each commit's `CMakeLists.txt`) is settled by the commit.

**Reconciliation.**
- `ARCHITECTURE.md` §performance-references, "the stack and any compiled option that shapes the
  solve, such as a multi-right-hand-side tile": *amended*, the clause removed and the rule stated.
- §stacks rules 1–3 and the supersession paragraph: *confirmed*, unchanged.
- §build-profiles, "Why the capability list": *confirmed*; capabilities still answer what a build
  can do, and now also check every accepted pairing.
- `playbooks/build-lqcd-stack.md` composition step 3 ("the dependency profile named by
  `composes`"): *confirmed* for now and owed an amendment for `also_accepts` under obligation 4.8,
  landing with the schema field.
- `machines/*/stacks/milc-*/stack.yaml`, the `dependency_acquisition` blocks: five owed a
  `validated_stack` under obligation 4.9.

## 2026-10-10 — Work modes never classify handbook development

In a developer-mode session whose work mode was benchmarking, the agent twice classified
upcoming handbook work — a probe tool, then a schema field and validator check — as engineering,
and asked the operator to declare that mode. The operator corrected it: handbook changes are only
ever developer-mode work, and engineering mode means developing LQCD software such as MILC or
QUDA. The text allowed the misreading: `modes/engineering.md` and the decision row said
"changing software" without saying which, and §handbook-modes said the work mode decides what the
agent is doing, which a session building the handbook reads as asking which work mode that is.
The one existing separation, "grants no write access to the handbook", concerned permission, not
scope.

Fixed in the decision row, the §work-modes sketch, §handbook-modes (a paragraph stating the rule
and what happens to the current work mode), `modes/engineering.md` and `modes/developer.md`.
The rule that matters most sits in `modes/developer.md` and §handbook-modes, because a
developer-mode session reads both whatever its work mode, while `modes/engineering.md` loads only
under engineering, after the misclassification has already been made. Not in Tier 0: `AGENTS.md`
has 10 bytes of budget left.

**Reconciliation.**
- `ARCHITECTURE.md` decision *Engineering work mode*: *amended*; its naming rationale
  (engineering, not development, so a work-mode declaration is not read as handbook write access)
  is *confirmed* and complements the new scope sentence.
- §work-modes, the engineering sketch: *amended*. The closing paragraph ("a campaign may pass
  through debugging, engineering, …"): *confirmed*; it is about a campaign.
- §handbook-modes: *amended* with the rule.
- `modes/engineering.md`, the opening definition and the work-mode paragraph: *amended*.
- `modes/developer.md`: *amended* with the rule.
- `modes/debugging.md` ("a feature or refactor is engineering mode"), and the transition lists in
  `modes/benchmarking.md`, `modes/performance.md`, `modes/tuning.md` and `modes/production.md`:
  *confirmed*; each concerns the code or campaign under investigation.
- `AGENTS.md`, `README.md` and `playbooks/start-session.md`, the six-mode lists: *confirmed*,
  unchanged.
- `ROADMAP.md` obligation 4.8, the probe-mass calibration classified as tuning: *confirmed*; it is
  a measurement run, which is project work.

## 2026-10-10 — Build profiles: `also_accepts` in compositions

The first part of obligation 4.8 under the stack-provenance decision: a composition lists every
dependency profile it accepts. `schemas/build-profiles.schema.json` gains an optional
`also_accepts` (a non-empty list of unique profile names) beside `profile`.
`tools/validate-knowledge.py` now applies the existing existence and capability checks to every
accepted profile rather than only to `profile`, names the offending profile in each error, and
rejects a composition that lists its own `profile` again. No profile uses the field yet; the
QUDA tile variant and the MILC profile that accepts it follow.

**Tests** (`tests/test_slice3.py`): a positive case (`mg-staggered`, which declares every
capability `ks-spectrum-hisq-quda` requires) and three negatives — a missing listed profile, a
listed profile narrowed to plain CG, and the composed profile listed again. Run against the
unmodified validator, all three negatives fail, so none is vacuous; the positive case passes
there too, as it should, because the old validator ignored the field.

**Reconciliation.**
- `playbooks/build-lqcd-stack.md`, composition step 3: *amended*, and it now says capability
  matching alone admits nothing.
- `tests/test_slice3.py`, `test_validator_rejects_a_missing_composed_profile`: *confirmed*; the
  primary profile's error message is unchanged.
- `tests/test_slice3.py`, `test_milc_profile_composes_the_validated_quda_profile`: *confirmed*,
  unaffected.
- `software/milc/build-profiles.yaml` and `software/quda/build-profiles.yaml`: *confirmed*,
  unchanged in this step.
- `ARCHITECTURE.md` §build-profiles, "Composition names its accepted dependency profiles
  explicitly": *confirmed*; this step implements it.
- `ROADMAP.md` obligation 4.8: *amended*, this part marked landed.

## 2026-10-10 — Build profiles: the multi-RHS-tile QUDA variant; the GB-baryon ks_spectrum target

Under obligation 4.8. The Horizon production build behind the operator's spectroscopy campaigns
configured QUDA with the `milc-cg` options plus `QUDA_MAX_MULTI_RHS_TILE=3` (read from its
`CMakeCache.txt`), and built the GB-baryon `ks_spectrum` executable beside `ks_spectrum_hisq`.
Neither could be stated as a profile, so no stack could record that build.

- **`software/quda/build-profiles.yaml`: new profile `milc-cg-mrhs-tile3`.** The operator chose
  a profile over a stack-level deviation, because adding the tile to `milc-cg` would change what
  every existing `milc-cg` stack claims it was built with. The 2026-10-02 entry left `milc-cg`
  unchanged because no stack validated the tile; that still holds for `milc-cg`, and the variant
  is validated by its own stack once the probe runs. Its options and capabilities are duplicated
  from `milc-cg`, as `mg-staggered`'s shared options already are, and `tests/test_slice1.py` now
  fails if the two differ in anything but the tile.
- **`software/milc/build-profiles.yaml`, `ks-spectrum-hisq-quda`.** The QUDA composition lists
  the variant under `also_accepts`. The GB-baryon target joins `targets` and
  `capabilities.applications`, the operator's choice over recording it only in a stack; its
  `Make_template` rule, identical at `a5f8f9fa` and `ab5011f5`, supplies its own defines and
  objects, so the profile's options are unchanged. The other MILC profiles that compose
  `milc-cg` (`ks-spectrum-hisq-quda-mg`, `wilson-flow-quda`) do not accept the variant; nothing
  has asked them to.

**Reconciliation.**
- `software/milc/applications/ks-spectrum.md`, "Portable build recipe", "maps to target and
  executable `ks_spectrum_hisq`": *amended* to name both targets, with the guide's coverage gap
  for the GB-baryon output stated. "Require a named profile that supplies its exact options":
  *confirmed*; the profile now supplies them for this target.
- `software/milc/applications/ks-spectrum.md`, the `GB_BARYON` path reducing once: *confirmed*,
  unaffected.
- `software/quda/project.yaml`, `QUDA_MAX_MULTI_RHS_TILE`: *confirmed*, unchanged; the new profile
  points to it rather than restating it.
- `software/quda/build-profiles.yaml`, `milc-cg` and `mg-staggered` (which sets the same tile):
  *confirmed*, unchanged.
- `tests/test_slice1.py`, the pinned QUDA profile list: *amended*, with the drift guard.
- `tests/test_slice3.py`, `test_milc_profile_composes_the_validated_quda_profile`: *amended* to pin
  the accepted list.
- `tests/test_milc_applications.py`, the guide's routing markers: *confirmed*, still present.
- `playbooks/build-lqcd-stack.md`, composition step 3: *confirmed*; it already reads
  `also_accepts`.
- Every existing MILC stack's `composed_profile: …#milc-cg`: *confirmed*, unaffected.

## 2026-10-10 — MILC stacks: every one names its QUDA stack

Obligation 4.9, the backfill the validator's pairing check needs. Before it, six of the twelve
MILC stacks named their QUDA stack in `build.dependency_acquisition.validated_stack`. A check of
all twelve, written for this step, found six that did not, one more than 4.9 listed: the DeltaAI
Wilson-flow stack carries a pointer under a different key, `equivalent_validated_stack`, which an
earlier `grep` for the field name had counted as present.

**Five now name it in `validated_stack`,** each settled from the record and the handbook's history
rather than from machine and commit alone:

- `machines/aurora/stacks/milc-sycl-quda-ks-spectrum-2026q4` → `quda-sycl-milc-cg-2026q4`, moved
  from a `composed_stack` key. The notes name the same stack, and it is the only QUDA stack on
  Aurora.
- `machines/frontier/stacks/milc-rocm7-quda-ks-spectrum-2026q3` → `quda-rocm7-milc-cg-2026q3`.
  The notes say "the already validated QUDA `milc-cg` installation"; it is the only QUDA stack on
  Frontier, now and when the MILC stack was added (`6537217`), at the same QUDA commit
  (`7733f60b`) and ROCm 7.1.1.
- `machines/perlmutter/stacks/milc-cuda12-quda-ks-spectrum-2026q3` →
  `quda-cuda12-milc-cg-2026q3`. When the MILC stack was added (`7d202ee`, 2026-08-17), that was
  the only Perlmutter QUDA stack, so the notes' "the already validated Perlmutter QUDA `milc-cg`
  installation" can mean nothing else; both record CUDA 12.9.41.
- `machines/perlmutter/stacks/milc-cuda13-quda-ks-spectrum-2026q3` →
  `quda-cuda13-milc-cg-2026q3`. Both were added in one commit (`960cb3d`, "Add Perlmutter stack
  for CUDA 13") and both record `cudatoolkit/13.2`, CUDA 13.2.78. The weakest of the five: the
  CUDA 12 installation existed by then at the same QUDA commit, and neither record holds an `ldd`
  or run path that pins the library. That the CUDA 13.2 MILC build linked the CUDA 13.2 QUDA
  installation added beside it is `[inferred]` from the paired commit and the matching toolkit.
- `machines/perlmutter/stacks/milc-cuda13-quda-ks-spectrum-mg-2026q3` →
  `quda-cuda13-mg-staggered-2026q3`, which its notes name; same QUDA commit (`b6998853`) and
  CUDA 13.2.78.

**One keeps `equivalent_validated_stack`, the operator's choice.**
`machines/deltaai/stacks/milc-cuda12-quda-wilson-flow-2026q3` built its own QUDA ("fresh QUDA
build using the composed profile") and names `quda-cuda12-milc-cg-2026q3` as the equivalent:
same commit (`b6998853`) and profile. Naming it in `validated_stack` would have claimed a library
the run did not load. §stacks now says such a stack names the equivalent stack under the same
checks, keeps its build flags recoverable through it, and carries no performance reference
unless it records the hash of the library it built. Rejected: leaving it outside the pairing
check, which would leave its QUDA flags known only through a profile name.

For all twelve, the named stack is on the same machine, its tested QUDA commit equals the MILC
stack's, and its `profile_options_from` equals the MILC stack's `composed_profile`: the
conditions the pairing check will enforce. No stack's validation record, date or result changed.

**Reconciliation.**
- The five `dependency_acquisition.mode` lines ("existing validated QUDA stack installation";
  for the MG stack, "existing QUDA installation built from the mg-staggered profile"):
  *confirmed*; they now name the installation they describe.
- The Wilson-flow stack's `mode` ("fresh QUDA build using the composed profile") and its
  `equivalent_validated_stack`: *confirmed*, unchanged.
- The notes of the six stacks: *confirmed*, unchanged; each agrees with the stack now named.
- Aurora's `composed_stack` key: *deleted*; nothing read it, and the stack schema leaves
  `dependency_acquisition` open, so the change needs no schema change.
- `ARCHITECTURE.md` §stacks, "A composing stack names its dependency stack": *amended* with the
  fresh-build case.
- `ROADMAP.md` obligation 4.9: *removed* as complete; 4.8's pairing check *amended* to cover both
  fields and to say its prerequisite has landed.

## 2026-10-10 — Validator: the dependency-stack pairing check

Part of obligation 4.8, enforcing §stacks' "a composing stack names its dependency stack, and the
pairing is validated". `tools/validate-knowledge.py` gains `validate_dependency_pairing`, called
from `validate_stack_references` for every stack whose profile composes a dependency (today the
twelve MILC stacks). It requires exactly one of `validated_stack` and
`equivalent_validated_stack` in `build.dependency_acquisition`, naming
`machines/<machine>/stacks/<stack>/stack.yaml` on the stack's own machine; the named record must
load, be a stack of the composed software, have tested the same dependency commit, and carry as
`profile_options_from` the stack's `composed_profile`, which the application profile must accept
(`composes` or `also_accepts`). A profile composing more than one dependency is reported rather
than half-checked, because `dependency_acquisition` names one stack; none exists.

**Tests** (`tests/test_slice3.py`, `DependencyPairingTests`): every MILC stack in the tree pairs
cleanly; the fresh-build stack pairs through `equivalent_validated_stack`; and eight negatives,
one per condition: neither field, both fields, another machine, a missing record, a stack of the
wrong software, a dependency-commit mismatch, a composed profile differing from the named stack,
and a self-consistent pair whose profile the application profile does not accept (checked to
raise only that error). Run against the validator before this change, all eight negative
assertions fail and the two positive tests pass, so none of the negatives is vacuous.

**Reconciliation.**
- `ARCHITECTURE.md` §stacks, the pairing and fresh-build paragraphs: *confirmed*; this implements
  them.
- `validate_stack_references`'s existing `composes` check (composed software present in
  `tested_software`): *confirmed*, kept; the commit comparison relies on it.
- `tests/test_slice3.py`, `test_composed_stack_cross_references_are_complete`: *confirmed*; it
  still reports no errors over the whole tree.
- `ROADMAP.md` obligation 4.8: *amended*, the pairing check marked landed.

## 2026-10-10 — Stacks: the build-record completeness checker and the library hashes

Part of obligation 4.8, implementing §stacks' "completeness is checked against the build itself
when the stack is written". New `tools/check-stack-build-record.py` 1.0.0 (runner
`tools/run-check-stack-build-record`), with `cmake`, `make` and `hashes` modes, and two optional
stack-schema fields, `build.installed_libraries` and `build.record_checks`.

**The design changed after a prototype on the operator's Horizon build** (QUDA `ba501e4f8`,
read-only). Reading QUDA's declared defaults resolved 65 of 105 `QUDA_*` cache values, and the
five that differed from their default were exactly the flags the configure command passed, so the
approach finds real passed flags. But 34 defaults are computed (from other variables, per target,
or from the environment), too many to confirm by hand on every stack. CMake's cache does not mark
command-line values, because `option()` and `set(CACHE)` overwrite the help string, and neither
build log recorded the commands. So the executed command is the evidence of what was passed, and
the cache, the declared defaults and the log are consistency checks on it. Computed defaults are
counted, not confirmed; those that read the environment are named.

**Calibration on the same build** found two real omissions in a hand-drafted record and three
tool defects, all before the tests were written:
- the configure command passes `CMAKE_INSTALL_LIBDIR=lib` and `CMAKE_INSTALL_PREFIX`, which the
  drafted record lacked — the omission the tool exists to catch;
- a backtick command substitution was compared literally, booleans in `make` mode were
  canonicalized to `TRUE`/`FALSE` rather than MILC's `true`/`false`, and shell operators and
  redirections did not end a command, so `|| make_status=$?` read as a make variable.
With those fixed and the record completed, both the QUDA configure and the MILC build of both
targets report no findings: 64 `QUDA_*` values checked against declared defaults, 32 computed and
1 undeclared not cross-checked, and one environment-reading default (`QUDA_NVSHMEM_HOME`).

**Tests** (`tests/test_check_stack_build_record.py`, 19): a complete record with no findings in
each mode; seven CMake negatives (a passed flag missing from the record, a recorded value
differing from the one passed, a passed value that never reached the cache, a cache value nobody
passed, a recorded-but-unpassed option differing from the build, a source checkout at another
commit, two configure invocations) and a warning for a configure without `--fresh`; six Make
negatives or undecided cases; a hash test that skips symbolic links and prints no absolute path;
and two controls that disable the stale-cache and missing-flag checks in the tool's source and
show the matching negative then goes quiet. `tests/test_slice2.py` bounds the schema fields: no
absolute or parent-relative library path, a full sha256, no recorded check with errors, and a
resolution required for anything left undecided.

**Weaknesses, stated.** A build script can change after it ran; the playbook now asks for the
commands in the build log. Defaults that read the environment make "anything not passed took its
default" true only up to the environment; the tool names them.

**Reconciliation.**
- `ARCHITECTURE.md` §stacks, "A stack's build block is the complete record of what was passed":
  *confirmed*; "the stack records its result" is `build.record_checks`.
- `playbooks/build-lqcd-stack.md` §5 (capture the resolved cache and the module list):
  *confirmed*, and *amended* with the command-logging and `--fresh` rule; §7: *amended* with the
  check, the two fields and the performance-reference consequence.
- `tests/test_slice2.py`, every recorded stack validates: *confirmed*; no existing stack uses the
  new fields.
- `ROADMAP.md` obligation 4.8: *amended*, the checker and fields marked landed and the row-side
  requirement named as still owed.

## 2026-10-10 — Performance references: the schema, the table generator, the admission checks

Part of obligation 4.8. `schemas/performance.schema.json` (`schema_version` 1, declared in
`handbook.yaml`) binds `machines/<name>/performance.yaml`: one file per machine holding a list of
rows, each naming its own application stack, so one machine carries rows for any number of
stacks — the operator's question when this was drafted. `tools/build-performance-tables.py`
1.0.0 renders the rows into the marked block of `machines/<name>/performance.md`, grouped by
stack, and `--check` reports a missing page, a missing or doubled block, or a stale table.

**A row** records its stack and everything that makes it comparable — solver path, masses and
right-hand sides, the precision and reconstruction the run reports, placement (nodes, ranks, the
device a rank drives, `node_geometry`, local volume, the dimensions off node, binding), warm
state, iterations, and the metric with its statistic, range, solves and runs — and no build
option: `additionalProperties: false` rejects one. A probe row also records the probe and
version and the libraries the run loaded; a campaign row records its workload and how its
library was established.

**The validator** binds the schema and, per row, requires a stack on the same machine that is an
application stack paired with its dependency stack; passed `build.record_checks` on both; for a
probe row, every loaded library's path and hash among the dependency stack's
`installed_libraries`; and for a stack that built its own dependency, its own recorded libraries.
It also checks what the schema cannot express — ranks equal to the product of `node_geometry`,
ranks dividing evenly over nodes, no off-node dimension on one node, the value inside its range,
and unique ids — and runs the generator's `--check`, counted as "performance tables current".
The schema-object count moves from 43 to 44 for the new schema file; `tests/support.py` follows.

**Tests** (`tests/test_performance_references.py`, 18): one machine holding rows for two stacks,
grouped by stack in the generated table; the manifest's schema version; and sixteen negatives —
an unchecked stack, an unchecked dependency stack, a mismatched library hash, a library stack
named as a row's stack, another machine's stack, a fresh dependency build without hashes, a probe
row without libraries, a build option in a row, a campaign row without a workload, a geometry not
making the rank count, an off-node dimension on one node, a value outside its range, duplicate
ids, a stale table, rows without a page, and a page without markers. Against the validator before
this change all sixteen negatives fail and both positives pass.

**Ordering consequence.** Horizon's campaign rows cannot land before the Horizon production
build's stacks, which carry the record checks and exist only after a validation run, so obligation
4.8 now lists the probe run before Horizon's first performance files.

**Reconciliation.**
- `ARCHITECTURE.md` §performance-references (one canonical home, a generated view, a row naming
  one stack and restating no build option, admission only for checked stacks): *confirmed*;
  implemented here. The directory layout already lists both files and the schema.
- `tools/validate-knowledge.py`'s schema bindings and summary line: *amended*.
- `tests/support.py`, `EXPECTED_SCHEMA_OBJECTS`: *amended*, 43 → 44.
- `ROADMAP.md` obligation 4.8: *amended*, these pieces marked landed and the order of the rest
  corrected.

## 2026-10-10 — The staggered-CG throughput probe: leaf and tool, probe 0.1.0

Part of obligation 4.8. `software/milc/probes/staggered-cg-throughput.md` explains the probe and
`tools/milc-quda-cg-probe.py` 1.0.0 carries its parameters (`describe`), writes a run's inputs
and manifest (`inputs`), and checks a run and drafts rows (`analyze`). The probe is 0.1.0: its
mass and tolerance wait for a calibration run, so `inputs` writes only calibration inputs and
`analyze` drafts no rows until they are frozen.

**Settled with the operator before writing:** a single tier at one device, one node, two and four
nodes; 1 and 12 right-hand sides; a MILC leg on a `warm` field and QUDA's invert and dslash tests at
every point; 48⁴ per rank, chosen from `tools/quda-staggered-memory.py` to fit a 40 GB A100; six
single-RHS solves and four 12-RHS blocks per leg, the first of each excluded.

**Found while writing, each fixed before review:**
- *Weak scaling breaks cross-geometry correctness.* Each ladder point has its own global lattice,
  so its own warm field, plaquette and correlators. A consistency leg was added: one fixed global
  volume (24³×48, divisible at every ladder point) with the same seed everywhere, whose plaquette,
  NERSC checksum and correlators must agree.
- *The geometry ladder as first proposed put only t off node at four nodes.* With QMP, MILC
  ranks are numbered x fastest (MILC declares no dimension map; `QMP_topology_mpi.c` `get_rank`),
  so `1 2 2 4` on four 4-rank nodes splits only t across nodes. The tool now derives the ladder:
  a node's ranks fill the fastest dimensions and nodes split t, then z; it computes the off-node
  dimensions for any ranks-per-node and refuses a ladder the volumes cannot divide.
- *QUDA's tests default to t-fastest rank order.* They now run with `--rank-order row`, and
  `analyze` requires the row-major line in every QUDA log.
- *The 12-RHS QUDA invert needs `--nsrc-tile`*: without a tile above 1 the test loops single
  solves; with it each block goes through `invertMultiSrcQuda`, the path MILC uses.
- *QUDA's invert Gflops is summed over ranks* (`timer.cpp`), so the probe divides it by the rank
  count; the dslash test's counters are per process and are reported as printed.
- *Correlator keys would collide*: every pion shares source, operator and mass labels, so each
  meson now writes its own file.
- *Two tool defects caught by the tests*: `--job-id` swallowed the file arguments passed after
  it, and the first-solve exclusion was applied in two places, which the control exposed.

**Checked against the real executable.** All eight inputs the tool generates for 4 ranks per node
(both legs at every point) parse clean under `tools/milc-proofread-input.sh` with the Horizon
production build's `ks_spectrum_hisq`, re-checked after the correlator-file change.

**Tests** (`tests/test_milc_quda_cg_probe.py`, 19): the frozen definition, inputs refused for an
unfrozen probe without a calibration mass and for a frozen probe with one, a non-empty output
directory refused, the ladder for 4 and 12 ranks per node, a ladder refused for 5, the MILC inputs'
sets and per-meson files, the QUDA commands' rank order, verification and block tile; a complete
synthetic run analyzed with the first solve excluded and QUDA's figure divided by ranks; nine
negatives (plaquette or checksum differing between points, a missing or malformed correlator, a
wrong solve count, an incomplete run, non-convergence, a QUDA log in the wrong rank order, a
missing QUDA output); and a control that removes the first-solve exclusion and shows the slow
first solve then counts.

**Reconciliation.**
- `ARCHITECTURE.md` §performance-references, "the probe fixes the workload", the ladder "one
  device, every device of one node, then two and four nodes", and the unit-gauge ban: *confirmed*.
- `software/milc/timing.md`, `CONGRAD5` is per rank, nominal and precision-blind: *confirmed*; the
  leaf points to it.
- `software/milc/applications/ks-spectrum.md`, propagator sets as execution units:
  *confirmed*; the leaf cites the set-type parser rather than restating the guide.
- `tools/milc-compare-fnal-correlators.py`: *confirmed*, reused unchanged.
- `ROADMAP.md` obligation 4.8: *amended*, the leaf and tool marked landed and the freeze listed as
  owed.

## 2026-10-10 — The staggered-CG throughput probe frozen at 1.0.0

Part of obligation 4.8. One calibration run on a Horizon GB200, in tuning mode and submitted by the
operator, chose the probe's mass and settled its volume; `tools/milc-quda-cg-probe.py` 1.1.0 now
carries probe 1.0.0. The run's outputs, the prediction record and its comparison stay in the
operator's working directory.

**What it measured** (one rank on one GPU, warm unless stated):
- single-RHS CG on the probe's warm field at 48⁴ took 14,045, 5,598, 2,680, 1,248, 495 and 247
  iterations at masses 0.002, 0.005, 0.01, 0.02, 0.05 and 0.1. By the rule fixed beforehand —
  the scanned mass in 1000–3000 iterations nearest 2000 — the mass is 0.01;
- at 0.01 the 40⁴ count was 2,665, so the mass holds at the frozen volume;
- MILC's `CONGRAD5` rate at 40⁴ was 92 % (1 RHS) and 98 % (12 RHS) of the 48⁴ rate;
- QUDA's dslash and invert tests ran and passed with the probe's command lines, in row-major rank
  order; the invert test's rates agreed with MILC's within 1 % on the same paths;
- first warm solves ran slower than later ones, and per-iteration time rose for short solves.

**The miss that changed the volume.** Every leg's device footprint was about 1.6 times
`tools/quda-staggered-memory.py`'s plain-CG estimate, at 48⁴ and 40⁴ alike; at 48⁴ the QUDA
12-RHS invert needed more than a 40 GB A100 holds. The probe's design required a volume that fits
that device, so the operator chose 40⁴, which every measured leg fits with room, at a rate cost on
the GB200 of a few percent. The fit's calibration is Perlmutter A100 plain CG; this workload adds
QUDA's HISQ link construction and a 12-RHS block, so the miss is an observation outside its
envelope, and no fitted constant changes. Whether to record that observation beside the fit is a
separate decision.

**The analyzer defect found.** Two runs of one input on one rank gave the same NERSC checksum and
plaquettes differing in the last digit, so the consistency leg's exact plaquette comparison would
have failed a correct run. The checksum is now the exact fingerprint and the plaquette is compared to
a relative limit; that limit and the correlator-agreement limit are frozen with the probe.

**Frozen without measurement.** The tolerance, the campaigns' light-quark residual; and the
correlator-agreement limit, an order of magnitude above the largest cross-build difference those
campaigns recorded.

**Tests** (`tests/test_milc_quda_cg_probe.py`, now 22): updated for a frozen probe, with the
unfrozen path exercised by perturbing the mass away; new cases for drafted rows, a plaquette
differing only by rounding (accepted), and correlators beyond the limit (rejected). Against the
0.1.0 tool the updated tests fail, most of them because it writes no inputs without calibration
flags; the two new analyzer cases fail on their own grounds. All eight inputs the frozen tool
writes for four ranks per node parse clean under `tools/milc-proofread-input.sh`.

**Reconciliation.**
- `software/milc/probes/staggered-cg-throughput.md`, status, volume and correctness paragraphs:
  *amended*; the leaf still restates no parameter value.
- `software/quda/solvers/staggered-memory.md` and the memory tool: *confirmed*, unchanged.
- `ARCHITECTURE.md` §performance-references, "sized for the smallest device the handbook covers":
  *confirmed*; the freeze keeps it true.
- `ROADMAP.md` obligation 4.8: *amended*, the freeze marked landed.

## 2026-10-10 — The staggered-CG throughput probe 1.1.0: no dslash legs, no checksum

Part of obligation 4.8. The first Horizon probe run (probe 1.0.0, three jobs, all four points)
completed every leg, but `analyze` failed it on one check and two of its figures proved
unusable. A tuning trial, submitted by the operator, settled both. Runs, records and comparisons
stay in the operator's working directory. `tools/milc-quda-cg-probe.py` 1.2.0 carries probe 1.1.0.

**The checksum check was wrong, not the field.** The consistency leg printed four different NERSC
checksums at four points, while the plaquette (within 1e-14), the link trace (to 1e-13) and both
correlator pairs agreed. MILC built on QMP reduces the checksum through `QMP_binary_reduction`,
which QMP implements as an `MPI_Allreduce` of 4 `MPI_BYTE` with a user operation that ignores its
length. A test program in the trial, linked against the stack's `libqmp`, observed Open MPI 5.0
handing that operation 2-byte pieces on 2 ranks and 1-byte pieces on 4; one word's sum came out
wrong in 488 of 1,000 trials and 1,000 of 1,000 respectively, exactly as a plain-MPI replica of
the pattern did. Independently, two production campaigns on 4 ranks each printed different
checksums for every lattice file both had read. The calibration had seen the checksum repeat only on one
rank. The comparison is removed; the plaquette and correlators remain the consistency check.

**The dslash legs measured their own warm-up.** At 100 calls the dslash test gave half its rate
in one pass of a job and twice it in the other, on the same node. The trial ran 100, 1,000 and
10,000 calls, repeated and interleaved, beside 100 ms clock telemetry:
- the rate rose with the call count at every point — on one device, 1 RHS, about 1.04 ms per
  call over the first 100 calls, 0.52 over the next 900 and 0.38 after;
- the SM clock was at its maximum before every window and during the slowest, so the clock-ramp
  hypothesis written beforehand is refuted; the cause was not found;
- by the rule fixed beforehand (repeats within 2 % for both RHS counts at one device and one
  node), 1,000 calls failed at one device (7.6 %) and 10,000 failed at one node, 1 RHS (2.4 %).
The legs are removed. The invert test, thousands of iterations per solve, repeats within 0.2 %.

**Removing legs does not cost the run.** The new rule, in the leaf and §performance-references: a
version that only removes legs analyzes runs of the version before it, after regenerating every
remaining input — the MILC input files the run read and the QUDA command lines its manifest
recorded — and finding them identical. The 1.0.0 run's eight MILC inputs regenerate byte-identical,
and 1.2.0 analyzes it as probe 1.1.0 with no errors. One residual, judged small and unmeasured: in
that run the dslash legs ran between the MILC and invert legs and shared the job's tunecache, so
some kernel settings the invert legs used may have been chosen by the dslash test's tuning; MILC,
which uses the same kernels at the same volume, had already tuned them first.

**Tests** (`tests/test_milc_quda_cg_probe.py`, now 28): dslash cases replaced by invert ones; the
checksum case inverted (a differing checksum is accepted); new cases for an earlier run that only
lost legs (analyzed as 1.1.0, legs ignored), one whose MILC input file or QUDA command differs, one
with a leg this version did not remove, and an unlisted version (each refused); and a control that
drops the input-file comparison and shows the changed input then passes. Against tool 1.1.0, 11 of
the 28 fail.

**Reconciliation.**
- `software/milc/probes/staggered-cg-throughput.md`: summary, status, legs table, the reading of a
  drop, the correctness paragraph and the run steps *amended*; its statement that the checksum
  must be identical at every point *deleted*, with the mechanism in its place.
- `ARCHITECTURE.md` §performance-references, "Changing a frozen parameter makes a new probe
  version, and rows of different versions are not compared": *confirmed*, with the leg-removal rule
  added; "runs the application's solver and the solver library's own tests at the same points":
  *confirmed*, the invert test remaining.
- The 1.0.0 entry above, "The checksum is now the exact fingerprint": *superseded* by this entry;
  left as written.
- `ROADMAP.md` obligation 4.8: *amended*.

## 2026-10-10 — QMP_binary_reduction and MILC's NERSC checksum

New leaf `software/qmp/binary-reduction.md`, from the probe run's checksum failure and the test
program in the dslash trial (previous entry). It moves the mechanism out of the probe leaf, which
now links to it, and adds what the probe did not need: MILC's only caller is `nersc_cksum`; a NERSC
archive saved from more than one rank gets a wrong header checksum (from source, no archive
written); MILC's XOR file checksums use a native reduction and stay sound, as every production
read on 4 and 8 ranks confirmed; MILC built on MPI alone is unaffected. The suggested QMP fix is
untested, and whether QMP upstream knows of the defect was not checked: the sandbox could not
reach GitHub.

**Reconciliation.**
- `software/milc/probes/staggered-cg-throughput.md`, the checksum paragraph: *amended* to a link;
  its three mechanism sources move to the new leaf.
- `software/qmp/README.md`: *amended*, a pointer added.
- `software/milc/internals/gauge-io-cost.md`, "Both verified their checksums": *confirmed*; those
  are file checksums, not the NERSC sum.

## 2026-10-10 — Stacks: a build cost may be "not measured"

The Horizon production build that the probe run validated was neither timed nor measured, and the
stack schema required both a wall time and a peak per-process memory. File modification times
bound the wall time only loosely and can be moved by a later copy or install, so the operator
chose to allow `not measured` rather than an estimate. `schemas/stack.schema.json` now accepts
`not measured` for `build.cost.wallclock` and `build.cost.maximum_reported_rss_kib`, and otherwise
requires a wall time that starts with a number (every recorded stack's does) and a positive
integer memory. A new case in `tests/test_slice2.py` accepts the unmeasured cost and rejects an
estimate in words, an empty time, memory in words and zero.

**Reconciliation.** `ARCHITECTURE.md` §build-profiles, "The stack records the cost": *amended*,
the unmeasured case added. `playbooks/build-lqcd-stack.md` step 5, "Capture ... elapsed build time
... and carefully labelled memory measurement": *confirmed*; it still asks for the measurement.

## 2026-10-10 — Horizon production stacks with build records

Part of obligation 4.8. `machines/horizon/stacks/quda-cuda13-milc-cg-mrhs-tile3-2026q4` and
`milc-cuda13-quda-mrhs-tile3-ks-spectrum-2026q4` record the build the Horizon ks_spectrum
campaigns run on, validated by the probe run. They are the first stacks with `record_checks` and
`installed_libraries`:
- `tools/check-stack-build-record.py` found 0 errors and 0 undecided for both: QUDA's 13 passed
  `-D` values against its cache and source (64 defaults cross-checked, 33 computed or undeclared),
  MILC's 30 make variables against its Makefile and log. The evidence for the commands is the
  build scripts read afterwards, because the logs do not echo them; the build playbook calls that
  weaker, and each record says so.
- The installed `libquda`, `libqmp` and `libqio` hashes equal those every probe job loaded.
- Both builds ran in one batch job and were not timed or measured; the cost fields say so, as the
  previous entry allows.

The MILC stack names the QUDA stack as `validated_stack` and composes `milc-cg-mrhs-tile3`, which
its profile accepts. The QUDA stack's validation is the probe's QUDA legs (host-verified on one
GPU, converged on 4, 8 and 16 ranks); the MILC stack's is the probe's MILC legs and its
cross-geometry consistency leg.

**Reconciliation.** `machines/horizon/stacks/quda-cuda13-milc-cg-2026q3/notes.md`, "whether
compute nodes reach the network was not established": *amended*; this build configured in a batch
job and downloaded its dependencies. `ROADMAP.md` 4.8: *amended*. `tests/support.py`
`EXPECTED_SCHEMA_OBJECTS`: *amended*, 44 to 46 for the two stack records.

## 2026-10-10 — Horizon's first performance references

Part of obligation 4.8. `machines/horizon/performance.yaml` holds the eight probe rows of the
Horizon probe run (four points, 1 and 12 RHS, probe 1.1.0), drafted by
`tools/milc-quda-cg-probe.py analyze` and completed by hand only where the tool leaves
placeholders: the device, the binding, the date and the source. Each row names the MILC stack;
the validator admitted them because both stacks carry record checks and the loaded libraries
match the QUDA stack's recorded hashes. `machines/horizon/performance.md` holds the reading and
the generated table.

**A tool defect, fixed.** The job's library listing names each library twice, because `ldd`
reports it twice, and the drafted rows repeated them; the schema requires unique entries. Tool
1.2.1 keeps each library once. The drafting test now feeds a doubled listing; against 1.2.0 it
fails. `tests/test_performance_references.py`'s missing-page case now removes Horizon's real
page before writing rows without one, and `tests/support.py` counts 47 schema objects.

**Campaign rows**, after the operator's class decision to admit them (§ensemble-numbers; the
decision is recorded in the working directory). Row ids and workloads name no campaign. Three rows from the confirmatory production
benchmark, 10 configurations per campaign: one campaign's multi-shift solves, another's light-mass
3-RHS solves and a third's 9-RHS solves. Solves under 1,000 iterations are left out, because they
measure per-call overhead: charm-mass solves of about 100 iterations ran between 2,700 and 7,800
GFLOP/s across identical calls. The multi-shift row records double-single: MILC's multi-shift QUDA path
uses half precision only above a residual of 3e-5. The benchmark jobs did not list their loaded
libraries, so each row's library evidence is the executable's hash and run path.

**The MILC stack, amended.** One campaign runs the profile's second target, built by a second script with
the same 30 make variables; its build-record check found 0 errors, and the stack now carries it as
a second record check. The production benchmark (30 of 30 configurations accepted) is added to the
stack's validation, as the second target's only one; its scope limit and notes are amended.

**Reconciliation.** `ROADMAP.md` 4.8: *amended*, complete. The MILC stack's scope limit "was not
built by the checked make command": *amended*. `software/milc/probes/staggered-cg-throughput.md`,
"it also prints draft `performance.yaml` rows whose device, binding, date and source still need
filling in": *confirmed*.

## 2026-10-10 — Solver selection: deflated CG has DeltaAI path evidence

`software/quda/solvers/staggered-solver-selection.md` said no stack exercised deflated CG and
called it runtime-unvalidated. The DeltaAI `quda-cuda12-milc-cg-2026q4` and
`milc-cuda12-quda-ks-spectrum-2026q4` stacks, admitted 2026-10-07, both ran an eigensolve and a
deflated solve, and ROADMAP obligation 5.1 already said so. The table's deflated-CG row and the
sentence closing the multigrid paragraph now describe that evidence and its limits, and the leaf
cites both stack records. Found in review, not from a run.

**Reconciliation.**
- `staggered-solver-selection.md`, the deflated-CG table row and "Deflated CG remains compiled
  but runtime-unvalidated": *amended*.
- `staggered-solver-selection.md`, gate 2 (linked, native-harness, or compiled-only):
  *confirmed*; generic.
- `software/quda/solvers/staggered-deflated-cg.md`, "the stack has validated both the
  eigensolve and the deflated solve": *confirmed*; a precondition, not a catalog claim.
- `playbooks/tune-solver.md`, "Keep compiled-only candidates explicitly labelled as
  experimental": *confirmed*; generic.
- `software/quda/internals/milc-deflation-space.md`, "no validated stack yet covers the
  exact-current path": *confirmed*; neither DeltaAI stack ran exact current.
- The other stacks' `scope_limits` saying no deflated solve was exercised: *confirmed*; each is
  true of its own stack.

## 2026-10-10 — QUDA README: linked MILC multigrid is validated

`software/quda/README.md` said the `mg-staggered` profile's Perlmutter stack "does not validate
linked MILC multigrid", true of that stack but read as a statement about the catalog, which since
the linked-MILC MG stack does validate one hierarchy through MILC. The sentence now names the
native stack and points to the linked one.

**Reconciliation.**
- `software/quda/README.md`, "it does not validate linked MILC multigrid": *amended*.
- `software/quda/build-profiles.yaml`, `mg-staggered` notes: *confirmed*; already names both stacks.
- `software/quda/solvers/staggered-solver-selection.md`, the multigrid row and the two-stack
  paragraph: *confirmed*.
- `playbooks/tune-solver.md`, the native-seed and linked-stack paragraph: *confirmed*.

## 2026-10-11 — DeltaAI production stacks with build records

`machines/deltaai/stacks/quda-cuda12-milc-cg-mrhs-tile3-2026q4` and
`milc-cuda12-quda-mrhs-tile3-ks-spectrum-2026q4` record the build DeltaAI's three production
ks_spectrum campaigns run on: QUDA `00c7ef33` with `QUDA_MAX_MULTI_RHS_TILE=3`, and MILC `6bd16fce`
on `fix/baryon-normalization` (one commit on develop `6b9b8a06`), both targets. They are DeltaAI's
first stacks with `record_checks` and `installed_libraries`:
- `tools/check-stack-build-record.py` 1.0.0 found 0 errors and 0 undecided: QUDA's 12 passed `-D`
  values against its cache and source (64 defaults cross-checked, 32 computed or undeclared), and
  each MILC target's 30 make variables against its Makefile and log. The evidence for the commands
  is the build scripts read afterwards. The first QUDA pass reported one error, the draft's
  `CRAY_ACCEL_TARGET`, an environment variable the script exports and never a cache entry; it was
  removed from `machine_options` and the toolchain's `target_module` carries it.
- The installed library hashes equal the files the production executables' `RPATH` resolves; the
  libraries are unchanged since 2026-10-02, before the first production run.

Validation is the production campaigns: 30 configurations, 10 per campaign, accepted under the
benchmark contract of the next entry, on 8 ranks over two nodes and 12 over three. No QUDA test
executable ran, so nothing was host-verified, and there is no cross-geometry check; both scope
limits say so, and the staggered-CG probe would add both.

**Reconciliation.** Statements about DeltaAI MILC linking: `milc-cuda12-quda-ks-spectrum-2026q4`'s
scope limit and notes ("`-g` no longer links here"): *confirmed*. The new build passes its make
variables through the environment, so the Makefile's OpenMP `+=` still applies; the 2026q4 build
passed `LDFLAGS` on the command line, which replaces it (`software/milc/build.md`, confirmed). The
new MILC stack states the difference rather than contradicting the old one. `ROADMAP.md` 5.1's
DeltaAI deflation stacks: *confirmed*, untouched. `tests/support.py` `EXPECTED_SCHEMA_OBJECTS`:
*amended*, 47 to 49 for the two stack records.

## 2026-10-11 — DeltaAI's first performance references (campaign rows)

`machines/deltaai/performance.yaml` holds three campaign rows on the same three workloads as
Horizon's: multi-shift over 10 masses, light-mass 3-RHS, and 9-RHS. The operator's class decision
admits them on Horizon's terms (§ensemble-numbers; recorded in the working directory). Unlike
Horizon's, they come from **existing production jobs, analyzed only**: one 10-configuration batch
per campaign, chosen by a rule fixed before any throughput was read (the most recent all-`ok`
batch), under a contract frozen in the working directory first. The solve-class definitions are
Horizon's, the warm-state check is a log line (`tunecache.tsv` loaded once and never saved), and
every configuration passed `tools/extract-milc-timings.py` 1.2.0's convergence accounting and its
captured scheduler step state. The working-directory extractor was made to fail on purpose
three ways (a tunecache save, a failed configuration, a non-separating iteration threshold).

The rows sit at DeltaAI's production placements (12 ranks on three nodes, 8 on two), not
Horizon's, because each machine places a campaign by its memory; `performance.md` says the
cross-machine comparison is between stacks at their own placements. No probe rows yet: the probe
inputs, batch script, contract and prediction are prepared in the working directory for the
operator to submit. `performance.yaml` is a third schema object, so
`EXPECTED_SCHEMA_OBJECTS` goes from 49 to 50.

**Reconciliation.** `machines/deltaai/notes.md`: no statement about throughput; *confirmed*.
`software/milc/probes/staggered-cg-throughput.md`: untouched. `ROADMAP.md` watch items: a
campaign-row extractor added at two uses.

## 2026-10-11 — DeltaAI: ghx4-interactive takes at most two nodes

The machine profile recorded four nodes per job on `ghx4-interactive`, from NCSA's user guide.
A four-node probe job was rejected at submit time ("Node count specification invalid"), and
`scontrol show partition ghx4-interactive` reports `MaxNodes=2` and `MaxTime=02:00:00`.
`maximum_nodes_per_job` is now 2, with the `scontrol` reading as a source. The running-node-hour
and one-job limits come from the partition's QoS, which was not read, so they stay as documented.

**Reconciliation.** `machines/deltaai/machine.yaml`, `interactive_limits.maximum_nodes_per_job`:
*amended*. `machines/deltaai/notes.md`, "two-hour, four-node, and eight-running-node-hour-per-user
limits": *amended*. `machines/deltaai/stacks/milc-cuda12-quda-ks-spectrum-2026q3/notes.md`, "the
one-node application validation fits DeltaAI's interactive limits": *confirmed*. The
`partition: ghx4-interactive` records in three DeltaAI `stack.yaml` files, all one-node runs:
*confirmed*.

## 2026-10-11 — DeltaAI probe rows, and the probe in both production stacks' validation

The staggered-CG throughput probe 1.1.0 ran on DeltaAI on the production build, in three
operator-submitted jobs: one GPU and one node, and two nodes, on `ghx4-interactive`; four nodes on
`ghx4`, since the interactive queue takes at most two. All 28 legs completed. The three jobs
recorded identical library hashes, executables and manifest, equal to the QUDA stack's
`installed_libraries`, and `tools/milc-quda-cg-probe.py analyze` over their outputs together found
no error, so its eight draft rows enter `machines/deltaai/performance.yaml` beside the campaign
rows. A contract and prediction were written in the working directory before any job ran.

Two results missed the prediction. **The one-GPU and one-node rates were above their intervals**:
the prediction scaled Horizon's probe rows by 0.51, the ratio of the two machines' light-mass
campaign rows, which sit at different placements (one board with nothing off node on Horizon, two
nodes with t off node here). At like placements the ratio is 0.60–0.70, and 0.54 for 12 RHS on
four nodes; `performance.md` now sends a cross-machine comparison through the probe rows.
**QUDA's 12-RHS invert test ran 17 % below MILC on four nodes**, against agreement within 2 % at
every other point and leg, warm and with about 1 % spread. One run cannot say whether it repeats,
so `performance.md` states it as an observation without a cause; the MILC row at that point is
inside its predicted interval.

The probe's QUDA legs give the QUDA stack its first test-executable validation, host-verified on
one GPU, with true residual and rank order checked on the multi-rank points. Its consistency leg
gives `ks_spectrum_hisq` a cross-geometry check: plaquettes within 1.4e-15 relative and pion
correlators within 2.2e-19 of the correlator scale across the four points, close but not
bit-identical as Horizon's were.

**Reconciliation.** `machines/deltaai/performance.md`: "No probe rows exist yet … has not been run
on DeltaAI" *deleted*; "Locating a drop. Once probe rows exist …" and "How tight the reference is"
*amended*; the two campaign-row bullets *confirmed*. `quda-cuda12-milc-cg-mrhs-tile3-2026q4`: scope
limit "No QUDA test executable was run on this build …" *deleted*, replaced by the
host-verification limit; "Validated on two- and three-node layouts only; no single-GPU or
single-node point" *deleted*; the notes' "No QUDA test executable ran on this build, so nothing was
host-verified" *amended*; `gdr_confirmed_by` and `resource_path` *amended*; the tile, QIO,
binary-reduction and eigensolver limits *confirmed*.
`milc-cuda12-quda-mrhs-tile3-ks-spectrum-2026q4`: scope limit "Each was validated by production runs
only, with no cross-geometry consistency check" *amended* (`ks_spectrum_hisq` now has one, the
GB-baryon target still none); the notes' "There was no cross-geometry consistency check" *amended*;
the LDFLAGS, baryon-fix and exercised-paths limits *confirmed*. The entry above found
`ghx4-interactive` recorded only on one-node stacks; both production stacks now record it for probe
points of at most two nodes, within `MaxNodes=2`: *confirmed*.
`software/milc/probes/staggered-cg-throughput.md`: untouched; its reading rules held and it names no
machine's results.

## 2026-10-12 — Horizon: Nsight Systems needs XALT unloaded

The Horizon notes recorded `nsys profile` as failing on every gpu-gb200 target with
`Failed to probe the process (sync)`, cause unknown, with Yama `ptrace_scope` as the leading
guess. A working `nsys` invocation on the same machine differed from the failing ones in two
ways: CPU sampling and context-switch tracing were off, and the `xalt` module was unloaded.

Two operator-submitted single-node probes then separated them. Each ran `nsys profile -t cuda`
on `sleep 3` with a defaults control at both ends of the job. **The first varied the sampling
options**: every combination of `--sample=none` and `--cpuctxsw=none`, and a four-rank `ibrun`
leg with both off. All six legs failed identically, so sampling is not the cause. **The second
varied the environment** with nsys defaults: `env -u LD_PRELOAD` passed, `module unload xalt`
passed, and a four-rank `ibrun` leg with `-t cuda,nvtx,osrt,mpi --mpi-impl=openmpi` and default
sampling passed after the unload. Both controls failed. A `TMPDIR=/tmp` leg was no test, since
the job's `TMPDIR` was already `/tmp`. The compute node recorded `ptrace_scope` 2 and the
64K-page kernel, unchanged between failing and passing legs. A four-rank MILC `ks_spectrum_hisq`
run with QUDA under `ibrun` was then captured with the full trace set and process-tree sampling
after `module unload xalt`: four reports, no orphaned `.qdstrm`, and correlators identical to an
untraced run apart from their date headers. Why `libxalt_init.so` breaks nsys's launch probe was
not investigated.

Filed in user mode as an inbox proposal, then promoted in developer mode the same session; the
proposal is removed.

**Reconciliation.** `machines/horizon/notes.md`: the section "Nsight Systems does not run on the
GB compute nodes" *replaced* by "Nsight Systems needs XALT unloaded on the GB compute nodes". Its
error text, the `sleep 3` and `ibrun` failure scope, and "`nsys status -e` does not predict the
failure" *confirmed*; "the cause is unknown" and the `ptrace_scope` inference *deleted*; the
pre-booking `sleep 3` check *deleted*, superseded by unloading XALT and validating the artifact.
"Inside an agent sandbox, unload `xalt` before linking … A batch job is unaffected, so keep XALT
loaded there" *amended* with the Nsight Systems exception; its link-wrapper mechanism *confirmed*.
The leaf's summary gains the topic, so `machines/INDEX.md` regenerates. Searched for every other
statement about `nsys` launching, `xalt`, `LD_PRELOAD` and `ptrace_scope` outside `DEVLOG.md`:
`conventions/profile-capture.md` "Validate the artifact, never the status" *confirmed*, unchanged;
`machines/perlmutter/gpu-aware-mpi-device-context.md`'s `LD_PRELOAD` use is a different object,
a preloaded constructor on Perlmutter, untouched. No test or link names the old heading.

## 2026-10-12 — Profile analysis: per-call collective arrival, and NVHPC outlined names

A four-rank MILC/QUDA Nsight Systems capture on Horizon (performance mode) was analysed for a
contraction phase in which every rank spent most of its time inside a per-call all-reduce. The
extractor's cross-rank totals ranked the rank that waited longest as the problem. Matching the
6,912-byte all-reduce across the four per-rank databases on a UTC clock (session start plus
session-relative time) showed the opposite: that rank was least often late, the late rank moved
among all four, and time inside the collective equalled the wait for the last arriver within
10 ms per rank over 246 calls. The match held a median end-time spread of about 5 µs. Matching by
index across all message sizes failed, because one rank's trace held one fewer 32-byte
all-reduce in each window; a count check refused it. The inferred phases also misaligned
across ranks at an equal `k`, so windows were taken from the first and last launch of the
contraction kernel per rank. Host sampling's top symbol, `__nv_local_F1L186_5`, resolved to the
parallel loop at line 186 of `local()` in MILC's `generic_ks/spin_taste_ops.c`; a second symbol
confirmed the naming (`copy_v_from_ksp`, defined at line 359, region `L363`). The matching was
done by two working-directory scripts, tested on synthetic databases with planted answers and
negative cases (clock skew, a missing call).

**Reconciliation.** `conventions/profile-metrics.md`: "Where the refusal is a near miss on
segmentation … forcing a common `k` recovers the per-phase view" *confirmed* and qualified by
the new paragraph that a common `k` does not make the boundaries common; "One rank's profile is
one rank's view" and "Imbalance is a cross-rank quantity" *confirmed*, extended by the per-call
arrival paragraphs; the host-sample rules (count not time, leaf frame only, summed over threads)
*confirmed*, extended by the outlined-name paragraph. `playbooks/analyze-profile.md` step 3 ("run
`cross-rank` before attributing any wait") *confirmed*, unchanged: per-call arrival refines the
cross-rank view and does not replace it. `software/quda/profiling.md`, "An interface timer's
categories are host time": its statement that a rank reaching the sum first records its wait as
`compute` *confirmed*, unchanged. No other statement about cross-rank matching, collective
waits or outlined-region names was found. ROADMAP watch item added for a per-call arrival
subcommand (one use).

## 2026-10-12 — Agent sandbox: a hidden background process looks ended

In the same session a drill-down analysis was started in the background on a login node. A
later command's `ps` showed no such process, the log (written only at exit) was empty, and part
of the outputs existed, so the run was reported as stopped and a resumed copy was started over
the same output directory. The original was still running; its newest output, written after the
supposed stop, exposed it, and the copy was stopped before it wrote anything. The harness
sandboxes each command separately, and the evidence is consistent with a separate process
namespace per command; that mechanism was not checked further.

**Reconciliation.** `conventions/agent-sandbox.md`: the opening rule ("a sandbox restriction
imitates a fault in something else") *confirmed*; the new section added before "A host allowlist
does not follow redirects"; `observed` advanced. `conventions/running.md`, "Do not decide a job
has ended from a scheduler query" and "A watch must die with the job it watches" *confirmed*,
unchanged; the new section points to the first rather than restating it.

## 2026-10-12 — ROADMAP X.18: the dry-run harness cannot exercise a passing branch

Three diagnostic and analysis scripts written in one Horizon session scored legs on artifacts
(profiler reports, JSON outputs, per-rank CSVs). Under the shipped dry-run harness every stub
produced nothing, so only each script's failing branch ran, and private harnesses with fake
programs were written to exercise the passing branch and the reading block. Two of them ran the
real profiler on the login node: once because `module load` put the real `nsys` ahead of the
fake on `PATH`, once because TACC's `BASH_ENV` (`/etc/tacc/tacc_functions`) redefined `module`
in the child shell over an exported fake. One of those private tests also caught a real defect:
an analysis window that ended at the last kernel lost the collective that follows it.

**Reconciliation.** `conventions/batch-scripts.md` step 9, "Make sure the stubs win" and "Do not
substitute a private harness" *confirmed*, unchanged: X.18 asks the shipped harness to cover the
passing branch so that a private one is not needed. ROADMAP X.17 (a launch that escaped the
stubs) *confirmed*, unchanged; X.18 is a different gap.

## 2026-10-18 — Horizon: concurrent ibrun launches, lost nodes, node-local /tmp; ks_spectrum correlator writes and solver early exits

From one Horizon spectroscopy campaign, 2026-10-13 to 2026-10-16 (operator-submitted jobs,
records in the working directory). Bundled jobs ran several `ks_spectrum` runs side by side,
one `ibrun` per node subset. The first such job misplaced every other launch off the batch node;
a placement trial with an unpinned control traced it to PRRTE giving `srun` no node list for an
all-remote subset, and pinning the `prted` step with `plm_slurm_args --nodelist` through
`MY_MPIRUN_OPTIONS` placed 36 of 36 launches against 6 of 6 misplaced. Production jobs of up to
four subsets then ran correctly. Three jobs were cancelled by node failures, two of them with
`ibrun` returning 0 for runs killed mid-contraction. A half-day slowdown sat in `ks_spectrum`'s
correlator printing; the source shows rank 0 reopening the FNAL destination once per pair, and
staging the destinations on node-local `/tmp` (a local xfs disk on two boards) removed it with
correlators byte-identical apart from `date:` lines. Two configurations finished normally with
one solve stopped by QUDA's residual-increase cap. Also: the performance-reference test fixture's
campaign-row id named a working campaign and is renamed `campaign-fixture-rhs3`.

**Reconciliation.** `machines/horizon/notes.md`, "Launch MPI deliberately": "Concurrent
multi-node launches have not been tried, so never background an `ibrun` while later legs
launch" *amended* — concurrent launches are now described for disjoint subsets, and the
prohibition kept for a launch over the whole node list; the statement that `ibrun` clears
`PRTE_MCA_plm_slurm_args` *confirmed* (read again 2026-10-13), and the new paragraph names
`MY_MPIRUN_OPTIONS` as the route that remains; "A subset launch is always unbound" *confirmed*,
and the new paragraph points to it rather than restating it; the host-memory-per-step rule
*confirmed*, now stated to apply per subset. "Choose storage by workload": "Node-local `/tmp`
is cleared when the job ends" *confirmed* and extended. `machines/horizon/machine.yaml`
`sizing.local_storage_gib` (docs, per documented node) *confirmed*, unchanged; the live figure
went into the early-access table beside it. `machines/vista/notes.md`, "never background an
`ibrun`" *confirmed*, unchanged: it concerns a launch sharing nodes with a running one, which the
Horizon finding does not test, and no concurrent `ibrun` has run on Vista.
`conventions/running.md`, "No single layer decides the result" *confirmed*, unchanged; the
Horizon section points to it for the launcher-exit case. `software/milc/applications/ks-spectrum.md`:
"external FNAL … writers open their destinations in append mode" and the open-failure fallback
*confirmed*; the per-pair reopen paragraph added after them; "Completion checks", "all required
solves report convergence" *confirmed*, and the early-exit paragraph says why a normal exit does
not establish it. `software/quda/solvers/staggered-cg.md`'s L2-breakdown account covers the
heavy-quark path only and is *confirmed*, unchanged; no other statement about
`max_res_increase` was found.

## 2026-10-19 — Change-proposal harness: check the clone it belongs to

Twice in one developer session (2026-10-11), `tools/run-change-proposal` run from a scratch
clone's own `tools/` reported on the live handbook named by `$LQCD_HANDBOOK`: `diff 0 changed
file(s)`, an unchanged dev-docs byte count, every step `[ok ]`. With `LQCD_HANDBOOK=<clone>` the
same harness saw the nine changed files. `tools/propose-change.py` defaulted `--root` to the
environment variable, and every step, the validator included, ran in that root. 1.2.0 takes the
default from its own location, as `tools/validate-knowledge.py` already did, and prints a note
when `$LQCD_HANDBOOK` names a different clone. Four tests in `tests/test_propose_change.py`; the
first fails on 1.1.0, which has no `resolve_root` and whose default was the variable. Source:
the operator's campaign-project staging notes.

**Reconciliation.** `modes/developer.md` ("Run `tools/run-change-proposal` before every commit")
and `CONTRIBUTING.md` step 7 name the harness without saying which tree it checks: *confirmed*,
unchanged. `ARCHITECTURE.md` §decisions-operation, "`propose-change.py` reads untracked files
directly": *confirmed*, unchanged. `tools/run-change-proposal` passes arguments through and
names no root: *confirmed*, unchanged. No other statement about the harness's root was found.

## 2026-10-19 — MILC UML: an even-pure source makes the odd polish free

While settling a paper's source-type convention, the question was what a parity-pure point
source saves on each MILC inverter, and whether the cheap odd reconstruction should count as
a solve. Read from `mat_invert_uml_field` at `551dc479` (unchanged since `a5f8f9fa`): the
rebuilt odd residual is `-Dslash_oe r_e / (2 mass)` for any source, so for an even-pure
source the polish inherits the even solve's relative tolerance and converges at entry, while
any odd support makes it a real solve by a factor of order `|Dslash| / (2 mass)`. Observed
across every UML solve of the 2026 benchmark series on the 144³×288 ensemble — 2 819 solves,
three configurations, eleven masses, 27 to 288 nodes, deflated and not — the odd line read
`iters = 0` or `1` with `final_rsq` at or below the even one; the polish was undeflated, the
runs predating `d17e9559`. `inv_type CG` does not share the saving: its odd solve starts from
the guess against the same nonzero right-hand side. The deflation consequence from
`d17e9559` — an odd-space build for a one-iteration solve — is inferred from the call site
and the deflated-CG leaf, not observed. Source: the operator's screened benchmark records.
The iteration-count class was admitted by the operator's decision at import.

**Reconciliation.** `software/milc/internals/staggered-inverter-types.md`: the `UML` table row
and the "Choosing with source parity" bullet *confirmed* and extended in place; the
timer-line section's "a second call reporting zero iterations is the documented zero-source
shortcut" *amended* — for `UML` the odd right-hand side is nonzero and the zero is the
polish converging; the same section's "`inv_type CG` emits two lines" *amended* to name
`UML` too; the `CGZ` zero-source shortcut and the `MG` full-system statements *confirmed*,
unchanged. `software/quda/solvers/staggered-solver-selection.md`, the per-propagator counting
paragraph: *amended* to name `UML`. `software/quda/solvers/staggered-deflated-cg.md`, "the
first odd-parity solve makes QUDA reconstruct the odd space": *confirmed*, unchanged, and now
cited. `software/quda/solvers/staggered-multigrid.md`, "the parity field is a dummy for this
path": *confirmed*, unchanged. `software/quda/solvers/staggered-cg.md`, "a zero-norm source is
handled as a trivial solution": *confirmed*, unchanged. `software/milc/internals/quark-source-types.md`,
the `point` parity row: *confirmed*, unchanged. `conventions/measurement.md` says nothing about
source parity: *confirmed*. No other statement about the UML polish was found.

## 2026-10-19 — Staggered-CG probe tool: a dispatcher-selected entry point

On DeltaAI login nodes `python3` is `/usr/bin/python3` 3.6 (observed 2026-10-11 and again
2026-10-19), and `tools/milc-quda-cg-probe.py`, invoked as the probe leaf said, failed at import
with `SyntaxError: future feature annotations is not defined`. `/usr/bin/python3.11` ran it. The
tool is stdlib-only, so nothing machine-specific is wrong: its documented entry point bypassed
`tools/select-python`, which exists for exactly this case. `tools/run-milc-quda-cg-probe` now
wraps it like `tools/run-extract-milc-timings`, the leaf's "Running it" steps call the wrapper,
and `tests/test_milc_quda_cg_probe.py` runs `describe` through it; that test fails without the
wrapper. No DeltaAI machine note: an old system `python3` is the dispatcher's premise, not a
machine fact a session must act on. Source: the operator's campaign-project staging notes.

**Reconciliation.** `software/milc/probes/staggered-cg-throughput.md`: "`tools/milc-quda-cg-probe.py`
is the one home of its parameters" *confirmed*, unchanged (it names the parameter home, not an
invocation); "Running it" steps 1 and 3 *amended* to the wrapper. The tool's docstring lists
subcommands without an invocation path: *confirmed*, unchanged. `machines/deltaai/notes.md` says
nothing about Python: *confirmed*, unchanged. No other statement invoking the probe tool was
found. Not changed here: `playbooks/analyze-profile.md` invokes `tools/gpu-profile-summary.py`
directly and that tool has no wrapper; it was not observed failing.

## 2026-10-19 — Production: restart a monitoring helper after editing it

A campaign's auto-submitter, a bash script run in the background on a login node, was started
four minutes before its last edit and ran for eleven days. The edited file checked a stop file
every cycle and slept with `sleep & wait` so a signal acted at once. The running process
submitted for three days after the stop file appeared, though the file was visible from its
node, and a SIGTERM took effect only when the next cycle's sleep ended. Cause, by experiment
(bash 4.4.23, 2026-10-19): a loop started from a script kept printing its original text after
the file was rewritten, ignored the stop check the rewrite introduced, and stopped on the
original one; a TERM trap ran 4 s after the signal behind a foreground `sleep 4` and at once
behind `sleep 4 & wait $!`. The second half is documented in the bash manual's "Signals"
section. Source: the operator's campaign records; the pre-edit script was not kept, so which
features it lacked is inferred from behaviour.

Admitted although the bash `RANDOM` note was not (`ROADMAP.md` §settled): that one restated a
consequence the `ks_spectrum` guide already carried, while this changes what an operator does
with a campaign helper, and its failure disabled the campaign's stop mechanism without a trace.

**Reconciliation.** `modes/production.md`, "Monitor, reconcile, and retry" step 1: "ensure
background helpers terminate when their job or monitoring task ends" *confirmed*, extended in
place. Step 9's escalation list and the permissions section's "Do not cancel a running job"
*confirmed*, unchanged: stopping a helper cancels nothing. `conventions/repeated-work.md`
("an unexercised tool is worse than the hand pass") concerns trusting a new tool, not a running
one: *confirmed*, unchanged. `conventions/running.md` and `conventions/campaign-records.md` say
nothing about helper processes: *confirmed*, unchanged. No other statement about long-running
helpers was found.

## 2026-10-21 — QUDA MILC reconstruct: the variables never reach the fat links

A reconstruct control in a one-node HISQ CG run left two tunecaches whose staggered dslash keys
carry `QudaReconstructType_s18` for the fat links under both settings, with the long links at
`s13`/`s9` in one and `s18` in the other. Read at QUDA `00c7ef33` (the leaf's observed commit)
and at `b6998853`: `lib/milc_interface.cpp` sets the fat-link field's outer, sloppy and
preconditioner reconstruct to `QUDA_RECONSTRUCT_NO` (L981-L983) and calls `getReconstruct` for the
long-link field (L998) and the HISQ force gauge parameter (L364) only.
`software/quda/internals/milc-gauge-reconstruct.md` said the variables decide how every fat and
long field is stored, and its KD section derived a reconstruct-dependent gauge copy from that
premise. `lib/multigrid.cpp` (L464-L468) hands the KD build the smoother's short-link field, which
for HISQ is the fat-link field, so the reconstruct half of `need_new_U`'s test always passes there
and precision alone decides the copy. The two caches also bounded what a reconstruct change
re-keys: 104 entries shared; the differing entries are the staggered dslash, gauge copy and ghost
extraction kernels and memory operations keyed by size, while link fattening kept its keys.
Source: QUDA at both commits; the operator's campaign records for the caches.

**Reconciliation.** `milc-gauge-reconstruct.md`: summary and opening paragraph *amended* to long
links only; facts 1-4 *confirmed*, unchanged (`getReconstruct` is identical at both commits);
"the stored size of every gauge field differs" *amended* to the long-link fields; "new tune keys
for exactly the gauge-touching kernels" *amended* to the observed set; the KD section *rewritten*
(the copy exists, is paid on every full update, and is decided by precision, not reconstruct);
"What to do" and its `13`/`9` recommendation *confirmed*, unchanged. `staggered-memory.md`'s KD
rebuild inventory, "copy ... whenever the run's reconstruct is not `18`", *amended*.
`autotuning.md`'s reconstruct paragraph, "exactly the gauge-touching kernels", *amended*.
`runtime-environment.md`'s reconstruct row states the defaults and inheritance only: *confirmed*,
unchanged. `tools/quda-staggered-memory.py` carries no reconstruct term: *confirmed*, unchanged.
The DeltaAI and Vista stack notes that export the pair: *confirmed*, unchanged. No other statement
about the reconstruct variables or the KD gauge copy was found.

## 2026-10-21 — A matched `13`/`9` against `18`/`18` comparison, and link tuning inside `FLTIME`

One Perlmutter `gpu-a100-40` node, four ranks, QUDA `b6998853` and MILC `6b9b8a06`, ran plain
mixed-precision CG (`inv_type UML`, point source) on a 64³×96 HISQ ensemble near physical light
mass with a reconstruct control: the same input at `13`/`9` and with both variables unset, each
leg warm on its own tunecache, the pair verified from each leg's environment dump and from the
dslash keys. Medians of solves 2-6: 54.80 s at `13`/`9`, 63.70 s at `18`/`18`, ratio 1.162; 3.45
against 3.99 ms per iteration; device high-water 24 239 against 24 959 MiB per rank. Even-solve
counts 15953/15593/15886 against 15876/15929/15958; an earlier `18`/`18` run of the same even
system through `inv_type CG` gave 15915/15903/15958. The job's two cold invocations each logged
58 tuning events inside the fermion-link phase, with `FLTIME` 199.2 and 208.8 s, against 4.9-5.1 s
and none in twelve warm invocations. The study had projected from a cold 202 s `FLTIME` and
overshot the job's walltime by 57 %. Source: the operator's campaign records.

**Reconciliation.** `milc-gauge-reconstruct.md`: "nobody has measured `18`/`18` against `13`/`9`
on a matched pair on any machine in this catalogue" *amended*, one comparison now exists; "not a
measured optimum" *amended* to "measured once", the scope limits stated; "treat a departure as
invalidating every memory and timing figure recorded here" *confirmed*, unchanged.
`autotuning.md`: "The cost lands as wall clock" and "What earns this its own rule" *confirmed*,
extended by one paragraph on phase timers. `conventions/measurement.md`, "Excluding the first
sample is necessary and not sufficient", governs samples, not phase timers: *confirmed*,
unchanged. `software/milc/timing.md`'s `FLTIME` row: *confirmed*, unchanged. `ARCHITECTURE.md`
§tolerances ("iteration counts: tight relative, near-deterministic for a fixed problem") and
`modes/benchmarking.md` step 8: *confirmed*; 0.25 % at fixed settings is tight, and a reconstruct
change is not a fixed problem.

**Not admitted:** the same run's propagator agreement between the `UML` and `CG` paths, 2e-6 of
the correlator maximum against an expected 1e-8. One comparison, and the conditioning argument
for it is inferred rather than shown.

## 2026-10-21 — Five-level staggered MG in the decomposition and memory tools

A planned campaign on a lattice larger than any in the fitted corpus needs a coarsest grid that
two aggregations of legal size cannot always deliver, and the operator asked that both four- and
five-level hierarchies be screened. `tools/quda_staggered_geometry.py`, `tools/quda-staggered-decomposition.py`
and `tools/quda-staggered-memory.py` accepted `--levels 2|3|4` only. The geometry engine now
builds its aggregation steps from a list (`aggregation_steps`, `coarse_colours`) and accepts a
third aggregation (`block3`) with MILC `nvec 3` as the third coarse colour and `nvec 4` as the
coarsest-deflation count — the roles the MILC keys already have at that level count. Every
per-step source predicate, the compiled-colour list, the MMA coarse-gauge-colour rule and the MMA
pair rule reach the third aggregation; the corpus screens stay declined at any level count but
four; the numbered aliases are `V4_global`/`nu4` at five levels and the four-level ones do not
appear. The memory model adds phase E, the level-4 build, mirroring phase C one level down, with
phase C holding the level-3 near-null set instead of the eigenspace; it is reported as an
unvalidated structural extrapolation with the same loud warning as two and three levels, and
post-setup phase D is not inventoried above four levels. No four-level value changed: the pinned
0.04 and 0.06 fm examples reproduce to the published digits, and a four-level request with
`--block3` or `--nvec4` is refused. `tests/test_five_level_hierarchy.py` (17 tests) fails on the
unchanged tools in every case and passes on the change.

**Reconciliation.** Every statement naming the level-count-dependent keys was listed and
amended to carry the five-level case in the same sentence, the form §role-not-index requires:
`staggered-multigrid.md` (the crosswalk paragraph on which keys are compiled colours, the
level-naming aliases, the build-requirements sentence, the MMA pair paragraph, the tool
invocation); `staggered-memory.md` (the tier bullet, the phase-structure sentence, the phase
table, the "flat in the deflation count" paragraph, the unvalidated-controls paragraph);
`calibration.md` (the invalidation bullet); `tuning.md` ("which count is coarsest-defining");
`hierarchy-and-setup.md` (the coarsest-level index sentence and the `nvec` key sentence);
`coarse-deflation.md` (the bare-count sentence and the refit sentence); `diagnostics.md` (the
`MG level <C>` prefix and the requested-count sentence). `ARCHITECTURE.md` §5.4 names four and
three levels as examples of the rule, not as the supported set: *confirmed*, unchanged. The
depth rule in `tuning.md` (a level appended below an adequate coarsest grid buys per-iteration
cost only) is unchanged by the tool support and is what a five-level candidate is screened
against. `ROADMAP.md` 5.6 records the owed validation.

## 2026-10-21 — Horizon: the cmake module is still unusable, and the system cmake moved

A QUDA build job on Horizon pinned the system cmake to 3.30.5, the
version the 2026q3 and 2026q4 Horizon QUDA stacks record, and failed its preflight in 16 s: the
compute node's `/usr/bin/cmake` was 3.31.8 (`cmake-3.31.8-1.el10`), as was the login node's.
The same session found that `module reset` puts `cmake/4.4.0` in the loaded set by default, and
that the module's `bin/cmake` is still mode `-rw-r--r--`, so `cmake` resolves to the system
binary. The rebuilt job passed after the guard was moved to 3.31.8, and the build validated as
`quda-cuda13-mg-staggered-2026q4`.

**Reconciliation.** Statements about Horizon's cmake: `machines/horizon/notes.md` "The
`cmake/4.4.0` module was unusable" — *amended* to the present tense, with the reset default, the
version move and the instruction to record rather than pin. The `cmake: 3.30.5` rows of
`quda-cuda13-milc-cg-2026q3` and `quda-cuda13-milc-cg-mrhs-tile3-2026q4` record what those
builds ran, as does the 2026q3 notes' sentence that `/usr/bin/cmake` 3.30.5 built that stack —
*confirmed*, unchanged. `quda-cuda13-mg-staggered-2026q4` records 3.31.8 —
*confirmed*. `playbooks/build-lqcd-stack.md` names no Horizon cmake version — *confirmed*.

## 2026-10-21 — MILC run-path tag: NVHPC writes `DT_RUNPATH`, and the leaf's summary overclaimed

The `ks_spectrum_hisq` of `milc-cuda13-quda-ks-spectrum-mg-2026q4`, linked through Open MPI
5.0.11's `mpicc` over NVHPC 26.9, carries `RUNPATH`, not the `DT_RPATH` that
`software/milc/quda-linkage.md` stated in its summary and opening paragraph without a toolchain
scope. A controlled link of a one-line OpenMP program on the Horizon login node gave `RUNPATH`
both with a bare `-Wl,-rpath` and with `-Wl,--disable-new-dtags` added, and `mpicc -dryrun`
showed the NVHPC driver passing `--enable-new-dtags` itself. Two records already showed the
same: Vista's NVHPC 26.1 MILC stacks and Aurora's oneAPI QUDA stack.

**Reconciliation.** Statements about the tag in `quda-linkage.md`: the summary and the opening
paragraph — *amended* to name the toolchain as the deciding factor. The Mechanism paragraph's
"confirm the tag rather than assuming either behaviour" — *confirmed*, and the observed-tag table
and the NVHPC driver finding added after it. "precedes `QUDA_HOME/lib` in `DT_RPATH`" —
*amended* to "the run path, whichever tag carries it". "no environment escape, because the tag is
`RPATH`" — *amended* to apply where the tag is `RPATH`. Consequence 1 (two builds, two
executables) — *amended* to its `DT_RPATH` scope with the `DT_RUNPATH` counterpart. Consequence 2
— *amended* with the pre-launch `ldd` check. Consequence 3 ("expect exactly one of `RPATH` or
`RUNPATH`") — *confirmed*. The `RPATH` sample under "Confirm it rather than deriving it" —
*confirmed*, unchanged, as a Cray example. The Scope paragraph — *amended* to name the controlled
link and the Horizon observation. Elsewhere: the Perlmutter MG and DeltaAI MILC notes state
`DT_RPATH` for their Cray-wrapper builds — *confirmed*. The Vista MILC notes and the Aurora QUDA
notes state `RUNPATH` — *confirmed*. `software/milc/build.md` and
`software/quda/interface-layers.md` only link the leaf — *confirmed*.

## 2026-10-21 — MILC OpenMP runtime: NVHPC links `libnvomp`

`software/milc/build.md` required `readelf -d` to list exactly one of `libgomp`, `libiomp5` or
`libomp` after linking. The Horizon `ks_spectrum_hisq` of
`milc-cuda13-quda-ks-spectrum-mg-2026q4`, linked with `LDFLAGS=-g -fopenmp -lcuda -lnvidia-ml`
through NVHPC 26.9's `mpicc`, lists `libnvomp.so` and none of the three, and a controlled
`-fopenmp` link of a one-line program there did the same. A literal check therefore reported zero
runtimes for a correct build.

**Reconciliation.** Statements about the OpenMP runtime in `build.md`: the per-compiler list
("name the runtime of the compiler actually behind the wrapper") — *amended* with NVHPC; the
one-runtime check — *amended* to include `libnvomp`. The `OMP=true`/`COMPILER=gnu` `-lgomp`
append and the DeltaAI Cray observation — *confirmed*, unchanged; the Horizon build overrides
`LDFLAGS` on the command line, so the append never reached its link. The Aurora two-runtime
notes and the DeltaAI `openmp_runtime: libgomp.so.1` row — *confirmed*. Whether `-lgomp` beside
NVHPC's `-fopenmp` would link a second runtime was not tested, and the leaf does not claim it.

## 2026-10-22 — `sacct --state` moves the default time window

Before a submission, a session listed live jobs with
`sacct --local -X -P -s PENDING,RUNNING -S <a past date>` and received a header with no rows while
eight jobs were pending. The query ran bare, so this was not the sandbox. sacct(1), DEFAULT TIME
WINDOW (Slurm 25.11.8): with `--state` and no `--endtime`, the end time defaults to the start
time, so a past start time asks which jobs were in that state at that instant. Reproduced on
25.11.8, each form bare: `-s PENDING` alone listed the pending jobs; adding `-S <past>` returned
the header only, with or without `--local`; adding `-E now` as well listed every job of the window,
completed ones included, since each had been pending at some point in it. A comment on
`accounting_command` in `conventions/scheduler-surfaces.yaml` now says so, with the man page as a
source.

**Reconciliation.** Statements about the accounting query and live-job listings:
`scheduler-surfaces.yaml` `query_command`, `accounting_command`, `accounting_job_option` and
`accounting_format_option` — *confirmed*. `agent-sandbox.md`: the invocation-shape table —
*confirmed*, since it governs the shape of a query and this is its semantics; "the dangerous shape
is the one that half-works" and its data-row check — *confirmed*, with the note that a header-only
answer here is a correct answer to the question asked, so that check cannot catch it, which is why
the rule sits on the surface; "select your own jobs with `--me`" — *confirmed*. `running.md`'s "a
single empty result is never evidence of termination" — *confirmed*; this is its sibling for a
live-job listing. `batch-scripts.md`'s teardown accounting record and its re-query once the job
has left the queue — *confirmed*; both query by job id, the form the new comment names.

## 2026-10-22 — Two more faces of a sandbox that fails to start

In one session the sandbox failed before running the command five times, with two messages the
leaf did not record: that it could not find the source path of a tooling file it was to bind (an
absent `.mcp.json`), and that it could not create a `.claude` entry, permission denied. Each time
the command had not run, and the identical command re-run succeeded. `conventions/agent-sandbox.md`'s
bullet on the sandbox failing to start now records both, the re-run, and that nothing the command
would have written exists afterwards.

**Reconciliation.** In `agent-sandbox.md`: the bullet "The sandbox itself can fail to start" —
*amended* as above, its earlier observation (the change to a scratch directory) kept; "retry bare
before concluding anything" — *confirmed*; the placeholder section's other bullets — *confirmed*.
`ARCHITECTURE.md` §freshness-model rule 3a, which declares `.mcp.json` and `.claude/*` as tooling
paths — *confirmed*; both messages name those paths.

## 2026-10-23 — Facts from a maintained fork are admissible, labelled

A campaign building HadronsMILC's LMI workflow needs Grid and Hadrons from the `milc-qcd`
forks: GridMilc, HISQ smearing and the fixes the workflow depends on exist only there, and
HadronsMILC pins its releases to fork commits. The operator decided that fork-only facts are
admissible, provided every claim says whether it holds upstream. `ARCHITECTURE.md` §1.3
records the decision, §version-lifetimes the labelling rule, and `project.yaml` gains an
optional `forks:` list so a fork branch in `observed_on` resolves to a repository.

**Reconciliation.** Statements about unmerged or non-default code: §version-lifetimes "every
commit reference records its branch context" and `forked_from_default` — *confirmed*, and
used as the mechanism; §1.2 "Branch policy: there is none" — *confirmed*; the
[§deferred-decisions](ROADMAP.md#deferred-decisions) row declining split-grid deflation
knowledge for `software/quda/solvers/` — *confirmed and unaffected*: that work is a feature
branch awaiting merge, which the new row leaves under the general caution, not a maintained
fork that is a production code line.

## 2026-10-23 — `software/grid/`: project record, build guide, two profiles

First Grid knowledge, from a campaign that built the milc-qcd fork at the HadronsMILC 0.3.0
pin for a CUDA stack and, for comparison, a CPU stack, and validated both. Added
`project.yaml` (upstream `paboyle/Grid` with the `milc-qcd` fork under `forks:`, dependencies,
and the meaning of each configure option that matters), `README.md` (the two code lines and
what the fork adds), `build.md` (bootstrap, configure traps, build and install targets, the
test programs that do not compile, the out-of-tree `Version.h` stamp, and why `make -n` is
unsafe in an automake tree), and `build-profiles.yaml` (`cuda-hadrons-staggered`,
`cpu-gen16-reference`). Every claim carries an upstream-and-fork or fork-only label, checked
against upstream `develop` 3232b438f. Runtime flags, solvers, HISQ smearing and test-suite
behaviour follow in a later change; validated combinations go under `machines/`.

The source reading turned up configure defects worth a reader's attention:
`--enable-fermion-instantiations` disables instantiations whatever its value,
`--enable-setdevice` is a no-op, a missing GMP is not reported, and a CPU build without FFTW
cannot compile. All four are present upstream as well as on the fork.

**Reconciliation.** No existing leaf, stack or convention makes a statement about the Grid
library; every other occurrence of "grid" in the tree means a rank or lattice grid —
*none to reconcile*. `playbooks/build-lqcd-stack.md`'s rule that the complete test suite is
built by default — *confirmed*, and `build.md` and both profiles defer to it.

## 2026-10-23 — `software/grid/`: runtime, staggered solvers, HISQ smearing, validation

Second Grid change, from the same campaign's source reading and its validation runs on one
GPU node: 1 and 4 GPUs, three decompositions, and a CPU build of the same commits. Added
`runtime-environment.md` (flag parsing, GPU binding, the node communicator and rank remapping,
accelerator-aware halos and the MPI thread level, the device-memory budget, the two
local-extent rules, and start-up order), `solvers/staggered.md` (the two link-import paths,
the even-odd operator, CG and mixed-precision CG stopping rules, and Lanczos), `hisq-smearing.md`
(the fork's HISQ chain, the per-entry stencil copies that make it slow on GPUs, and the
one-header fix), and `validation.md` (a first-run test set, failures that are test defects, the
checkerboard fix the HadronsMILC 0.3.0 pin lacks, and how to prove a header override). HadronsMILC
module conventions stay for the HadronsMILC change.

Two findings carry run evidence beyond the source: a Lanczos whose Chebyshev lower bound sits
below the Nstop-th eigenvalue stalls and then runs on NaN instead of failing, and an 8⁴ lattice
on four ranks along one dimension aborts at red-black grid construction. Both are stated with
their mechanisms. The operator cleared measured build and validation figures and an anonymized
report of the smearing speed-up for publication.

**Reconciliation.** Within `software/grid/`: `build.md`'s `--enable-setdevice` and `make -n`
statements — *confirmed* and cross-referenced from the new leaves; `project.yaml`'s
`--enable-shm`, `--enable-unified` and `--enable-accelerator-aware-mpi` meanings — *confirmed*.
Elsewhere: `conventions/batch-scripts.md`'s binding rules (bind CPUs per rank; for QUDA, do not
restrict device visibility) — *confirmed and not in conflict*: Grid always selects the first
visible device, so for Grid the per-rank `CUDA_VISIBLE_DEVICES` restriction is required, which
that leaf already says is an application-specific decision.

## 2026-10-23 — `software/hadrons/`, `software/hadronsmilc/`, `software/pyfm/`; LMI application guide

Third change from the same campaign: Hadrons (milc-qcd fork, under `forks:`), HadronsMILC and
pyfm, at the HadronsMILC 0.3.0 release set, built for CUDA and as a CPU reference, run through
HadronsMILC's own test suite on both, and through a pyfm-generated LMI input on 1 and 4 GPUs.
Added project records for all three; Hadrons `README.md`, `build.md` and a `hadronsmilc-base`
profile composing Grid's; HadronsMILC `README.md` (release pairing, the banner, and the 0.3.0
fixes that bear on older outputs), `build.md` (strict pins, header overlays and how to prove
them, the link step), `build-profiles.yaml` (`lmi-cuda`, `lmi-cpu-reference`), `validation.md`
(the test suite, its stale inputs, and the sib check whose expectation is wrong), and
`applications/lmi.md`.

The application guide records the conventions a reader most often gets wrong (MILC mass in
`mass`; mixed-precision CG's 1e-7 inner floor; two different "true residual" lines), the
double-precision Lanczos basis (about 101 TB for the 0.04 fm example, not 50 TB), the
Chebyshev-bound requirement, the decompositions a 64-byte GPU build allows, and how to compare
runs (contractions, not meson fields). The operator decided that the validated stack's use of
the gold linker is recorded without its unverified rationale.

**Reconciliation.** `software/grid/build.md` (z-Mobius kept for Hadrons, `Version.h` stamp,
overlay mechanism), `software/grid/runtime-environment.md` (local-extent rule) and
`software/grid/solvers/staggered.md` (`ImportGaugeSimple`, mixed-precision CG, Lanczos) —
*confirmed* and referenced rather than restated. No other leaf mentions Hadrons, HadronsMILC
or pyfm — *none to reconcile*.

## 2026-10-23 — Horizon: host memory settled, srun placement, CUDA-aware MPI, short-step accounting

From in-job checks during the Grid/Hadrons/HadronsMILC campaign on gpu-gb200 boards.
`numactl -H` inside a job resolves the open host-memory question: NUMA nodes 0 and 1 hold
979,732 MiB together — exactly `sinfo`'s configured figure — and each GPU's HBM is a CPU-less
NUMA node, which accounts for the rest of `free`. Also added: `srun` placement with a per-rank
wrapper, now `tools/horizon-gb200-bind.sh` (anonymized; its executable lines are the tested
wrapper's, unchanged); Open MPI 5.0.11's CUDA support showing only on compute nodes; and
`sacct` recording no memory for steps under two minutes. A claim that `ibrun` hangs multi-node
starts, from material the operator has not cleared, is left out.

**Reconciliation.** In `machines/horizon/notes.md`: "The guide's GB host memory is ambiguous …
remains unresolved" and "The scheduler's figures point to about 950 GiB … until `numactl -H`
inside a job settles where the rest lives" — *amended*: replaced by the measured layout, with
the `--mem=0` grant and submit-filter observations kept; "Do not budget host memory from
`free`" — *confirmed* and explained. "Inside a job the board looks like this" (GPUs 0-1 on
socket 0, NV6 between all pairs) — *confirmed* by `nvidia-smi topo -m`. The early-access table
(`debug` partitions, no `qlimits`, 2-day QOS limit) — *confirmed*; `sinfo` shows the partition
limit as infinite, which the QOS limit caps. `UCX_NET_DEVICES` set to all four HCAs by default —
*confirmed*; the wrapper narrows it to one per rank. "`ibrun`'s own rank placement is wrong" and
"A subset launch is always unbound" — *confirmed and unaffected*: the new paragraph is about
`srun`. `machine.yaml`'s host-memory comment — *amended* to point at the measurement.
`conventions/batch-scripts.md`'s binding rules — *confirmed*: the new tool states both halves
and the CPU arithmetic, as that leaf requires.

## 2026-10-23 — Horizon stacks: Grid, Hadrons and HadronsMILC for the LMI workflow

The three validated stacks behind the Grid, Hadrons and HadronsMILC knowledge, chained as the
profiles compose: Grid `cuda-hadrons-staggered`, Hadrons `hadronsmilc-base` on it, and
HadronsMILC `lmi-cuda` on that. The Hadrons stack exists because each composition names one
dependency stack; it is validated only through HadronsMILC, and says so. The Grid stack
records the milc-qcd fork at the HadronsMILC 0.3.0 pin, its hand-built dependencies, the
configure options, the cost of the library and test-program builds, and a one-board validation:
staggered operator, CG variants and multishift pass on 1 and 4 GPUs with identical results; the
failures are explained (`software/grid/validation.md`). The HadronsMILC stack adds two overlay
headers, links with gold, and records three validations: the overlay
headers in effect, HadronsMILC's own test suite (corrected inputs) agreeing with a CPU build of
the same commits, and a pyfm-generated `lmi` chain giving the same correlators and contractions
on one and four GPUs.

No stack's build record could be checked by `tools/check-stack-build-record.py`, which
has modes for CMake configure commands and Make variables but none for autotools configure
options; each says so in `scope_limits`, and none carries a performance reference. The Grid
stack's throughput figures are recorded in its notes as observations. An autotools mode for the
tool is the obvious follow-up.

**Reconciliation.** `software/grid/build-profiles.yaml`, `software/hadrons/build-profiles.yaml`
and `software/hadronsmilc/build-profiles.yaml` — *confirmed*: the stacks reference the profiles
they used, and the composition chain matches the profiles' `composes`. `machines/horizon/notes.md`
host-memory, `srun` placement and CUDA-aware MPI paragraphs — *confirmed*; the stacks' runtime
blocks use the same wrapper. The existing Horizon stacks (QUDA, MILC) — *unaffected*; the new
stacks record a newer driver (610.57.04) than those (595.71.05).

## 2026-10-23 — `check-stack-build-record.py` 1.1.0: autotools mode

Grid, Hadrons and HadronsMILC build with autotools, which the checker could not read, so their
three Horizon stacks carry no record checks and no performance reference. The new `autotools`
mode reads `config.log`, the only evidence of what configure was given: it keeps the exact
command line, quoted, and marks each precious variable configure found set. `config.status` is
not evidence: a toy configure showed it appends environment-set precious variables
(`CXXFLAGS` from the environment) to the arguments it replays.

The mode checks the invocation's arguments against the record in both directions, with
`--disable-x` read as `--enable-x=no` and installation directories skipped; a precious variable
taken from the environment must be recorded; an option configure reported unrecognized (it
logs that warning only when it succeeds) or that the configure script's `ac_user_opts` does not
declare is an error; a recorded variable configure saw unset is an error. A recorded
`--enable-`/`--with-` option that was not passed is undecided: autoconf defaults are shell code
in `configure.ac`, which the tool does not evaluate. Variables passed to make after configure
(HadronsMILC's gold link) go under `machine_options.make_variables`, which autotools mode skips
and `make` mode takes as its whole record.

Against the three real builds, Grid's record was clean apart from a `post_install` note filed
as an option; Hadrons' and HadronsMILC's records fail on their prose keys and on profile
placeholders written with spaces (`<grid prefix>`), which the placeholder syntax does not
match. Those records are corrected in the next change, not here.

The trial run also showed `shown()` printing a path that followed a flag
(`-I/home/...`): it redacted a path only at the start of a value or after a separator. It now
redacts any value holding an absolute path after a separator, a quote, or a short flag.

Static libraries stay out of `hashes`. The evidence that a run used a stack is the hash of the
library it loaded; for a statically linked executable that is the executable's own hash, which
needs its own design.

**Reconciliation.** `schemas/stack.schema.json` `record_checks.mode` gains `autotools`.
`ARCHITECTURE.md` §stacks and `playbooks/build-lqcd-stack.md` name the mode and
`make_variables` — *updated*. Existing CMake and Make stacks — *unaffected*: their records were
checked with 1.0.0, and 1.1.0 changes those modes only in `make_variables` handling, which none
of them uses, and in redaction.

## 2026-10-23 — Horizon Grid, Hadrons and HadronsMILC stacks: build records checked

The three LMI stacks now carry `record_checks` from `check-stack-build-record.py` 1.1.0, all with
0 errors and 0 undecided: `autotools` on each configure, `make` on the Hadrons make line and on
the HadronsMILC and HadronsContractor link lines. Getting there took three corrections to the
records, each a record that said more or less than the build was given:

- Non-arguments filed as options moved out: Grid's `Version.h` stamp into `install_layout`;
  Hadrons' `GIT_DIR` and both stacks' `PATH` into `tested_toolchain.configure_environment`,
  being configure's environment, not its arguments or precious variables.
- The HadronsMILC record's prose copies of both configure commands are gone; its configure is
  its profile, and the Hadrons configure belongs to the Hadrons stack.
- `make V=1` and the gold link's `LDFLAGS` were passed to make and were not recorded as such;
  they are now `make_variables`. The `LDFLAGS` value is recorded as `<makefile-ldflags>
  -Xcompiler -fuse-ld=gold`; the passed text reads the Makefile's own `LDFLAGS` into a shell
  variable, so the placeholder match was confirmed against the executed link commands, which
  carry exactly that.

Profile placeholders written with spaces (`<grid prefix>`) became `<grid-prefix>` and so on, the
syntax the checker matches; the Hadrons build guide follows.

**Reconciliation.** `software/hadrons/build-profiles.yaml` and
`software/hadronsmilc/build-profiles.yaml` — *updated* (placeholders only; no option changed).
The stacks' `scope_limits` no longer say the records are unchecked; the Grid stack's throughput
figures remain observations in its notes until a performance-reference change admits them.

## 2026-10-24 — MG vector-file keys; two dry-run interactions; a sandbox name lookup

Four facts from preparing a staggered-MG screening job that banks its setup vectors, in
developer mode.

- **`software/quda/solvers/staggered-multigrid.md`**, new subsection `#vector-files`: the MILC
  parameter-file keys that save and load near-null vectors and coarsest eigenvectors, the file
  names QUDA builds from the prefix, the coarsest level's format following
  `deflate_vec_partfile` and not `mg_vec_partfile`, promotion to single precision with a host
  copy of the level's vectors, and the `Start saving … format` line. Read at QUDA `00c7ef33` and
  confirmed byte-identical at `ba501e4f` for the four files cited. No read-back is recorded yet.
- **`software/quda/internals/vector-io-layout.md`**: a pointer to that subsection under
  "Consequences".
- **`conventions/batch-scripts.md`** Step 9: `--rewrite-root` rewrites hashed inputs too, so a
  checksummed input must not name a rewritten root (observed once, when a parameter file named
  its vector-output directory and the positive control failed on the script's own hash guard);
  and a closing `wait` on background whole-file work turns the dry run into real login-node I/O
  (inferred, avoided before running).
- **`conventions/agent-sandbox.md`**: a site balance command failed bare with a name lookup of the
  caller's user id, then `Permission denied` (observed once).

**Reconciliation.** `staggered-multigrid.md`, "Stored near-null vectors carry a further lifecycle
boundary…": *confirmed*, kept above the new subsection. `staggered-multigrid/tuning.md` §2 on reused
stored vectors and their decomposition: *confirmed*. `vector-io-layout.md` "Choose the save format…" and
its NFS warning: *confirmed*. `qio/parallel-singlefile-writes.md`, the QUDA-vectors row (partfile on
NFS): *confirmed*; the new subsection names the key that row depends on at the coarsest level.
`batch-scripts.md` "Do not fake anything verified by checksum…": *confirmed*, the new bullet extends it
to rewritten roots. Its positive-control text on background processes being killed at script end:
*confirmed*. `agent-sandbox.md` "Some queries have no working shape at all" and "Select your own jobs
with `--me`": *confirmed*; the new paragraph adds the permission-error face of the same lookup class.

## 2026-10-24 — Backlog batch: tuning visibility, reader checksums, setup batches, block TRLM, CG memory on GB200, linkage tag

Nine facts from one staggered-MG campaign's candidate list. Each was checked against source or a
controlled test in this session before it was written. Tuning outcomes on named ensembles were
held back by the operator's class decision, and none appear.

- **`software/quda/internals/autotuning.md`**: `Tuned` lines print only at `QUDA_VERBOSE`, which
  holds inside an MG level at MILC's `mg_verbosity true` and not elsewhere under MILC's default
  `QUDA_SUMMARIZE`; the cache comment dates and costs every tuned row whatever the verbosity.
- **`software/milc/applications/ks-spectrum.md`**: the MILC-format and SciDAC readers announce
  checksums differently, and the MILC-format reader continues after a violation; `CHECK PLAQ`
  is not bit-reproducible between invocations.
- **`software/quda/solvers/staggered-multigrid/hierarchy-and-setup.md`**: near-null streams stop
  a batch of 16 at a time, so a setup tolerance matters only at a batch's worst stream.
- **`software/quda/solvers/eigensolver.md`, `staggered-multigrid/diagnostics.md`,
  `coarse-deflation.md`**: *corrected*. Block TRLM prints a restart summary when it finishes;
  the "observed to emit no summary" claim is replaced. The source has printed it since 2020, and
  55 of 55 finished block eigensolves on Horizon printed it, while the two without one were cut
  off mid-eigensolve.
- **`conventions/measurement.md`**: a warm-state rule for a one-time figure is stated in its
  prediction's units, not as "any retune voids it".
- **`software/quda/solvers/staggered-memory.md`**: on Horizon GB200, `cg-fit` under-predicts
  QUDA's Device counter by 1.77–1.82 across seven placements. Memory figures were cleared for
  publication by the operator's class decision.
- **`conventions/batch-scripts.md`**: `--env` and `--module-env` are not rewritten, and a stub
  answers every argument the same way.
- **`software/milc/quda-linkage.md`**: *corrected*. On Horizon the `DT_RUNPATH` tag comes from
  Open MPI 5.0.11's `mpicc`, which appends `--enable-new-dtags` after the caller's flags, not from
  the NVHPC driver; plain `nvc` writes `DT_RPATH`.

**Reconciliation.**
- `autotuning.md` "Counting tuning events" (unanchored `grep -c`): *amended*; the count is a
  lower bound and the cache is the complete record. Step 5 of the cross-build workflow ("no
  `Tuned ...` diagnostics, no new cache rows"): *confirmed*; it already requires both.
- `ks-spectrum.md` "Completion checks" first bullet: *confirmed*; the new paragraph says how to
  check it. `qio/parallel-singlefile-writes.md` "MILC-format readers print `Checksum violation`
  and continue": *confirmed* (the same source).
- `hierarchy-and-setup.md` "Count capped streams": *confirmed*; its 16/32 to 64/64 counts are
  multiples of the batch width, as the new paragraph predicts. `staggered-mg-setup-allocation.md`
  batch width: *confirmed*, cited.
- `diagnostics.md` restart extraction: *amended*. `eigensolver.md` block-variant paragraphs:
  *amended* (both); the `f2df42ac4` debug-print paragraph is kept. `coarse-deflation.md` pointer
  sentence: *amended*; its block-size cost paragraph: *confirmed*.
- `measurement.md` contamination rules: *confirmed*; the new paragraph extends them to one-time
  figures.
- `staggered-memory.md` "Independent target measurements" and its "Do not multiply a prediction
  by any ratio below": *confirmed*; the GB200 table is stated as an accuracy observation with
  its scope, beside the Perlmutter one.
- `batch-scripts.md` Step 9 root-rewrite bullet: *confirmed*.
- `quda-linkage.md` summary and toolchain table: summary *amended*, table *confirmed*; the
  NVHPC-driver sentence is *deleted* as contradicted.

## 2026-10-24 — `quda-mg-observables.py` 1.7.0: level-1 streams from the per-stream summary

Under `setup_inv 1 ca-cgnr` the extractor reported `setup_l1_capped_fraction unavailable`: level 1
prints `CA-CG:` lines, which its `CG:` patterns did not match. Widening the patterns alone would not
have been enough. The CA trace is printed once per basis block, and in one observed log its last
value sat four iterations below the stream's converged count, so a capped CA stream could read as
uncapped. QUDA's `Solver::PrintSummary` prints `<name>: Convergence at <N> iterations, [n = <j>, ]L2
...` once per right-hand side at the end of every solve, capped or not. A fully capped `cgnr` build
printed 64 of them at exactly the cap, and a `ca-cgnr` build printed 64 at its converged counts. The
tool now reads that line for a completed build and keeps the trace as the fallback for one cut off
before its summaries. It accepts `CA-CG:` in both, never reads the `CGNR:` wrapper's summary, and
records which source it used in a new trailing field, `setup_l1_count_source`. Six new tests,
including a perturbation in which a CA trace stopping below the cap reads `0` while its summaries
read `1`.

**Reconciliation.** `diagnostics.md` extraction contract, `setup_l1_iters`: *amended* (summary first,
trace as fallback, `CA-CG:`, the wrapper excluded). Its batch-width and width-1 sentences:
*confirmed*. `hierarchy-and-setup.md` "Count capped streams" and the batch paragraph: *confirmed*. The
`setup_l1_capped_fraction` definition: *confirmed*, unchanged. No other tool imports this one.

## 2026-10-24 — Block-TRLM cache warmth is per coarsest grid, colour and block size

`software/quda/solvers/staggered-multigrid/coarse-deflation.md` gains a paragraph after the block-size
cost paragraph. The multi-BLAS tune key carries the operand-set sizes (`Nxz`, `Nyw`) beside the volume,
colour, precision and block size, and `rotateVecs` splits the kept vectors into fixed batches plus a
remainder of `keep % batch_size`. So a new vector count adds only a few remainder-width rows; read from
source at `f2df42ac`, with the key region identical at `ba501e4f`. Observed in one campaign: about
1 800 rows at first use, five at the next vector count, all multi-BLAS widths, and 0–16 per later mass.

**Reconciliation.** `coarse-deflation.md` block-size cost paragraph ("once the cache is warm for that
terminal shape **and** coarse colour"): *confirmed*, now made specific. `autotuning.md` "A sweep over a
key-bearing parameter introduces one new shape per value": *confirmed*; the vector count is key-bearing
only through the remainder widths, which the new paragraph says. `conventions/measurement.md` warm-state
paragraph: *confirmed*, cited.

## 2026-10-26 — Coarsest eigenvectors are single-parity under `direct-pc`

`software/quda/solvers/staggered-multigrid.md` (vector files) gains a bullet: with `coarse_solve_type
<coarsest> direct-pc`, the saved coarsest eigenvectors are one parity, half the coarsest volume. Read from
source at `ba501e4f`: the MILC interface maps `direct-pc` on a coarse level to `QUDA_MATPC_SOLUTION`; the
coarsest solver is a `PreconditionedSolver` on `matCoarseSmoother`, whose `DiracCoarsePC::prepare` aliases
a one-parity source; `Solver::constructDeflationSpace` clones the space from that source; the MILC MG path
sets `io_parity_inflate` false, so `EigenSolver` saves the vectors uninflated. Observed once in a campaign:
a four-level partfile save whose coarsest file was exactly half the both-parity count, with levels 1 and 2
matching theirs to within QIO headers. Upstream drift for both amended leaves at `ba501e4f`: none.
`observed_on` not bumped, since only the cited lines were re-read.

**Reconciliation.** `staggered-multigrid.md` `_defl_` file-name bullet: *confirmed*. Its
`deflate_vec_partfile` bullet: *confirmed*. Its half-precision on-disk bullet: *confirmed*.
`staggered-memory.md` coarsest storage relation ("predicts stored bytes on disk"): *amended*, it counted the
full coarsest volume and now points to the parity rule. `internals/vector-io-layout.md`: *unaffected*, it
concerns layout binding and makes no parity statement. The device-memory model in
`tools/quda-staggered-memory.py`: *not touched*, it is an unvalidated fit and this entry makes no
device-memory claim.

## 2026-10-26 — `ks_imp_rhmc` guide: RHMD targets print `CHECK: delta S`, never `ACCEPT`/`REJECT`

`software/milc/applications/ks-imp-rhmc.md` gains the RHMD half of the update record. Read from source at
`ab5011f5`: in `Make_template` each standard RHMC target differs from its RHMD twin only by `-DHMC`
(`su3_rhmc`/`su3_rhmd`, `su3_rhmc_hisq`/`su3_rhmd_hisq`), every `su3_rhmc*` target defines it, and no
`su3_rhmd*` target nor `su3_leapfrog` does; in `update_rhmc.c` the `HMC` branch copies the starting links,
restores them on rejection and prints `ACCEPT:`/`REJECT: delta S`, while the other branch keeps the evolved
field and prints `CHECK: delta S`. The three other update routines in the directory print the same pattern.
The cited files are byte-identical on `develop` at `551dc479`; upstream drift for the leaf: none.
`observed_on` not bumped, since only the cited lines were re-read. Prompted by an RHMD production output
whose every trajectory the guide's completion check would have reported as missing its update record.

**Reconciliation.** `ks-imp-rhmc.md` output paragraph ("`ACCEPT` or `REJECT` with an action difference"):
*amended* to "one update record". Its sentence "`REJECT` alone is not an application failure": *confirmed*,
unchanged. Its completion bullet ("the required action and `ACCEPT`/`REJECT` records"): *amended* per target.
Its tuning sentence on "acceptance behavior appropriate to the study": *confirmed*, unchanged. No other leaf,
tool or test states anything about these records: searched `software/`, `conventions/`, `machines/`,
`playbooks/`, `modes/`, `tools/` and `tests/` for `ACCEPT`, `REJECT`, `delta S` and `rhmd`.

## 2026-10-26 — Deflated CG prints `Deflating <N> vectors` once per projection, not once per solve

`software/quda/solvers/staggered-deflated-cg.md` (runtime confirmation) gains a paragraph and
`eigensolver.md` a pointer sentence. Read from source at the leaf's own `observed_on` commit, `00c7ef33`
on `develop`, fetched from GitHub: `EigenSolver::deflate` logs the line once per call at `QUDA_VERBOSE`
(`lib/eigensolve_quda.cpp:646-657`); native CG calls it for the initial projection (`lib/inv_cg_quda.cpp:158-160`)
and again at each reliable update passing `sqrt(r2) < maxr_deflate * tol_restart` (`:342-344`). The same
lines sit at the same numbers on `f2df42ac`. `observed_on` not bumped. Prompted by a campaign check that
expected a fixed `Deflating` count per input set and would have failed every leg; that campaign ran a
feature branch that changes `tol_restart` handling, so its counts are not used as evidence here.

**Reconciliation.** `eigensolver.md` per-invocation `<N>` rule: *confirmed*, gains the pointer.
`staggered-deflated-cg.md` "Initial and repeated deflation" section: *confirmed*, the new paragraph cites
it. Its Record item 4 (`tol_restart`, reliable updates, whether repeated deflation occurred): *confirmed*,
the paragraph says how to answer it. `staggered-multigrid/coarse-deflation.md` count check: *unaffected*,
it concerns `<N>` per coarsest-level invocation. `tools/quda-mg-observables.py` `RE_DEFLATE`: *unaffected*,
it parses the MG-prefixed form. Searched `conventions/`, `software/`, `machines/`, `playbooks/`, `modes/`,
`tools/` and `tests/` for `Deflating`.

## 2026-10-26 — A step time limit cancels the step but need not make the launcher return

`conventions/batch-scripts.md` (step time limits) is narrowed, and `machines/perlmutter/incidents/` gains its
first entry. Evidence: one 288-node `gpu-a100-40` job in an operator campaign, read from its job log. A rank
hit `CUDA_ERROR_CONTAINED` in a QUDA halo exchange about six minutes into the first leg; the node's GPU
reported "requires reset" thereafter; Slurm cancelled the step at its 40-minute limit and `srun` reported
its tasks terminated, but `srun` never returned, and the job ran 50 more minutes to its own limit with no
later leg started. The script followed the leaf: `--kill-on-bad-exit=1` and a per-step `--time`. Mechanism
inferred (a task blocked in the driver on a faulted device cannot be killed until reset); no step
accounting state or process state was captured. `evidence: observed`, so an incident, not a rule; the leaf
edit only withdraws an overclaim and adds the walltime and leg-order consequence, which holds whatever the
mechanism.

**Reconciliation.** `batch-scripts.md` kill-on-bad-exit paragraph: *confirmed*, unchanged. Its step-time-limit
paragraph ("a hung leg costs its own limit plus a margin, and the legs after it still run"): *amended* to
"ordinarily", with the new paragraph stating the exception. Its continue-past-failure policy and results-block
rule: *confirmed*, unchanged. `conventions/scheduler-surfaces.yaml` `launcher_time_limit_option`:
*confirmed*, it names the option and claims nothing about its effect. `conventions/diagnostic-rigs.md`,
`conventions/running.md`, `machines/perlmutter/notes.md` and `machine.yaml`: no statement about step limits
or launcher hangs; searched for `time limit`, `step limit`, `launcher_time_limit`, `--time` and `hang`.

## 2026-10-27 — One staggered-MG campaign's staged feedback, first batch: negative tests, determinism, exclusion rules, the dagger signature, timer lines per right-hand side

Seven candidates staged in an operator campaign's working directory (0.04 fm, Perlmutter `gpu-a100-40`, QUDA
`00c7ef33d`, MILC `6b9b8a06`), admitted after a coverage check against the current tree. No ensemble timing, node
count, job identifier or path travels; the figures kept are counts and ratios that carry the mechanism.

- **Dry-run harness 1.7.0** refuses a `--negative` perturbation that leaves a shell script unparsable by `bash -n`,
  as 1.6.0 already refused a no-op. In the campaign a `sed` replacement using `\&` turned a launcher into a syntax
  error and 1.6.0 recorded "NEGATIVE TEST PASSED: the guard fired"; reproduced on 1.6.0 by the new test
  `test_syntax_breaking_perturbation_is_refused`, which fails there and passes on 1.7.0. Only shell scripts are
  checked (the launched script, a `.sh`/`.bash`/`.sbatch`/`.pbs` suffix, or a shell shebang), and only when the
  file parsed before the perturbation.
- **`conventions/batch-scripts.md` step 9** gains three negative-test rules: name the guard's message rather than
  trusting a non-zero exit; perturb what a guard measures, never a constant it shares with the measurement (a
  write-probe "tested" by changing its byte count moved both sides); and a stubbed precondition must cross the
  guard's own threshold (twice, a free-space stub above the launcher's minimum exercised nothing).
- **`conventions/measurement.md`**: within-job determinism is not cross-job determinism. Same file, configuration,
  build and placement in two jobs: level-1 near-null iterations identical at six masses; level-2 and coarsest
  observables moved (coarsest calls per outer, `eval_max`, restarts, the dagger-line count), recurring cost by over
  ten percent at one mass. `observed` once.
- **`modes/benchmarking.md` step 5**: freeze an exclusion or congestion rule with its observable and threshold, per
  solver class. The campaign's benchmark froze a 1.25x congestion rule; the CG study named seconds per iteration,
  the MG study named nothing, the three candidate MG observables flagged one, three and five cells, and the
  operator declined to apply the rule after the data existed. CG per-iteration cost agreed within five percent
  across three allocations where MG per-outer cost spread twenty-five, so one observable would not serve both.
- **`staggered-multigrid/diagnostics.md`**: a section on negative `<r,r>` lines under `dagger_approximation`. The
  source half (the key selects an approximate dagger for the KD block inverse) read at `00c7ef33d`; the link to the
  negative norms is inferred. Counts: nonzero at one of seven masses, on one of three configurations there, and
  differing between two jobs on the same file; every outer solve converged.
- **`staggered-inverter-types.md` and `staggered-solver-selection.md`**: the CG two-lines / MG one-line rule is per
  right-hand side, not per propagator, because `solve_ksprop` inverts each source colour separately. Read at
  `6b9b8a06`; observed with six three-colour wall sources (eighteen MG lines) and with point sources (six MG,
  twelve UML lines per mass for two propagators). Batched sets are left uncovered.

**Reconciliation.** `batch-scripts.md` step 9 "Negative test, one guard at a time" and "A perturbation that changed
nothing is not a test": *confirmed*, the new sentences extend them; its harness paragraph ("a refused no-op
perturbation"): *confirmed*. `dry-run-batch-script.py` docstring run-kind list: *amended* for the new refusal; its
verdict text "the guard fired (non-zero)": *unchanged*, now reached only by a parsable perturbation. `measurement.md`
"A deterministic-looking observable is not a determinism claim", "Establish the machine's single-measurement
resolution before ranking on time" and "Prefer deterministic observables": *confirmed*, the new paragraph narrows what a within-job
repeat establishes. `benchmarking.md` step 5 and Measurement-method item 6 ("Do not drop a slow run without a
recorded, evidence-backed exclusion reason"): *confirmed*. `running.md`: no statement about congestion or exclusion
rules. `diagnostics.md`, `staggered-multigrid.md`, `tuning.md`, `hierarchy-and-setup.md`, `coarse-deflation.md`:
no statement about `dagger_approximation` or negative norms; the Horizon linked-MG stack records
`dagger_approximation true` as an input, *unaffected*. `staggered-inverter-types.md` record item "how many `CONGRAD5`
timer lines ... per delivered propagator": *amended*; its quoted rule: *amended* to per right-hand side; "Build the
comparison per delivered propagator": *confirmed*. `staggered-solver-selection.md` "Count timer lines per delivered
propagator": *amended*. `ks-spectrum.md` "`srcs = <n>` on every `CONGRAD5` line" from `d17e9559`: *confirmed*,
unaffected. `extract-milc-timings.py`, `quda-mg-observables.py`: count lines, claim no per-propagator rule,
*unaffected*. Searched `conventions/`, `software/`, `machines/`, `playbooks/`, `modes/`, `tools/` and `tests/` for
`dagger`, `deterministic`, `congest`, `CONGRAD5` and the step-9 negative-test wording.

**Not admitted from the same staging file, and why.** Coarsest-volume ordering at a second ensemble (one
confounded observation, ensemble timings undecided); `setup_tol 2` sign change across masses (one draw per mass,
ensemble timings undecided); the cold-cache fattening out-of-memory (superseded in the campaign by a QUDA
pool-regression diagnosis whose bisection is still running — restage from that); the `rebuild_type` MILC to-do
and the tunecache timestamp timeline (already landed); a phase-A memory geometry term (blocked on evidence).
Deferred to a second batch, each needing a source re-read or a figure check first: the staggered-memory phase-D
relabel, three MILC-interface parameter facts, the 216-node rank-order encoding length, the `preserve_deflation`
no-op under `cgnr`-family coarsest solvers, and two dry-run harness model gaps.

## 2026-10-27 — The same campaign's staged feedback, second batch: coarse-solver parsing and preservation, the eigensolver tolerance, a memory relabel, stub text

Six candidates from the same staging file, each re-read at its source before drafting (QUDA `00c7ef33d`; the
campaign's own records for the memory figures).

- **`staggered-multigrid.md`, full update and the coarsest eigenspace.** Replaces "not characterised here".
  `preserve_deflation` is forced true by the MILC interface; the extract on teardown keys on a non-virtual size
  query that reads the outer solver's own list; `cgnr`, `ca-cgnr` and `cg3nr` are one wrapper class holding an
  inner solver, so nothing is extracted and the rebuilt solver reloads the coarsest file or reruns the eigensolve.
  Source-read, plus one observed reload inside a full update with no extract or transfer line (a `cgnr`-coarsest
  run on a 0.09 fm test bed); the `cgne` forms by the same construction, not observed.
- **`staggered-multigrid.md`, solver names.** `setup_inv`, `coarse_solver` and `smoother` share one lookup whose
  fallthrough returns `QUDA_INVALID_INVERTER` silently. What the setup then does with it was not read.
- **`staggered-multigrid.md`, smoother basis.** A `ca-gcr` smoother's basis switches power to Chebyshev (lower
  bound zero) when `nu_pre` or `nu_post` exceeds `8`, the smoother-side twin of the coarse-solver rule already on
  the page.
- **`eigensolver.md` and the diagnostics contract.** TRLM and block TRLM test `tol` against the Ritz estimate of the
  filtered operator; the printed `Residual` re-applies the unfiltered one, so `coarsest_res_max` is not comparable
  with `deflate_tol`.
- **`staggered-memory.md`, a correction.** The calibration-ensemble run the leaf cites had its plateaus
  mis-attributed by one phase: re-timed from tunecache timestamps and saved-vector mtimes, the plateau called
  phase A was the level-1 coarse-operator construction (phase B). Phase A over-predicted by about a third (was
  "at least twelve percent"), phase B within about one percent, post-link to phase A about `5.7` GB; the
  `7.7` GB and `12` GB figures stand, now attached to phase B. A matched-phase loading run held about `4.9` GB
  less, supporting the leaf's workspace bound. Memory figures of this class were cleared for publication on
  2026-09-25.
- **Dry-run harness 1.7.1.** `--stub` text went through `json.dumps` into a double-quoted bash string, so newlines
  printed as a literal backslash-n and `$` and backticks expanded; now `shlex.quote`. The new test fails on 1.7.0
  and passes on 1.7.1.

**Reconciliation.** `staggered-multigrid.md` "Reuse, updates, and cleanup" full-update bullet: *amended* (its
last sentence pointed at the gap now filled); its thin/full mechanism, the KD-rebuild transient and the set-type
paragraphs: *confirmed*. Its CA coarse-solver section and "A second, related trap in the MILC interface":
*confirmed*, the smoother paragraph sits beside them. `staggered-deflated-cg.md` `preserve_deflation` statements:
*unaffected*, they concern the deflated-CG path, not an MG teardown. `device-memory-pool.md` "any deflated solve
with `preserve_deflation` set": *unaffected*, same reason. `eigensolver.md` "The common final check applies the
original operator": *confirmed*, the new paragraph follows it. `diagnostics.md` extraction contract
`coarsest_res_max`: *amended* with the comparability note; `coarse-deflation.md` `coarsest_res_max` uses:
*confirmed*, all compare printed residuals with each other. `staggered-memory.md` the two figures: *amended*; no
other leaf, tool or test carries "twelve percent", the `7.7` GB or the `12` GB figure (searched `software/`,
`tools/`, `conventions/`, `machines/`, `playbooks/`). `batch-scripts.md` "a `--stub` prints the same text for
every argument": *confirmed*. Searched for `preserve_deflation`, `deflate_tol`, `Ritz`, `INVALID_INVERTER`,
`smoother` with `basis`, and `json.dumps`.

**Recorded as owed, not admitted.** `ROADMAP.md` X.19 (the harness cannot dry-run a launcher that touches sibling
directories) and X.20 (a `PMI_process_mapping` length check for rank-order files, which must reproduce the
communication-defects leaf's two-node points before it is trusted). The 216-node encoded lengths the campaign
computed by hand stay out until such a tool reproduces them.

## 2026-10-27 — A whole CG job ran 20–30 times slow on nodes the site then drained for failed GPU resets

`machines/horizon/incidents/` gains its first entry, and `machines/horizon/performance.md` points to it. Evidence:
three jobs in an operator debugging rig on
`gpu-gb200`, read from their outputs, per-node GPU clock telemetry and the site's drain records. In the first,
27 nodes, every finished staggered CG solve ran 20–30 times slower than at the same placement elsewhere, with GPUs at
1–4 % utilisation and full clock on every host and host-only phases at normal speed; `sinfo -R` then gave five of its
nodes `TACC: GPUs failed to reset`, set 63–72 s after the job ended. Nothing in the job's output mentioned a fault.
The second changed only the per-node clock sampler (none, every node at 2 s and 10 s, batch node only) on other nodes
and found no effect beyond a 0.2–0.3 % noise floor, clearing the sampler, which had first been blamed. The third
reran the first excluding the five nodes and ran within 5 % of the reference speed. The mechanism (stalled ranks
holding every rank at each iteration's global reduction) is inferred; the fault's nature and onset are unknown.
`evidence: observed`, so an incident, not a rule. The operator cleared this fact class for publication on
2026-10-27 ("let's add the incident"). Job identifiers, node names, the account and the lattices are left out.

**Reconciliation.** `machines/horizon/notes.md` "A lost node ends the whole job": *confirmed*, unaffected; it
concerns a node that stops responding and cancels the job, and here no node was lost and the job completed.
`machines/horizon/performance.md` "Locating a drop": *amended*; a first sentence sends a many-times-slow job with
idle GPUs everywhere to the drain record before the probe ladder, and the ladder itself is unchanged. `conventions/batch-scripts.md` "It
samples one node" ("all-node sampling … has never been done successfully here", "treat it as untested"): *not
amended*. The incident reports one in-step per-node sampler that ran and, in one one-variable test, cost nothing
measurable; it prescribes nothing, and amending that section is a separate fact class. The same leaf's step-limit
paragraph and the Perlmutter launcher incident: *confirmed*, unaffected; here every leg's `timeout` returned.
`conventions/diagnostic-rigs.md` "Instrumentation that adds work inside the window of interest can mask the fault"
and `modes/debugging.md`'s detector item: *confirmed*; the sampler was suspected for that reason and cleared by a
controlled test. `conventions/agent-sandbox.md` on `sinfo` run bare: *confirmed*; the incident's command is bare.
`conventions/running.md`: no statement about drain records or site node health; searched for `drain`, `sinfo`,
`reset`, `slow`, `idle`, `full clock` and `nvidia-smi` across `machines/horizon/`, `conventions/` and `modes/`.

## 2026-10-27 — Nsight Systems: tracing MPI on only some ranks deadlocks QMP start-up on Horizon

`machines/horizon/notes.md` gains a paragraph in its Nsight Systems section. Evidence: two operator jobs on
`gpu-gb200`, read from their outputs, in-job stall stacks of the traced ranks and the SQLite exports of their reports.
The first traced 8 of 108 ranks on 27 boards and stalled. The second, on two boards, moved one variable per leg: every
leg tracing a subset with `-t mpi` stalled in QMP's first `MPI_Comm_split`, and every leg tracing all ranks, or the
subset without `-t mpi`, started and ran. `evidence: reproduced ×2`; the mechanism stays labelled inferred. Captured
during ordinary use, not mined, so no class decision is needed; job identifiers, node names, the account and the
tracing-cost figures are left out. Scoped to Horizon, not to `conventions/profile-capture.md`, because no other MPI
library or machine was tried.

**Reconciliation.** `conventions/profile-capture.md`, the Nsight Systems recipe and its `-t mpi` + `--mpi-impl` row:
*confirmed*, not amended; the recipe wraps every rank (one output per rank) and describes no partial trace.
`machines/horizon/notes.md` "Nsight Systems needs XALT unloaded": *confirmed*; its four-rank `mpi` trace traced every
rank. `conventions/profile-capture.md` "A profiler's exit status is not a completion signal": *confirmed*; the new
start-up gate concerns a launch that never exits, which that section does not cover. Searched for `-t mpi`,
`mpi-impl`, `subset`, `every rank`, `traced ranks` and `untraced` across `conventions/`, `machines/`, `software/`,
`playbooks/` and `modes/`.

## 2026-10-27 — Dry run on a GPU-less login node: present the driver's libraries for an `ldd` guard

`conventions/batch-scripts.md` step 9 extends its `module reset` / `--module-env` sentence. Evidence: one operator
job's dry run on a Horizon login node. Its batch script refuses to launch when `ldd` reports `not found`, and the
positive control failed on `libcuda.so.1` and `libnvidia-ml.so.1`, which only the driver installs. Linking the CUDA
toolkit's stubs under those names in a directory outside the job and appending it to `--module-env`'s library path
let the positive control pass with the guard unchanged, and every negative still fired. `[observed]` once; the rule
rests on where the driver installs its libraries, so it is written as an inference. The receipt was checked and
records no harness option, which is why the leaf says to record the stub directory with the job.

**Reconciliation.** `conventions/batch-scripts.md` "A stub also changes what the real command changes": *amended*
by extension. The same leaf's "Two things the harness passes through untouched": *confirmed*; the appended directory
is a real path outside the job copy, so verbatim pass-through is what is wanted. The Horizon 2026q3 MILC stack notes
(no driver `libcuda` on the login node; the proofread tool links the toolkit's stubs): *confirmed*, the same mechanism
at build and proofread time. `software/milc/quda-linkage.md` item 2 (check before launch that `ldd` resolves
`libquda.so`) and `machines/horizon/notes.md`'s HPC-X `ldd` check: *confirmed*; they are the guards this keeps
intact. Searched for `module-env`, `libcuda`, `ldd`, `driver` and `stubs/` across `conventions/`, `machines/horizon/`,
`software/milc/`, `software/quda/` and `playbooks/`.

## 2026-10-27 — QUDA's pooled gauge ghosts: an open upstream defect, its HMC cost, and the `cg-fit` under-prediction it may explain

`software/quda/internals/device-memory-pool.md` gains a `WARNING — open upstream defect` block for
[lattice/quda#1665](https://github.com/lattice/quda/issues/1665), version-scopes its ghost-capture paragraph to
`01c0fb883` and later, and adds how the defect shows up, a one-GPU QUDA-only reproducer, two costs of the flush
remedy, and a source count of what taking the ghosts out of the pool costs on MILC's RHMC path.
`software/quda/solvers/staggered-memory.md` gains an `[inferred]` paragraph on `cg-fit` under-predicting on
post-commit builds, and names the defect as the leading candidate for the two recorded CG under-predictions.
`software/quda/development.md` gains the pre-`321f728fb` test-harness host-memory note. The defect is pinned in
`tests/test_open_upstream_defects.py`. Its removal trigger is the warning's own "Keep this warning until" sentence:
`ROADMAP.md` has 95 bytes of headroom under the developer-document limit, and a deferred-decision row would not fit.

Evidence: one operator campaign on Perlmutter A100-40, captured in ordinary use, not mined:
- a two-node MILC replica of a 27-node placement, three legs (pool on fails, flush fits, pool off fits);
- QUDA's own `staggered_invert_test` on two nodes and on one GPU;
- a one-GPU bisection job building the parent, the commit and the commit with the `pool=false` patch.

The ancestry checks were made against `develop`. The RHMC count is `[source]` at `00c7ef33d` plus MILC `6b9b8a06`,
and nothing was measured for it. No campaign magnitude is restated: the one public measurement is the operator's
issue. Job identifiers, the account, paths and ensemble figures are left out. The `cg-fit` paragraph states one
campaign comparison qualitatively, a pre-commit 27-node peak reproduced to a fraction of a percent. Which builds
the fit population came from was not checked, which is why the paragraph says the fit "behaves as" a pre-commit
fit.

**Reconciliation.** In `device-memory-pool.md`:
- "Pooled reuse charges the caller the whole block": *confirmed* at `00c7ef33d`.
- "The two combine into waste that no flush can reach": *confirmed*.
- The ghost-capture "shape to look for": *amended*. It is version-scoped to `01c0fb883`, the every-dimension
  allocation is stated, and the solver-reuse consequence is added.
- "A pool flush at the right point recovers it": *confirmed*, with the generation-loop cost and the link guard
  added.
- "Bounding the reuse mismatch recovers nothing on its own": *amended*. It was too strong. A later request that
  reuses the refused block is a third reclaimer, and the `pool=false` measurement recorded in the issue recovered
  nearly all of the commit's increase with no flush.
- "Disabling the pool is a different lever": *confirmed*.
- "A modelled saving in a pooled object is an upper bound": *confirmed*.
- "Evidence limits", mechanisms not magnitudes: *confirmed*, with a pointer to the issue added.

In `staggered-memory.md`:
- The counter-corrections paragraph: *confirmed*.
- Phase D "requests that fit blocks setup freed cost no new device memory": *confirmed*. The capture is the
  converse case, a small request taking a large block, which the device-memory-pool leaf owns.
- The verify-pass pool remark: *confirmed*. It concerns a different object.
- "Treat a CG device estimate as a lower bound": *confirmed*, and the new paragraph gives a candidate reason.
- The Perlmutter one-third and Horizon 1.8x under-predictions: *amended*. The ghosts are added as an `[inferred]`
  candidate with a separating run, and their "not established" status is kept.

Elsewhere:
- `staggered-multigrid.md`'s verify-cost pool sentence and `eigensolver.md`'s deflation-space pointer:
  *confirmed*, a different object.
- `software/milc/development.md`'s pointer to the pool leaf: *confirmed*.
- `software/quda/runtime-environment.md`: no statement about `QUDA_ENABLE_DEVICE_MEMORY_POOL`. It is
  deliberately not added as a row, because X.6 would then read it as a variable every QUDA-shaped launcher must
  export.
- `tools/quda-staggered-memory.py`: not changed. Its constants are a fit and are not revised here
  (§decisions-knowledge-contract).

Searched for `pool`, `MEMORY_POOL`, `flushPoolQuda`, `ghost`, `01c0fb883` and `cg-fit` across `software/`,
`conventions/`, `machines/`, `playbooks/` and `tools/`.

## 2026-10-27 — Open MPI's HAN allreduce made an LMI meson-field global sum ~20× slow on Horizon

`machines/horizon/notes.md` gains a section, "Open MPI's HAN component and large host-buffer allreduces";
`machines/horizon/incidents/` gains its second entry; and `software/hadronsmilc/applications/lmi.md` gains "The
meson-field global sum is one large host allreduce per block".

**Evidence.**
- *Application:* a HadronsMILC LMI production-volume run on 162 `gpu-gb200` boards spent 11,397 s of 41,731 s in the
  per-block meson-field global sum, at about 180 MB/s per rank.
- *Benchmarks:* two operator diagnostic jobs ran a standalone in-place host `MPI_Allreduce` of the same sizes.
  - The first job ran on 1–16 boards. The second ran on 16–162 boards and repeated the 16-board point.
  - With TACC's environment, HAN served the call and took 8–30 s per GB-scale call on 2–162 boards.
  - With `OMPI_MCA_coll=^hcoll,han` the same calls took 0.67–1.52 s. On 1 board, and on one-rank-per-board
    communicators, HAN was not slow.
  - At 162 boards the benchmark's default timings were 1.17–1.19× the application's.
- *Labels:* the machine fact is `reproduced ×2`, mechanism empirical. The modulefile's `OMPI_MCA_coll=^hcoll` and the
  meson-field call path are `source`. The application run is an `observed` incident.

**Not admitted.**
- Forced ring beat `tuned`'s default by 25% at 162 boards, but in one job with four calls per cell and no measured
  spread between jobs. It stays in the working directory.
- A 64 KiB no-HAN slowdown with rank count: a side observation.

**Class decision.** The operator cleared absolute call times and per-rank rates on 2026-10-27, and chose "not
compared" as the wording for CG and multigrid. The record is kept in the working directory. Left out: job identifiers,
node names, the account, the campaign's predictions and the reference run.

**Reconciliation.** Searched for `allreduce`, `collective`, `HAN`, `hcoll`, `OMPI_MCA`, `global sum`, `GlobalSum` and
`coll_` across `software/`, `conventions/`, `machines/`, `playbooks/` and `modes/`.

`machines/horizon/notes.md`:
- The Nsight Systems partial-trace paragraph ("its first allreduces all complete"): *confirmed*, a different
  object (start-up under a tracer).
- The HPC-X bullet ("with Open MPI `5.0.10rc2`, UCX 1.21 and HCOLL"): *confirmed*. The new section scopes itself to
  TACC's `openmpi/5.0.11` and names HPC-X as untested.
- "`srun` with a per-rank wrapper places a one-board job correctly … Multi-node `srun` launches were not tested":
  *not amended*. It is now contradicted, because the runs behind this entry used multi-node `srun` on up to 162
  boards. Multi-node launch facts are a separate class that the operator queued for after the campaign; the new
  section names `srun` only as observation context.

Elsewhere:
- `conventions/profile-metrics.md`, "a rank's time inside [a blocking collective] is the wait for the last rank to
  arrive plus the collective's own cost": *confirmed*. The benchmark brackets each call with a barrier, so its times
  are the collective's own cost.
- `software/qio/parallel-singlefile-writes.md`, "the site module sets `OMPI_MCA_io=^ompio`": *confirmed*, a different
  variable on another machine's module.
- `software/qmp/binary-reduction.md`, `software/quda/project.yaml` (deterministic reductions),
  `software/quda/profiling.md` and `software/milc/applications/ks-spectrum.md`: *confirmed*. They concern other
  reductions, and none names a collective component.
- `software/hadronsmilc/applications/lmi.md` had no statement about the global sum or MPI collectives.

## 2026-10-28 — Page cache left on one NUMA node pushed a one-rank pyfm contract into swap on Horizon

`machines/horizon/notes.md` gains a section, "Page cache left on one NUMA node can push a large process into swap";
`machines/horizon/incidents/` gains its third entry; and `software/hadronsmilc/applications/lmi.md` gains "The
`contract` step holds one gamma's meson fields at twice their file size".

**Evidence.**
- *Application:* a one-rank pyfm `contract` of seven `a2aLL` gammas on one board ran its last two gammas 7.2 and 9.2×
  slower than the first five, with correct outputs and no error. It had no memory sampler.
- *Diagnosis:* a rerun of those two gammas with a per-node VM sampler.
  - On a fresh board: normal.
  - After a `cat` prefill of the other five files: 9.4× slower, `VmSwap` 68 GiB.
  - About 408 GiB of clean cache stayed on node 1, while anonymous memory went 444 against 35 GiB to node 0 under
    `--interleave=0,1`.
- *Comparison:* one job, one board, prefill then contract, eviction the only variable.
  - Without eviction: 39 GiB swapped, the cache-holding node mirrored (node 0).
  - With `dd iflag=nocache count=0` every 30 s: no swap, anonymous memory split evenly.
- *Confirmation:* the full seven-gamma step with eviction on a third board ran every contraction within 5% of the
  others and swapped nothing.
- All outputs were bitwise equal across every run.
- *Labels:* the machine fact is `experiment` plus `reproduced ×2`; its mechanism is observed for the fallback and
  inferred for why the cache survives. The loader facts are `source`, at pyfm `9282eac`. The RSS ratio is
  `reproduced ×4`. The first job is an `observed` incident, attributed by shape and by the confirmation rerun.

**Not admitted.**
- The staged claim that several ranks per board raise total memory: never checked.
- An "evict once after each load" form: proposed, not run.
- The 25% slowdown of a non-swapping gamma with skewed placement: one observation, cause not established. It is named
  in the incident as open.
- Every absolute step timing and memory figure for the ensemble (see below).

**Class decision.**
- The operator cleared machine-behaviour figures on 2026-10-28: cache, swap and per-node anonymous amounts, and the
  compute nodes' kernel VM settings.
- The same day, the operator cleared only dimensionless ratios for the ensemble's step timings and memory.
- The record is kept in the working directory. Left out: job identifiers, node and rack names, the account, the
  campaign's predictions and the cost model.

**Reconciliation.** Searched for `interleave`, `localalloc`, `page cache`, `swap`, `swappiness`, `zone_reclaim`,
`numa_balancing`, `fadvise`, `nocache`, `VmSwap`, `numactl`, `host memory` and `NUMA node` across `software/`,
`conventions/`, `machines/`, `playbooks/` and `modes/`.

`machines/horizon/notes.md`:
- "A board has about 957 GiB of host memory … budget about 478 GiB per socket": *confirmed*. The new section relies on
  it for "more than one NUMA node".
- "Launch MPI deliberately" (per-rank binding) and the agent-placement and storage sections: *confirmed*. They concern
  rank placement and file location, not reclaim. The new section names its single-process `numactl` policy as
  observation context.

Elsewhere:
- `conventions/batch-scripts.md`, "CPU cores, host memory and the network interface: bind them": *confirmed*. An
  explicit `--interleave` policy is such a binding, and the new fact narrows what it guarantees under page-cache
  pressure without contradicting the rule.
- `conventions/running.md`, the host-memory-kill ceiling: *confirmed*. A different failure: here nothing was killed
  and no cgroup limit applied.
- `conventions/profile-metrics.md`, "no file I/O leaves a page-cache confound": *confirmed*, a different object (timing
  confounds).
- `software/hadronsmilc/applications/lmi.md`: its only `contract` statement ("pyfm's `contract` step adds the `a2aLL`
  correlators from the meson fields") is *confirmed*. It had nothing on memory or cache.
- `software/pyfm/project.yaml` (capability "A2A meson-field contraction into correlators"): *confirmed*, unchanged.

## 2026-10-28 — QUDA pool flush: the production-scale observation

`software/quda/internals/device-memory-pool.md`, "A pool flush at the right point recovers it": the "cheap only where
the producer runs rarely" bullet was `[observed]` once, from a matched two-node timing check. It now also records the
production-scale outcome in the same campaign. With a flush after the link build, a 27-node plain-CG layout that had run
out of device memory with the pool on fit on three gauge configurations, and QUDA's `Device memory used` was identical
across them. Captured in ordinary use, not mined; Perlmutter A100-40, QUDA `00c7ef33d`, MILC `6b9b8a06` plus an
env-gated flush. No timings, ensemble name, job identifiers or memory figures are restated.

**Reconciliation.** Searched for `flushPool`, `pool flush` and `flush the pool` across `software/`, `conventions/` and
`machines/`.
- The warning box ("`flushPoolQuda(QUDA_MEMORY_DEVICE)` between the link build and the next gauge load"): *confirmed*;
  the observation is an instance of it.
- The per-molecular-dynamics-step count ("where the links are loaded once per process, the same repair costs nothing
  measurable"): *confirmed*, consistent with the new observation.
- The build-time-guard bullet: *confirmed*, unchanged.
- `software/milc/development.md` (the env-gated flush as its recorded instance): *confirmed*, unchanged.

## 2026-10-28 — Two-comparison rule: the production comparison can remove a crossover outright

`conventions/measurement.md`, "When a constraint bars a candidate from its rival's best placement": a second recorded
case is added. In it the matched comparison had a crossover at every operating point. The production comparison was
dominated at some of them, because the constrained candidate's recurring cost alone exceeded its rival's. Elsewhere it
moved up several-fold, while the elapsed-time crossover stayed small. The rule added: check dominance per operating
point before reporting a crossover, and name the objective. Source: one operator campaign (staggered multigrid at a
memory-floor placement against plain CG at its own placement, Perlmutter A100-40), captured in ordinary use. **Class
decision:** the crossover values, cost ratios and node-second ratios behind it are measurements on one ensemble, a class
the operator has not cleared, so none is stated. The class record is kept in the working directory.

**Reconciliation.** Searched for `dominat` across `conventions/`, `software/quda/solvers/`, `playbooks/` and `modes/`.
- `software/quda/solvers/staggered-solver-selection.md` ("a candidate has both greater setup and no lower recurring
  cost, it is dominated"; decision gate 5): *confirmed*. The new sentence applies that definition per operating point.
- `playbooks/tune-solver.md` stop rule ("dominated in both one-time and recurring cost"): *confirmed*.
- The existing first recorded case and the four rules beneath it: *confirmed*, unchanged.
- The regime vocabulary (setup-dominated, mixed, throughput-dominated): *confirmed*. It is a different sense of the word.

## 2026-10-28 — Campaign records: stamp from the clock

`conventions/campaign-records.md`, "Keep the records true", gains: stamp a record from the clock in the step that writes
it, and correct a wrong stamp with a note. Mechanism: an agent has no sense of elapsed time, so an estimated or rounded
stamp can postdate later records and silently reorder an append-only history. `[observed]` once, in an operator campaign:
an estimated stamp about fifteen minutes ahead of the clock placed an analysis step after the study closure that
followed it; it was found by reading the clock and corrected with a note.

**Reconciliation.** Searched for `timestamp`, `stamp`, `stamped` and `UTC` across `conventions/`, `modes/` and
`playbooks/`.
- `modes/production.md` ("use unambiguous timestamps, preferably UTC"): *confirmed*. It concerns the format; the new
  sentence concerns the source of the value.
- `conventions/batch-scripts.md` (sampler period from the samples' own timestamps) and `conventions/profile-metrics.md`
  (rank clock alignment): *confirmed*. These are instrument timestamps, a different object.
- The phase-timeline stamper references: a different object (job-written markers).

## 2026-10-28 — QUDA test-harness blind spots, from a pull-request review

`software/quda/development.md` gains "Know what QUDA's own tests cannot see": RELEASE tests build
with `-w`; `GaugeField::raw_pointer()` returns one static array for pointer-array orders, which made
`compare_link` self-compare since `13eb7e1d9`; and `computeLinkOrderedOuterProduct` wraps within
the local volume, so it is a valid reference on one rank only and forced single-rank partitioning
cannot expose that. All three are `develop` facts read at `00c7ef33d` and unchanged at `e75ee8835`.
They were found while reviewing lattice/quda#1662, which only exposed them: nothing in the section
depends on that branch. The boundary-site failure was observed once, at 2 and 4 ranks on one node;
the figures and reproducers stay in the operator's review workspace. `load_when` now names reviewing
a change, the situation in which these were needed. Drift triage on the leaf against `e75ee8835`:
0 leaves to review.

**Reconciliation.** Searched `software/quda/`, `modes/debugging.md`, `conventions/diagnostic-rigs.md`
and `conventions/code-changes.md` for `-Wall`, `Wextra`, `raw_pointer`, `compare_link`,
`host reference`, `--partition` and `forced partition`.
- `modes/debugging.md` step 7 (treat compiler warnings as root causes): *confirmed*. The new
  bullet says where a RELEASE build hides them.
- `modes/debugging.md` step 4 (a host reference as an independent oracle): *confirmed*. The new
  bullet bounds one such oracle to a single rank.
- `development.md`, "Select the dimensions…" bullet (a non-degenerate partition in which the
  communication must occur): *confirmed*. Forced single-rank partitioning is the degenerate case
  it already excludes.
- `software/quda/internals/device-memory-pool.md` (`--partition 14` on one GPU): *confirmed*. That
  use measures memory, not correctness against a host reference.
- No other statement on these objects was found.

## 2026-10-29 — Horizon GPU memory mode (CDMM vs NUMA) and the CG slowdown under NUMA balancing

`machines/horizon/notes.md` gains a section, "Check each board's GPU memory mode before timing", and its host-memory
paragraph now names the layout it describes as NUMA mode. `machines/horizon/incidents/` gains its fourth entry,
`2026-10-27-cg-drift-under-numa-balancing-cdmm.md`. Intake: inbox entries `38e118d2` (incident, revision 2) and
`df71f503` (machine note) promoted. `6c956da0` (revision 1, superseded by `38e118d2`) discarded: it attributed a 2×
speedup to the node set, before the maintenance and the change in node configuration were known.

**Evidence.**
- *CDMM-mode pair:* one 27-board job, default policy against `numactl --localalloc`, the policy the only variable.
  - The default policy rose +30 % per iteration within the process; `--localalloc` was flat.
  - The knob was confirmed by per-rank `numactl --show` and per-node PTE updates.
  - Every rank's `Mems_allowed_list` was `0-1`, and every node ran driver 615.71.09.
- *Earlier rig jobs:* the same rise on other node sets (+23–39 %). They ran driver 615.71.09 on every node; their
  memory layout was not recorded.
- *NUMA-mode pair:* one 144-board job, the first after a site maintenance. Every rank showed `0-2,10,18,26`, and the
  batch node ran driver 610.57.04.
  - No CG rise (+3.0 %).
  - `--localalloc` was still cheaper (CG 0.93×, multigrid solve 0.78×, setup 0.88×).
  - About 2× faster than the same work before the maintenance, with identical work counts.
- *The same 27-board case on NUMA-mode boards*, reconciled before commit. This was the first job to read the driver
  files: `numa` and `N` on 27/27 boards, driver 610.57.04, and all 26 thermal zones per board `disabled`.
  - The default policy rose +3.3 %; `--localalloc` was flat, at 0.96× (unresolved by its frozen rule).
  - Otherwise the speed matched healthy pre-maintenance jobs at that placement. So the 144-board 2× is not a general NUMA-mode
    speedup, and the draft's "MILC/QUDA ran about 2× faster once boards moved to NUMA mode" was rewritten before commit.
  - `/sys/devices/system/node/online` reads `0-33` in NUMA mode, so it is not a mode signature. The section says so.
- *Labels:* the incident is `observed`. The section's mode readings are `[observed]` for the `Mems_allowed_list`
  signature and for the NUMA-mode driver-file readings. The CDMM-mode driver-file readings remain the site's description.
  Open: which of memory mode, driver and thermal setting removed the slowdown, and what made the large pre-maintenance
  jobs about 2× slow.

**Not admitted.**
- Any claim that the memory mode alone caused the speedup, or that it removed the slowdown: the driver changed with it,
  and the thermal state was never recorded before.
- Any claim that NUMA mode makes MILC/QUDA about 2× faster in general: at 27 boards it did not.
- An *empirical* rule to launch with `--localalloc`: two pairs, and on NUMA-mode boards no floor under its benefit.
  The operator then set it as policy, on 2026-10-29: "until further notice, and unless specifically testing the effect
  of this flag, --localalloc should be used by default in all future milc and/or quda runs on horizon". It is admitted as
  `[operator]` in `machines/horizon/notes.md`, "Launch MPI deliberately", and the incident points there.
- Absolute per-iteration timings and the per-solve sequences (class decision below).

**Class decision.** The operator decided, on 2026-10-29:
- dimensionless ratios only for solve timings on the two ensembles, which are not named;
- site staff's memory-mode and thermal-zone guidance may be published, attributed generically and not quoted.

The record is kept in the working directory. Left out: job identifiers, node and rack names, the account, the ensembles' names and spacings, the campaign's
predictions.

**Reconciliation.** Searched `numa_balancing`, `NUMA balancing`, `localalloc`, `CDMM`, `CoherentGPUMemoryMode`,
`uvm_disable_sam`, `thermal_zone`, `thermal zone`, `nodes 2, 10`, `2,10,18,26`, `Mems_allowed`, `membind` and
`--interleave` across `software/`, `conventions/`, `machines/`, `playbooks/`, `modes/` and `tools/`.

`machines/horizon/notes.md`:
- "A board has about 957 GiB of host memory … nodes 2, 10, 18 and 26": *amended*. It is NUMA mode's layout; a sentence
  says so and points to the new section. Its figures are unchanged.
- "Page cache left on one NUMA node …", the kernel-settings list with `kernel.numa_balancing` 1: *confirmed*. The value
  was read again on every node of both new jobs.

Elsewhere:
- `machines/horizon/incidents/2026-10-27-pyfm-contract-swapped-under-page-cache.md` (an `--interleave=0,1` single
  process): *confirmed*, a different object (reclaim under page cache, not balancing scans).
- `tools/horizon-gb200-bind.sh` (`numactl --membind`, and its note that `Mems_allowed` shows the cpuset, not numactl's
  policy): *confirmed*. The incident uses `numactl --show` for the policy and `Mems_allowed_list` only for the layout. It
  notes `[inferred]` that `--membind` is also an explicit policy; not measured.
- `machines/horizon/incidents/2026-10-26-whole-job-slow-on-failed-reset-nodes.md` (a whole job 20–30× slow): *confirmed*,
  a different object (failed GPU resets). Its date falls before the maintenance, on boards of unrecorded mode.
- `conventions/batch-scripts.md`, "CPU cores, host memory and the network interface: bind them": *confirmed*. An
  explicit memory policy is such a binding.
- `machines/horizon/notes.md`, "Launch MPI deliberately" (`ibrun` placement, `OPENMPI_AFFINITY`, the srun wrapper):
  *amended*. The operator's `--localalloc` default is added, with a warning not to wrap `tools/horizon-gb200-bind.sh`,
  whose inner `--membind` would replace it. The existing statements are confirmed.
- `software/quda/runtime-environment.md`: *confirmed*. It owns environment variables and says nothing about memory
  policy. A launch-line policy for one machine belongs in that machine's notes.
- No other statement on these objects was found.

## 2026-10-29 — Horizon: clock-event bit 0x400 gone after the maintenance; drain timing as evidence

`machines/horizon/notes.md` gains a paragraph in "Check each board's GPU memory mode before timing" on clock-event bit
`0x400`, and its last source line now names the memory-mode audits and clock telemetry. The failed-reset incident gains a
"what to capture" bullet on reading a drain's timing. Both come from a review of the working project's open candidates
against the post-maintenance jobs.

**Evidence.**
- *0x400:* counted over every campaign job's clock files.
  - Before the maintenance (driver 615.71.09) the bit was present in every 27-board job that sampled clocks per node, on
    0.2–9 % of the samples, and on up to 91 % of one batch node's samples. It was absent in one 2-board job.
  - After it (driver 610.57.04, NUMA mode, all thermal zones `disabled`) the bit was absent: 0 of 59 784 samples from
    three legs on 27 boards, per node, and 0 of 7 637 on a 144-board job's batch node.
  - With the bit set, the SM clock was 0.3–7 % below its maximum.
  - *Labels:* the presence and absence are `reproduced`. The meaning is unidentified. The link to thermal management is
    `[inferred]` from timing.
- *Drains:* two healthy 144-board jobs were each followed by about five GPU-fault drains 2–9 h later, and a 27-board job
  by none. In the incident, the drain came about 1 min after the slow job. *Label:* `observed`, two jobs.

**Not admitted.**
- The working project's candidate of a second, partial occurrence of the incident (one drain 3.5 min after a job whose
  coarsest-eigensolve windows idled): there is still no per-rank timing.
- A claim that `0x400` contributed to the pre-maintenance slowness: the clock effect is far too small.

**Class decision.** Machine telemetry and drain records, with no ensemble numbers. Left out: job identifiers, node and
rack names, the account.

**Reconciliation.** Searched `0x400`, `clocks_event_reasons`, `clock-event`, `throttle`, `sinfo -R`, `drain` and `FAILED
CUDA-STREAM` across `machines/`, `conventions/`, `software/`, `playbooks/`, `modes/` and `tools/`.
- `machines/horizon/notes.md`, the memory-mode section's thermal-zone sentence: *confirmed*. The new paragraph follows it.
- The failed-reset incident's existing `sinfo -R` bullet: *confirmed*. The new bullet qualifies how to read its output.
- `conventions/batch-scripts.md` (run instrumentation, clock and memory monitors): *confirmed*. It names no reason bits.
- `tools/monitor-gpu.sh`: *confirmed*. It samples memory, not clock reasons.
- The failed-reset incident's observation 2, "An unnamed reason bit, `0x400`, appeared on some hosts, as it also does on
  healthy nodes": *amended*. Still true of the pre-maintenance boards, it now notes that the bit has not appeared since
  and points to the notes.
- `machines/perlmutter/communication-defects.md`, `movl $0x400`: an unrelated buffer size, not this object.
- No other statement on these objects was found.

## 2026-10-29 — Group 2 of the working project's candidates: profiling, rig and sandbox method facts

Six edits, from candidates screened in the operator's MG campaign:
- `conventions/profile-capture.md`: export Nsight Systems reports to SQLite on node-local disk.
- `conventions/profile-metrics.md`: a rare per-rank stall shows up as uniform MPI wait, so find its origin; and
  cross-node session anchors are not one clock, so use clock-free arrival observables.
- `conventions/diagnostic-rigs.md`: a teardown marker can fail falsely when the launcher kills an in-step helper.
- `conventions/agent-sandbox.md`: a `ptrace`-denied `strace` writes an empty trace.
- `conventions/batch-scripts.md`: per-node sampling from inside the application step has worked on one machine.
- `machines/horizon/notes.md`: the every-rank Nsight Systems recipe and its costs at 2 and 27 boards.

**Evidence.**
- *Export:* about 1 % in 18 min to VAST `$SCRATCH`, against 49–65 s to node-local `$TMPDIR` and a move. 216 exports. `observed`.
- *Uniform wait:* a 108-rank CG profile with every rank traced. Origin episodes of about 3 ms stalled 12–14 % of
  reductions, and every rank's wait grew +0.63 ms/iter within 1 %. Removed later by excluding NUMA balancing (Horizon
  incident). `observed`.
- *Anchors:* the same capture. End-time spread was 487 µs median with raw anchors and 149 µs with a fitted offset, and
  the last arriver drifted. `observed`.
- *Teardown marker:* a 27-node rig; 13 of 27 node files were truncated in the final census, at a common watchdog
  timestamp. The teardown is `[inferred]` from those.
- *ptrace:* `PTRACE_TRACEME: Operation not permitted` and an empty trace, exposed by a positive control. `observed`.
- *Per-node sampler:* one job moved only the sampler, with no effect beyond a 0.2–0.3 % floor, and several 27-node jobs
  then ran it cleanly. `experiment`.
- *Every-rank recipe:* two jobs (2 and 27 boards). Overhead +14 % and +1.9 % per iteration against untraced legs;
  reports and finalisation measured. `reproduced ×2`.

**Not admitted.**
- The candidate's `pipefail` / `grep -q` SIGPIPE pitfall: general shell behaviour, not LQCD or sandbox knowledge, as with
  the bash `RANDOM` note (ROADMAP settled).
- A node-set health gate as a rig's first leg: it was dry-run tested and passed on healthy nodes, but it has never fired
  on a bad node set, so it is unvalidated. It stays a working-project candidate. The failed-reset incident already
  describes it as a guard that was not triggered.
- Rank MG hierarchies on timing-free counts: deferred. Its counter is a working-directory tool tied to one log format,
  and its timing fit was measured on the pre-maintenance Horizon configuration. A later session should decide whether to
  port the tool.

**Class decision.** Method facts and machine behaviour, with no ensemble numbers. Left out: job identifiers, node names,
paths and the account.

**Reconciliation.** For each object, searched `software/`, `conventions/`, `machines/`, `playbooks/`, `modes/` and `tools/`.
- *Export:* `profile-capture.md`'s export command is *confirmed*; the new paragraph follows it.
  `tools/gpu_profile/detect.py`'s refusal message prints the same command and is *confirmed* (it names no output location).
- *Session anchors:* `profile-capture.md`'s "Nsight Systems records timestamps relative to session start and carries a UTC
  anchor" is *confirmed*: true per rank, and the new text bounds it across nodes. `profile-metrics.md`'s "One clock" bullet
  and end-time gate are *confirmed*; the new paragraph follows them. `tools/gpu_profile/nsys.py`'s anchor reading is
  *confirmed* (per capture).
- *Uniform wait:* `profile-metrics.md`, "One rank's profile is one rank's view", is *confirmed*; the new paragraph is an
  instance of it.
- *Teardown marker:* `diagnostic-rigs.md`'s "a terminal marker the leg writes in its own teardown" is *amended* by the
  following paragraph, which limits it to markers the launcher cannot cut off. `running.md`'s "Prefer a marker the job
  writes itself" (job-level teardown) is *confirmed*, a different object: the batch script's own teardown.
- *ptrace:* `machines/horizon/notes.md`'s Yama `ptrace_scope` sentence is *confirmed*, a different object (compute-node
  kernel policy).
- *Per-node sampling:* `batch-scripts.md`'s "It samples one node" is *amended*. The separate-step arrangement stays
  untested; the in-step one is added with its scope. "Run it as a plain background process, never as a job step" is
  *confirmed*: the in-step sampler creates no step. The failed-reset incident's per-node sampler sentences are
  *confirmed* and are part of the evidence.
- *Every-rank tracing:* the notes' "Trace every rank, or leave `mpi` out of a partial trace" and its XALT section are
  *confirmed*; the new paragraph follows them.
- No other statement on these objects was found.

## 2026-10-29 — Group 3 of the working project's candidates: a decayed /proc statistic; two already resolved

`conventions/diagnostic-rigs.md`, "Reading a sampled resource trace", gains a seventh rule: difference only what is a
counter. A per-process `total_numa_faults` is a decayed statistic.

**Evidence.**
- *Observed:* in a 27-node rig's per-node sampler, deltas of −62 541 and −62 570 over one 145 s window.
- *Source:* Linux v6.12, `kernel/sched/fair.c`, read at the tag:
  - `task_numa_placement()` runs when `numa_scan_seq` has advanced. Per node and fault type it computes
    `diff = membuf − mem / 2`, adds it to `numa_faults[mem]`, and adds it to `total_numa_faults`.
  - `task_numa_free()` zeroes it on its non-final path.

  The compute nodes ran an EL10 6.12 kernel. Vendor backports were not read, so the citation is the upstream baseline.

**Resolved without a change.**
- *Coarsest eigenvectors are single-parity under `direct-pc`:* already in `software/quda/solvers/staggered-multigrid.md`
  since `57194f1`. The working project's status had not recorded it.
- *`--stub` text could not carry a newline:* fixed in dry-run harness 1.7.1 (`shlex.quote` in place of `json.dumps`).
  `tests/test_dry_run_batch_script.py::test_stub_text_is_printed_verbatim` pins it.

**Reconciliation.** Searched `numa_faults`, `vmstat`, `decay`, `counter` and `/proc` across `conventions/`, `machines/`,
`software/`, `playbooks/`, `modes/` and `tools/`.
- `machines/horizon/notes.md`'s kernel-settings list (`kernel.numa_balancing` 1): *confirmed*, a different object.
- The Horizon NUMA-balancing incident uses `numa_pte_updates` deltas from `/proc/vmstat`, which are counters: *confirmed*.
- No other statement on these objects was found.

## 2026-10-29 — Padded-batch MMA stall in blocked staggered MG; GCR cap warning; a harness option; Perlmutter GPU requests

Four facts from a working project's blocked-multigrid studies, staged there and admitted directly in developer mode
at the operator's direction.

- **`staggered-multigrid/diagnostics.md`, new section "A blocked solve plateaus a few `1e-8` above the one-RHS trace"**
  (anchor `padded-batch-stall`), with one-line pointers from `staggered-multigrid.md` (beside `QUDA_MULTIGRID_MRHS_LIST`)
  and `milc/applications/ks-spectrum.md` (the `multicolorsource` heads-up). Stale padding in cached MMA temporaries sets
  the half-precision coarse halo scale. Workaround production-verified once; upstream fix lattice/quda#1666 verified on a
  one-node reproducer only.
- **`diagnostics.md` extraction contract, new bullet:** count capped coarse solves from the printed iteration count, not
  from GCR's `Exceeded maximum iterations` warning, which tests the iterations since the last update.
- **`quda/development.md`:** `--mg-eig-save-prec` cannot be passed to the test harness.
- **`machines/perlmutter/notes.md` and `playbooks/build-lqcd-stack.md` section 4:** request GPUs on the allocation and the
  step; check before creating a build directory. `[empirical]`, one observation.

**Evidence.** Source read at QUDA `00c7ef33d`: `lib/multigrid.in.hpp` (`create_color_spinor_copy` takes a
`getFieldTmp` cached field), `include/field_cache.h` (key is volume and aux strings), `lib/dslash_coarse.in.cpp`
(forward transpose of the real columns only), `lib/milc_interface_internal.cpp:133-134` (SVD batch `16` or `1` by
divisibility), `lib/inv_gcr_quda.cpp` (warning tests `k`, reset after every update),
`tests/utils/command_line_params.cpp` (transform chained onto a per-level option). Runtime: the working project's
native reproducer (SVD batch 1 cures width 15, batch 8 breaks width 6), its production verification of the deflation-count
workaround, and a same-job old/patched comparison of #1666. The staged text said MILC sets the SVD batch; the source shows
QUDA's MILC interface does, and the admitted text says so. `upstream-drift` on `diagnostics.md` and `development.md`
against `00c7ef33d`: 0 leaves to review; `observed_on` left unchanged on both.

**Reconciliation.** Searched `compute_evals_batch_size`, `n_vec_batch`, `MRHS_LIST`, `Exceeded maximum`, `save-prec`,
`gpus-per`, `nvidia-smi` and GPU visibility across `software/`, `machines/`, `conventions/` and `playbooks/`.
- `internals/staggered-mg-setup-allocation.md`, "The setup batch width is 16 or 1": *confirmed*; the new section's inferred
  near-null filler rests on it.
- `internals/milc-deflation-space.md` "Batching" and `internals/device-memory-pool.md` "`computeEvals` grows the
  eigenvector array": *confirmed*, a different object (MILC's own deflation path and memory growth, not MG coarsest SVD
  batching).
- `staggered-multigrid.md`'s `QUDA_MULTIGRID_MRHS_LIST` paragraph: *confirmed*; pointer added.
- `tools/quda-mg-observables.py` matches the cap warning into a per-level counter that no output field reads: *confirmed*
  harmless; no field changes.
- `conventions/batch-scripts.md`, "the scheduler did not constrain devices" on another machine: *confirmed*, a different
  machine and launch policy. The Perlmutter stack notes' `--gpus-per-task=1` launch lines: *confirmed*, consistent.
- `machines/perlmutter/notes.md`, "reconcile the declared node type with accelerator telemetry": *confirmed*.
- No other statement on these objects was found.

**Not admitted.** The working project's gain measurements for blocked widths (ensemble-scoped timings), and its finding
that a width-1 residual history is not bit-reproducible run to run on its rig (one non-like-for-like comparison).

## 2026-10-29 — Horizon: free in NUMA mode, the lost-node hold, and newest-match pgrep

Developer mode, operator-approved diff. Three candidates from the working project's reconciliation of one
162-board HadronsMILC LMI job that ended in a node failure, after the site maintenance. Machine figures are
published under the operator's class decision of 2026-10-28; no ensemble or physics figure is included.

- **`machines/horizon/notes.md`, host memory, new paragraph:** in NUMA mode `free` counts the GPUs' allocations as
  used, and `free` used minus each GPU's `memory.used` still reads about 32 GiB above NUMA nodes 0 and 1. Sample host
  memory as `MemTotal` − `MemFree` of nodes 0 and 1 from sysfs. Summary clause added.
- **`machines/horizon/notes.md`, "A lost node ends the whole job", new paragraph:** Slurm declares a node down only
  after `SlurmdTimeout` (600 s here), so a lost node holds the whole allocation for at least ten minutes. Date the
  failure from per-node telemetry and the application's last line.
- **`conventions/diagnostic-rigs.md`, "Sampling a process by name", new paragraph:** `pgrep -n -f` returns the newest
  match, which is a wrapper's forked helper rather than the `exec`'d application. Anchor the pattern to the start of
  the command line. `observations` 16 → 17; limits sentence added.

**Evidence.**
- Host memory `[observed]`, one batch node, one job, hundreds of samples per phase: `free` used about 776,600 MiB
  during the Lanczos while nodes 0 and 1 used 59,755–66,233 MiB and each GPU held about 169,600–169,850 MiB. The
  `free`-minus-GPUs residual was about 32 GiB in every phase (peak 141,777 against 110,244 MiB). Mechanism of the
  "used" count inferred from the existing NUMA-mode statement; the residual is unexplained and the text says so.
  The sysfs path was confirmed on a login node.
- Lost node: `SlurmdTimeout = 600 sec` from the live `scontrol show config` and `slurm.conf(5)`; `[observed]` once,
  the dead node's clock sampler's last sample (normal clocks and temperatures) and the application's last log line
  819 s before the cancellation, while the other 161 nodes kept sampling to within seconds of it. The ~220 s beyond the
  timeout (ping cadence or detection granularity) is not established, so the text says "at least".
- pgrep `[experiment]`: in the job, the sampler's unanchored pattern selected a 2.9 MB shell (the per-rank clock
  wrapper's watchdog subshell) for the whole run; offline, with only the pattern varied against a decoy forked the
  same way, the unanchored pattern selected the decoy and `^<exe> ` selected the `exec`'d process. Mechanism: procps
  `-f` and `-n` semantics, and `exec` keeping the wrapper's pid and start time.

**Reconciliation.** Searched `free`, `MemFree`, `meminfo`, `SlurmdTimeout`, `NODE FAILURE`, `pgrep` and
`exec` across `machines/`, `conventions/`, `software/` and `playbooks/`.
- `machines/horizon/notes.md`, "A board has about 957 GiB of host memory, and `free` also counts the GPUs' memory …
  do not budget from `free`": *confirmed*; extended from the total to the "used" figure.
- `machines/horizon/notes.md`, "Check each board's GPU memory mode before timing": *confirmed*, unchanged.
- `machines/horizon/notes.md`, "A lost node ends the whole job" `[reproduced ×3]`: *confirmed*; extended with the
  hold time.
- `conventions/diagnostic-rigs.md`, "Sampling a process by name" (fifteen-character truncation): *confirmed*;
  extended with the newest-match failure.
- `conventions/batch-scripts.md`, the per-rank wrapper with a watchdog: *confirmed*, unchanged; it is the arrangement
  that creates the decoy, and the new paragraph names the fix on the sampler side.
- No other statement on these objects was found.

**Not admitted.** Bitwise-equal eigenvalues under the HAN exclusion (cause not established); a transient HDF5 write
slowdown (one episode, no mechanism); a 1.15× per-solve slowdown on two sources (three causes confounded).

## 2026-10-29 — MRHS-MG width memory on `00c7ef33d`: no activation term; predict from a measured width-1 run

**Change** (`software/quda/solvers/staggered-memory.md`, "MRHS-MG: marginal slope only"). The unexplained `5467.3 MiB`
width-1 → width-2 term is scoped to build `7519b9dcf`. A new `[observed]` paragraph records that on `00c7ef33d`, for the
matched four-level topology at 48 Perlmutter A100-40 nodes, loading all levels from single-file banks, the QUDA device
counter rose linearly from the measured width-1 value (`22276.6` → `25387.4` → `29993.5` MiB at widths 1/3/6;
`1555`/`1543` MiB per extra RHS from width 1, `1535` from 3 to 6, 4–5 % above the source slope) with no fixed step, and
that the width-1 counter sat `5.8` GiB above `mg-fit`'s phase D (`15.99` GiB). A planning rule follows: a width-`w`
run is the measured width-1 high-water in the same mode, hierarchy, build and placement plus `(w − 1)` × the source
inventory, compared as whole-device on ordinal 0; never start from phase D (a floor) or phase A (carries setup workspace
a loading run lacks).

**Evidence.** `[observed]`, one hierarchy, one build, one placement, in the operator's screened tuning records (descriptive
source already in the leaf's `sources`). Fact class (device-memory counters of QUDA runs on a MILC ensemble) cleared by
the operator for this entry, 2026-10-29. Mechanism: the slope is source-exact; phase D as a floor follows from the
pool mechanism the leaf already states; the absence of the activation term has no mechanism and is labelled observed.

**Reconciliation.** Searched `MRHS`, `multi-RHS`, `active RHS`, `5467`, `1475`, `marginal slope`, `width` across
`software/quda/`, `tools/quda-staggered-memory.py` and `tests/`.
- `staggered-memory.md` "MRHS-MG": the `1475.1875` MiB slope and the `7519b9dcf` `1481.4` pair — *confirmed*, unchanged.
- Same section, the `5467.3 MiB` activation term — *amended*: scoped to `7519b9dcf`, owner still unresolved
  (the strings `tests/test_slice5_stage5_guidance.py` asserts are kept).
- Same section, "no MRHS-MG width option … measure the complete high-water" — *confirmed*, restated after the rule.
- `staggered-memory.md` phase-D section ("D is a lower bound on the post-setup footprint") — *confirmed*; the new
  observation is an instance of it.
- `staggered-memory.md` "A loading run and a generating run are not the same capacity problem" — *confirmed*.
- `staggered-multigrid/tuning.md:444` ("an absolute width model that does not exist") — *confirmed*, unchanged.
- `software/quda/README.md:62` ("a narrow marginal field slope, not an absolute") — *confirmed*, unchanged.
- `tools/quda-staggered-memory.py` (no MRHS-MG option; phase D reported, not folded) — unchanged.

**Not admitted.** A width-6 / width-9 prediction for a 0.042 fm, 216-node hierarchy made from this rule (a prediction,
not an observation; to be checked when that run returns).

## 2026-10-29 — Padded-batch stall: lattice/quda#1666 merged; the section is version-scoped

**Change** (`software/quda/solvers/staggered-multigrid/diagnostics.md`, padded-batch stall). As the section itself
required on merge: #1666 merged into `develop` on 2026-10-29 as `2e7dd818` (fix commit `de61c2935`, the PR head the
one-node reproducer had verified); the section now describes QUDA through `00c7ef33d` and `develop` before `2e7dd818`.
"Not claimed" adds that the merged fix has not yet been observed removing the stall in a production MILC run.

**Evidence.** The merge state, date and commits from the GitHub API for the public PR (checked 2026-10-29). The
`00c7ef33d...develop` comparison is 27 commits ahead, 0 behind; only `de61c2935` touches the staggered-MG path.

**Reconciliation.** Searched `#1664`, `#1666`, `padded`, `padding`, `stall`, `MRHS_LIST` across `software/quda/`.
- `staggered-multigrid.md` ("A batch padded up to an instantiated width can stall at QUDA `00c7ef33d`") — *confirmed*,
  already version-scoped, unchanged.
- `diagnostics.md` workarounds (`nvec 3` not a multiple of 16; widths `<= 8`; MMA off) — *confirmed*, unchanged; they
  apply to the scoped commits.
- No other statement on this object was found.

## 2026-10-29 — Intel memory monitor: mawk held the live xpu-smi stream unread

**Change** (`tools/xpu-smi-memory-rows.sh`, `join_rows`). When `awk` is mawk, the filter now runs as
`awk -W interactive`; any other awk is unchanged. Detection is `case "$(awk -W version 2>&1)"`, not a pipe into
`grep -q`, because the script runs under `set -o pipefail` and an early-exiting `grep` could make the test report
failure on a match.

**Evidence** `[experiment]`. `tests/test_intel_gpu_telemetry.py` failed two tests on a workstation whose `awk` is mawk
1.3.4 (no gawk installed), and on an untouched copy of HEAD as well: the streaming monitor wrote only its start line.
With the test's fake `xpu-smi` streaming at 1 s and `timeout` signalling the whole process group, plain `mawk` printed
0 rows in 2.5 s and `mawk -W interactive` printed 19. Fed the same stream with a clean end of input, both printed 19.
Mechanism: mawk reads a non-interactive input in blocks and processes it only when a block fills or input ends; the
filter's `fflush()` governs output only. A sample is a few hundred bytes, so rows waited inside mawk and died with it
when the monitor was stopped. After the change the module passes 13/13 here.

**Reconciliation.** Searched `xpu-smi`, `monitor-gpu`, `mawk`, `gawk`, `awk` across `machines/`, `conventions/`,
`software/` and `tools/`.
- `machines/aurora/notes.md`, the monitor "streams: at a 1 s interval it achieved a 1 s period" `[observed]` —
  *confirmed*, unchanged: consistent with an awk there that processes pipe input as it arrives; Aurora's `awk` was
  not checked from here.
- `conventions/batch-scripts.md`, `intel` monitor "whose one parse of `xpu-smi` is `tools/xpu-smi-memory-rows.sh`" —
  *confirmed*, unchanged.
- The NVIDIA path of `tools/monitor-gpu.sh` and `tools/gpu-memory-sampler.sh` run awk on one-shot output per poll,
  which always ends: not affected, unchanged.
- No other statement on this object was found.

## 2026-10-29 — Tunecache header mismatch aborts; it is never a cold start

**Change** (`software/quda/internals/autotuning.md`, "An absent cache and an empty one are not the same file"). One
paragraph: a present cache whose header differs from the running library aborts through `errorQuda`, so "rejection"
means a failed process; a cache copied across a rebuild costs the step unless removed or waived; a new-build launcher
should make its cold state explicit and refuse an inherited `QUDA_TUNE_VERSION_CHECK`. Source line range added.

**Evidence** `[source]`. `lib/tune.cpp` `loadTuneCache` read at `b6998853f`, `00c7ef33d` and `2e7dd818`: identical
comparisons, each followed by `errorQuda`. Prompted by an operator campaign that moved to `2e7dd818` and had to start
cold because every cache it held was written by `00c7ef33d`.

**Reconciliation.** Searched `QUDA_TUNE_VERSION_CHECK`, `tunecache`, `version`, `reject`, `cold` across `software/quda/`,
`machines/` and `conventions/`.
- `autotuning.md` opening ("Treat QUDA's Git-version rejection as a conservative screen") — *confirmed*, unchanged; the
  new paragraph defines what rejection costs.
- `autotuning.md` header table and `QUDA_HASH` paragraph ("a header mismatch can reject a harmless comment-only commit";
  "a cache tuned by one is rejected by the other") — *confirmed*, unchanged.
- `autotuning.md` "Setting `QUDA_TUNE_VERSION_CHECK=0` disables all three header comparisons" and the controlled
  workflow's step 4 — *confirmed*, unchanged.
- `autotuning.md` absent-versus-empty paragraph — *confirmed*; the new paragraph extends it.
- `machines/perlmutter/communication-defects.md` ("`QUDA_TUNE_VERSION_CHECK=0` in a submit script will silently reuse
  a cache written under the newer toolchain") — *confirmed*, unchanged: consistent, the override is what turns the abort
  into silent reuse.
- No other statement on this object was found.

## 2026-10-29 — Staggered MG: `block_solver_batch_size` sets the blocked width; the CG width does not use it

**Change.** `software/quda/solvers/staggered-multigrid.md`, "Build and stack requirements": one paragraph — the MG
parameter file's `block_solver_batch_size` batches a multi-source set (`-1`, the default, is the whole set); the
single-source entry point passes one source, so a file tuned on one-RHS solves can carry `1` unnoticed and then unblock
a `multicolorsource` set. Three source lines added. `software/quda/solvers/staggered-memory.md`, plain-CG active width:
**amended** — it said `w` "is the active MILC `block_solver_batch_size`"; that key is in the MG parameter file and is
read only by `qudaInvertMsrcMG`, while `qudaInvertMsrc` (CG) takes the call's `num_src` with no batching.

**Evidence** `[source]`. `lib/milc_interface.cpp` (`qudaInvertMG`, `qudaInvertMsrcMG`, `qudaInvertMsrc`) and
`include/milc_interface_internal.hpp` at `00c7ef33d` and `2e7dd818`; MILC `6b9b8a06` `generic_ks/d_congrad5_fn_quda.c`
passes the block's `nsrc`. Prompted by an operator campaign whose per-mass MG parameter files, tuned on one-RHS solves,
carried `block_solver_batch_size 1` into a planned width-6 blocked measurement; caught before any run.

**Reconciliation.** Searched `block_solver_batch_size`, `batch size`, `batch_size` across `software/` and `machines/`.
- `staggered-multigrid.md` ("multi-source batch size" among the file's controls; "right-hand-side batch size" among the
  tunables; "batch size" in the memory and recorded-items lists) — *confirmed*, unchanged.
- `software/milc/internals/staggered-inverter-types.md` ("`block_solver_batch_size` does not apply on that path", the
  one-mass multimass set) — *confirmed*, unchanged: on that path the call carries one source, so the value has no effect.
- `staggered-memory.md` plain-CG `w` — *amended*, above. Its MRHS-MG section speaks of active RHS, not the key —
  *confirmed*, unchanged.
- `software/quda/internals/milc-deflation-space.md` and `device-memory-pool.md` concern the eigensolver's batch, a
  different key — not affected.
- No other statement on this object was found.

## 2026-10-29 — Batch scripts: stop the GPU monitor before teardown reads its file

**Change** (`conventions/batch-scripts.md`, "Run it as a plain background process"). One paragraph: the `EXIT` trap fires
after the script's last line, so a teardown that copies, hashes or parses the telemetry file must first `kill` and `wait`
the monitor; the trap stays for paths that never reach teardown.

**Evidence** `[observed]` once, mechanism clear. In an operator campaign's dry run (the shipped harness, stand-in inputs,
stubbed `sleep`), a launcher derived from an earlier campaign's hardened template — every copy verified by size and
sha256 — recorded `copy_failed` on the telemetry file and set the job's exit status to failure on an otherwise clean
run. With the monitor killed and reaped before the copy, the same run passed. The earlier template had run on the
machine at a 5 s interval with matching copies; the new launcher samples at 2 s.

**Reconciliation.** Searched `monitor`, `trap`, `kill`, `telemetry`, `copy` across `conventions/` and `tools/`.
- `batch-scripts.md` snippet `trap 'kill "$monitor" 2>/dev/null || true' EXIT` — *confirmed*, unchanged; the paragraph
  says to keep it.
- `batch-scripts.md` "It dies with the job ... the `trap` above covers an ordinary exit" — *confirmed*, unchanged: it is
  about the monitor not outliving the job, which still holds.
- `batch-scripts.md` "Presence is not periodicity ... Confirm the output exists and spans the run" — *confirmed*,
  unchanged.
- `tools/monitor-gpu.sh` and `tools/extract-gpu-telemetry.py` — not affected; the reader runs after the job.
- No other statement on this object was found.

## 2026-10-30 — Grid reductions and allocation cache; Horizon NUMA-mode device memory; LMI convention change; cross-build comparison rule

**Changes** (one batch, seven fact classes; operator: "let's do them all. these numbers are publishable", which is the
class decision for the measured figures below):
1. `software/grid/solvers/staggered.md`, new section "Scalar global sums are point-to-point plus a broadcast, not
   `MPI_Allreduce`" `[source]`, upstream and fork.
2. `software/grid/runtime-environment.md`, new subsection "The freed-block cache is small for a workflow that cycles
   many fields": cache sizes, `GRID_ALLOC_NCACHE_*` and their range, `--log Memory` lines `[source]`; device
   allocation as an implicit synchronisation point `[docs]`; per-solve miss counts and the 64-entry result
   `[observed]`; the slowest-rank hypothesis `[inferred]`.
3. `machines/horizon/notes.md`, memory-mode section, new subsection "Device memory and allocation on NUMA-mode boards",
   and the incident `incidents/2026-10-30-occasional-slow-cudamalloc-cudafree.md` `[observed]`.
4. `conventions/measurement.md`, new section "Judge a cross-build output difference against the statistical error".
5. `software/hadronsmilc/applications/lmi.md`, Conventions: the vector-correlator convention change across the module
   rename `[reproduced ×2]`, and one paragraph in the global-sum section pointing to change 1.
6. `software/hadrons/README.md`, new section "The module order is random unless a schedule file is loaded" `[source]`,
   with one observation.
7. `machines/horizon/notes.md`, "Launch MPI deliberately": the stale "Multi-node `srun` launches were not tested" line
   replaced; HAN section: the "not compared" list and the "no application run with HAN excluded" bullet amended.

**Evidence.** An operator campaign running the HadronsMILC LMI workflow on 162 gpu-gb200 boards across the site
maintenance, with a repetition after it, three single-board microbenchmark jobs (CUDA primitives, device fill, a Grid
reproducer of the mixed-precision solve chain on 1 and 2 boards), and the comparison of its outputs with a
pre-rename reference at the same random sources. Grid and Hadrons source read at the pinned fork commits and compared
with upstream `develop` (Grid 3232b438f, Hadrons 1d64626aa): the cited files are identical upstream or, where the file
differs (`Communicator_mpi3.cc`, `configure.ac`, Hadrons `Application.cpp`, `VirtualMachine.cpp`), the cited code was
checked there line by line.

**Reconciliation.** Searched `HAN`, `small reductions`, `allreduce`, `GlobalSum`, `MPI_Bcast`, `GRID_ALLOC`,
`MemoryManager`, `cache`, `--log`, `NUMA mode`, `CDMM`, `cudaMalloc`, `inner tolerance`, `convention`, `conj`,
`schedule`, `srun` across `software/grid/`, `software/hadrons/`, `software/hadronsmilc/`, `machines/horizon/` and
`conventions/measurement.md`.
- `machines/horizon/notes.md` HAN section, "Small, latency-bound reductions … HAN against `tuned` has not been compared"
  — *amended*: scoped to MILC/QUDA, with the Grid path and the Lanczos per-vector cost added beneath it.
- `machines/horizon/notes.md` HAN section, "The rest of a job that excludes HAN … No application run with HAN excluded
  has been measured" — *amended*: replaced by the measured run.
- `machines/horizon/notes.md` HAN section, "The setting covers every collective the process makes" — *confirmed*.
- `machines/horizon/notes.md` frontmatter `summary` (HAN and memory-mode clauses) — *amended*.
- `machines/horizon/notes.md` memory-mode section, "So NUMA mode is not shown to make MILC/QUDA faster in general" —
  *confirmed*; the new Grid paragraph states the Grid case separately.
- `machines/horizon/notes.md` "Multi-node `srun` launches were not tested" — *amended* (stale since 2026-10-23).
- `software/hadronsmilc/applications/lmi.md` global-sum section, "An MPI setting chosen for this step applies to every
  collective in the process, the Lanczos and the solves included" — *confirmed*, with the Grid path added after it.
- `software/hadronsmilc/applications/lmi.md` Conventions, mixed-precision CG `max(residual, 1e-7)` — *confirmed*,
  unchanged; it explains the inner-tolerance difference against the pre-rename reference, which is why the reference
  comparison is stated at solver precision.
- `software/hadronsmilc/applications/lmi.md` Conventions, "Correlator outputs are written per source time" —
  *confirmed*; the convention bullet follows it.
- `software/grid/runtime-environment.md` device memory item 3, "a cache of recently freed blocks (default 8 large,
  16 small; `GRID_ALLOC_NCACHE_*`)" — *amended*: points to the new subsection; the values are unchanged.
- `software/grid/runtime-environment.md` "lower `--device-mem` when memory is tight" — *confirmed*; the new
  subsection's headroom note is consistent with it.
- `software/grid/solvers/staggered.md` MPCG, "An inner tolerance tighter than 1e-7 costs iterations without accuracy"
  — *confirmed*, unchanged.
- `software/hadrons/README.md` — no earlier statement on scheduling was found.
- `conventions/measurement.md` "Compare two implementations on a ladder" — *confirmed*; the new section is about the
  statistical yardstick, not the convergence ladder, and sits after it.
- No other statement on these objects was found.

**Not admitted, and why.** The `GRID_ALLOC_NCACHE_LARGE=64` setting is not written as advice: the at-scale effect is
untested. The operator will test it when production starts; until then the leaf states the observation and the
hypothesis only. The vector-convention bullet does not name the reference campaign, and its HadronsMILC commit is
recorded as unknown.

## 2026-10-30 — QUDA tunecache keys as a multi-rank partition marker

`software/quda/development.md`, "Match validation to the impact": the bullet that asks a distributed
change to retain a marker that its communication occurred gains the marker QUDA already writes. The
`topo=` field of ghost-pack and dslash-policy keys is the rank grid; the `comm=` field is the set of
partitioned dimensions, real or forced, so forcing only adds bits and the AND of a leg's masks is a
lower bound on what it split, except for keys written through the override path. Mechanism read from
`develop` `2e7dd8189` `[source]`; the 1-, 2- and 4-rank signature observed once on one DeltaAI GH200
node `[observed]`, from QUDA's own tests at a test-only pull-request head whose diff touches no
`lib/` or `include/` file, so nothing here depends on that branch. Promoted from the user-mode inbox
proposal `20261030T142137Z-deltaai-0f08c295-…`, which this removes. The proposal led with the `comm=`
AND rule; reading the key writers before writing found `topo=`, the direct marker, which the leaf now
leads with and the proposal did not mention. Leaf `observed_on` is left at `00c7ef33d`: the leaf was
not re-read at the new commit, and its drift worklist (one moved citation, in
`hisq_force_reference.cpp`) is untouched.

**Reconciliation.** Searched `software/quda/`, `conventions/`, `modes/` and `machines/deltaai/` for
`commDim`, `comm=`, `topo=`, `marker or event`, `assert the placement`, `non-degenerate partition`,
`forced partition` and `--partition`.
- `development.md`, "Select the dimensions…" bullet ("retain a marker or event count"): *confirmed*;
  the new text supplies the marker.
- `development.md`, "validate any change to a device-side communication path with at least two
  ranks sharing a node … assert the placement from inside the job": *confirmed*; the new text says
  the tunecache fields do not record ranks per node, so they do not replace the in-job probe.
- `development.md`, "A single-rank run with forced partitioning (`--partition`) cannot show this":
  *confirmed*; the `comm=0000` and `topo=1111` signature is how such a run reads.
- `runtime-environment.md`, `tools/quda-tunecache-policies.py` reads the policy rows' `commDim`
  masks, and QUDA stamps `gdr=1` on a `commDim=0000` policy: *confirmed*; `commDim` is a different
  field from `comm=` and `topo=`, which the new text says.
- `internals/device-memory-pool.md`, `--partition 14` "so that Y, Z and T communicate as if
  partitioned": *confirmed*; consistent with forcing setting `comm=` bits.
- `conventions/measurement.md`, "a forced partition": a different object (timer partition terms).

## 2026-10-30 — Staggered MG: negative `<r,r>` is a pipelined-CG recurrence artefact; `dagger_approximation` semantics; setup streams above `setup_tol`

Developer mode (operator). Evidence: QUDA source at `ba501e4f8` and the operator's screened tuning records.

- **`staggered-multigrid/diagnostics.md`, "Negative `<r,r>` lines in batched near-null setup"** (rewritten in
  place; was "… under `dagger_approximation`"). The old section's mechanism, the approximate KD dagger making the
  operator indefinite, was `[inferred]` and is refuted: the lines persisted with `dagger_approximation false`.
  The new mechanism is read at `ba501e4f8` `[source]`: near-null setup forces `pipeline = 4`; the pipelined CG
  prints the recurrence σ, not a norm; its breakdown fallback tests only `sigma[0]`; a forced reliable update
  recomputes true norms before exit. The separately quantised `Y(d)`/`Y(d+4)` coarse links as an amplifier are
  `[inferred]`. Log tests over six runs with the signature and seven traced setups: 73 lines, none at `n = 0`, all
  transient, no measurable iteration cost. The old section's mass, configuration and job dependence is kept,
  scoped to "another build".
- **`staggered-multigrid/diagnostics.md`, "Batched setup streams can finish above `setup_tol`"** (new). The
  stagnation exit and reliable-update trigger use system 0 only `[source]`; 78 of 672 streams finished above
  `setup_tol`, all in batches that took the exit or hit `setup_maxiter` `[reproduced]`.
- **`staggered-multigrid.md`, Hierarchy construction:** what `dagger_approximation` does and that `false` is the
  default in QUDA and the MILC interface `[source]` at `ba501e4f8`. No leaf said so, and the default had been
  mistaken for a special "exact dagger" mode.
- **`conventions/measurement.md`, cross-job determinism:** a second pair at another build with the same tuned
  launch parameters repeated every count exactly `[observed]` once, as the existing candidate mechanism predicts.

Held, not admitted: that `dagger_approximation true` causes cap saturation on the level above the coarsest for one
gauge configuration, and the single-precision bundle's effect. One experiment each on one configuration, with no
clean recurring-cost measurement. Leaf `observed_on` is unchanged for both leaves, because neither was re-read whole
at `ba501e4f8`. The new claims carry that commit inline. `run-upstream-drift` listed neither leaf.

**Reconciliation.** Searched `software/`, `conventions/`, `modes/`, `machines/` for `dagger_approx`, `<r,r>`,
`pipelin`, `residual norm increases`, `preconditioner_precision` and `setup_inv`.
- `diagnostics.md`, old "Negative `<r,r>` lines under `dagger_approximation`": *amended* (rewritten); its
  count observations *confirmed* and rescoped; its "decide health on the outer solve" *confirmed*.
- `diagnostics.md`, "Setup pinned at its ceiling" ("A capped setup does not prove that the requested setup
  tolerance was achieved"): *confirmed*; the new section adds the uncapped early-exit case.
- `diagnostics.md`, observable extraction contract (`Convergence at <N> iterations, n = <j>` is printed whether the
  solve converged or hit its cap): *confirmed*; it also prints after the stagnation exit.
- `ks-spectrum.md`, "A normal exit does not mean every solve converged" (`reliable_break` in MILC propagator CG):
  *confirmed*, a different scope; cross-linked.
- `conventions/measurement.md`, "Determinism inside one job is not determinism across jobs": *amended* with the
  second observation; its rule is unchanged.
- `staggered-multigrid.md`, `pipeline = 16` in the outer-solve block: *confirmed*, a different solver (outer GCR).
- `staggered-cg.md`, pipelining and reliable updates: *confirmed*; MILC propagator CG runs with `pipeline 0`, so
  the system-0 fallback does not apply there.
- `machines/horizon/stacks/milc-cuda13-quda-ks-spectrum-mg-2026q4/stack.yaml`, `dagger_approximation true` as an
  input: *unaffected*.
- `quda-cuda13-mg-staggered-2026q4` and Perlmutter stack notes, `--pipeline 0` test flags: *unaffected*.

## 2026-10-31 — Staggered MG: a batched GCR runs until its slowest right-hand side converges

**Change.** `software/quda/solvers/staggered-multigrid.md`, "Runtime confirmation and correctness": one paragraph
(anchor `batched-gcr`) — QUDA's GCR continues while any right-hand side is above tolerance and takes its update and
restart decisions from the first system; inside a blocked MG solve the coarse GCR solves are batched the same way, so
all but the slowest right-hand side are over-solved and the blocked preconditioner is slightly stronger; compare blocked
with one-RHS solves per iteration as well as per solve, and do not transfer an outer-iteration saving. Three source
lines added. `software/quda/solvers/staggered-multigrid/diagnostics.md`, the padded-batch stall's "tell": **amended**
— "matches the one-RHS trace" now reads "follows … at or a little below it", with a link, so a healthy offset is not
read against the stall signature.

**Evidence** `[source]`: `lib/solver.cpp:400-422` (`Solver::convergence`), `lib/inv_gcr_quda.cpp:305` and `:346-349`,
identical at `00c7ef33d` and `2e7dd818`. `[observed]` once: an operator campaign's width-6 `multicolorsource`
measurement through MILC on a four-level hierarchy, where every batched coarse call printed one iteration count for all
six right-hand sides with different reached residuals, and each blocked outer trace ran a near-constant factor below
its one-RHS trace after the first iterations, saving an outer iteration at some masses only. Magnitudes withheld
(operator, 2026-10-31: no numbers; measured on an unpublished ensemble). Upstream drift on the leaf: one merge,
`93085f702` (#1638), outside the cited lines and unrelated; left on the worklist, `observed_on` not bumped.

**Reconciliation.** Searched "slowest", "every right-hand side", "per-RHS", "block iteration", "first right-hand side"
and the blocked-solve statements across `software/` and `conventions/`.
- `staggered-multigrid.md`, "the observed multi-source wrapper reports the last source's residual fields and QUDA's
  block iteration convention": *confirmed*, unchanged; the new paragraph follows it.
- `staggered-cg.md`, "a block solve with a heavy-quark target is steered by its first right-hand side … the final
  convergence test covers all of them": *confirmed*, unchanged; the same rule for CG.
- `diagnostics.md`, "Batched setup streams can finish above `setup_tol`" (CG setup, decisions from the first system):
  *confirmed*, unchanged; a different solver, consistent.
- `diagnostics.md`, padded-batch stall tell: *amended*, above. Its "Not claimed" list is unchanged: the observation
  ran at width 6 with default SVD batches, which does not exercise the fixed path.
- `software/milc/internals/staggered-inverter-types.md`, batched sets print `srcs = <n>`: *confirmed*, unchanged.
- No other statement on this object was found.

## 2026-11-11 — Big Red 200 onboarded from live scheduler queries

A developer-mode session on a Big Red 200 login node found `tools/detect-machine.sh`
reporting `unknown`. Big Red 200 was onboarded as needed. It moves no schema axis: Slurm and
NVIDIA again, and Perlmutter already has the CPU-plus-A100 split. The name `big-red-200` is the
one `ARCHITECTURE.md`'s directory tree already lists.

**What the profile rests on, and why not documentation.** Every other profile is
`evidence: docs`. This one is `evidence: reproduced`, `observations: 2`. IU's knowledge-base
pages render in JavaScript, so neither the fetch tool nor `curl` returned their text, and IU's
GPU comparison page returns 404. The operator chose the live system as the basis. `sinfo`,
`scontrol show partition|node|config` and `sacctmgr show qos` were each read twice on
2026-11-11, minutes apart, and agreed. The CPU and GPU models and Slingshot-10 come from the
two public TOP500 system pages. Two values rest only on a search-engine summary of IU pages and
are labelled so in the profile: 40 GB per A100, and IU's 256 GB per GPU node. The second is
contradicted by the scheduler's `RealMemory=512000`, which the profile records instead.
`sizing.installed_nodes` is the scheduler's configured node list (640 CPU, 64 GPU nodes,
debug and interactive partitions included). That is installed inventory, not idle capacity, so
it meets `§node-types`. The GPU figure matches IU's published 64.

**Findings worth the profile's space.**
- The scheduler counts **cores** as CPUs (128 on a 2:64:2 node, 64 on a 1:64:2 node), with
  `select/cons_tres` and `CR_CORE_MEMORY`. `logical_cpus_per_node` is therefore deliberately
  absent, because `tools/check-batch-script.py` compares it with a CPU request that is
  core-counted here. The profile records `scheduler_cpus_per_node`, and a test pins the absence.
- The default Cray MPICH is the **UCX** build. The high-speed interface is an `mlx5` device at
  100 Gb/s, consistent with Slingshot-10.
- `PriorityFlags` is empty, so TRES billing is a weighted **sum**, not a maximum.
- `$HOME` is NFSv3 mounted `nolock,local_lock=all`. That makes `fcntl` locks client-local, so
  the QIO NFS defect's escape through a locking MPI-IO driver does not apply on home
  `[inferred]`, from the mount options and not tested. `/N/slate` and `/N/scratch` are Lustre
  mounted with `flock`.

**Deliberately left out.**
- `scheduler.node_local_tmp_variable`: no compute-node job environment was read. Slurm's
  `TmpFS=/tmp` and `TmpDisk=0` do not settle it. A test pins the absence.
- Scratch purge policy and filesystem purposes beyond what the mount and quota show: they are
  in IU's unreadable pages. The quotas are one user's quota command, recorded as per-user.
- Accelerator telemetry, `profilers:`, GPU-aware MPI, login-node resource caps (none found in
  the session's control group) and compute-node `hostname -f`. No job ran, because no budget
  was granted. The detector matches `*.bigred200.uits.iu.edu`, which the scheduler's node
  addresses fall under, but compute-node detection is unverified. Its test cases use public
  login names and a placeholder, never the internal compute or management names the node
  addresses carry.
- A ROADMAP obligation for the first GPU job's confirmations (GPU model and memory, the
  cpuset a core-counted task receives, node-local tmp, compute-node detection). The developer
  documents stand at 249,996 of 250,000 bytes. `machines/big-red-200/notes.md` states each
  check at the point it binds.

**Reconciliation (§developer-obligations item 11).** Not incident-driven, but the existing
statements on the objects touched were checked. `ARCHITECTURE.md`'s tree lists `big-red-200` —
**confirmed**. `software/qio/parallel-singlefile-writes.md` says a locking MPI-IO driver is
safe on NFS. It is scoped to `machine:vista` and is not contradicted there — **confirmed**,
unchanged. Big Red 200's notes carry the machine-specific exception, and
`tests/test_open_upstream_defects.py` now requires their warning too. `tests/test_slice1.py`'s
node-type resolution check — **confirmed**. Big Red 200 is multi-type and carries its own
explicit-declaration test. Nothing was deleted.

## 2026-11-11 — Big Red 200 GPU node confirmed by one gpu-debug job

The onboarding entry above left five checks to the first GPU job. The operator submitted a
one-node `gpu-debug` probe (all four GPUs, four tasks of 16 cores; 2 s elapsed), which
`tools/check-batch-script.py` and `tools/dry-run-batch-script.py` had passed, with two
negatives fired. It built nothing and ran no application. Its outputs stay in the operator's
working directory.

**Settled.**
- **GPU:** four `A100-SXM4-40GB`, 40,960 MiB each, compute capability 8.0, NV4 between every
  pair. The profile's "unconfirmed" comment is removed.
- **Cpuset:** a task asking for 16 CPUs received 16 cores with both threads, 32 logical CPUs.
  The core-counted reading of the scheduler is confirmed.
- **Node-local tmp:** `SLURM_TMPDIR` is unset in the job, so `node_local_tmp_variable: null`,
  and the test now pins `null` rather than absence. `/tmp` is a tmpfs of about 252 GB, recorded
  as RAM-backed. `TMPDIR=/tmp` was set in the job, but whether by the site or inherited from the
  submitting shell was not separated, so nothing records it.
- **Host:** four NUMA domains of about 126 GiB, roughly 503 GiB in all. This matches the
  scheduler's `RealMemory`, not IU's 256 GB.
- **Network:** two 100 Gb/s `mlx5` high-speed interfaces per GPU node.
- **Detection:** the compute node's `hostname -f` falls under `bigred200.uits.iu.edu`, and the
  detector reported `big-red-200` there. Compute-node detection is confirmed. The hostname is
  not recorded.
- **Billing:** the whole node at default memory showed `billing=190`, which is the weighted sum.

**New: GPU affinity runs opposite to Slurm's rank order.** `nvidia-smi topo -m` gave GPU *i*
CPU affinity on NUMA 3 − *i*, while Slurm's default put local rank *i* on NUMA *i*. Recorded as
`[observed]` on one node, with the topology query named as the check. The cost was not measured,
and no binding is recommended.

**Reconciliation (§developer-obligations item 11).** This edit is driven by an observation, so
the existing statements about the objects touched were listed.
- `software/quda/internals/rank-placement.md`, device chosen by local rank and accelerator
  binding disabled: **confirmed**, unchanged. The new paragraph cites it.
- `tools/perlmutter-quda-bind.sh` and `machines/perlmutter/notes.md`, rank *i* on NUMA *i* with
  an `MPICH_OFI_NIC_MAPPING`: **confirmed** for Perlmutter, unchanged. Big Red 200's notes say
  that its core and memory indices fit there, and that its OFI NIC variables do not apply under
  UCX `[inferred]`, not tested.
- `conventions/batch-scripts.md`, which resolves logical CPUs from the profile's thread
  multiplier: **confirmed**. The notes state the 2*N* cpuset directly.
- Big Red 200's own notes and profile: the "not read on a node", "not read inside a job" and "no
  node-local temporary directory has been established" sentences are **amended**. The test
  pinning absence of `node_local_tmp_variable` is **amended** to pin `null`. Nothing was deleted.

## 2026-12-02 — Horizon re-profiled against the guide's GB node and `gpu*` queues (X.9, part)

The operator reported that Horizon's early access is over and asked for the handbook to follow.
TACC's guide, last updated 2026-11-30, does not say so: it says Horizon is open to early users
(notice of 2026-11-17) and defers Globus until full production. It does now document what the
scheduler allocates, so the profile's documented-node values were stale.

**Read:** the guide's HTML, converted to text with no summarizer between page and record, and
bare `sinfo -s` and `scontrol show partition` from a login node. `sacctmgr show qos` fails
under the agent sandbox and `qlimits` is not installed, so the operator ran `sacctmgr` from their
own shell: `qgpu-dev` 1 running / 3 submitted / 8 nodes / 2 h, `qgpu` 20 / 40 / 64 / 2 days,
`qgpu-large` 1 / 4 / 256 / 2 days.

**Profile changes** (`machines/horizon/machine.yaml`): a GB node is one GB200 NVL4 platform,
two Grace sockets, 144 cores, four GPUs, 956 GiB host memory, two 800 Gb/s ports, 1,000 nodes,
`/tmp` about 156 GiB of a 480 GB NVMe; queues `gpu-shared` (1 to 3 GPUs), `gpu-dev` (8 nodes,
2 h), `gpu` (64, 48 h), `gpu-large` (256, 48 h); 2 SUs per node-hour, 0.5 SU per GPU-hour in
`gpu-shared`, a 0.25 h minimum. The guide's table no longer names Vera Vera queues, so the
`vv*` entries were withdrawn (`queues: []`); its host memory is now 768 GB. Login hosts follow
the guide. `review_by` moves to 2027-03-31.

**Live differences kept in the notes:** no `gpu-shared` partition; partition `MaxNodes`
unlimited, with the node caps per user in the QOS; the QOS per-user limits, which the guide does
not give; no Vera Vera nodes; `$WORK` names a missing path; no `qlimits`.

**Reconciliation.** Every statement about the objects touched, in `machines/horizon/`:
- `notes.md`, the early-access table: **amended** into the difference table. The GB node, node
  count, `debug` queue, `debug` per-user limit and `/tmp` rows were **deleted**, since the guide
  now agrees with the live machine or the partition is gone.
- `notes.md`, "Size a job from what the scheduler allocates": **amended**; the profile now
  carries four GPUs, so the factor-of-two warning was removed.
- `notes.md`, host memory, "the guide's 120 GiB and 240 GiB describe neither": **amended**; the
  guide now gives 478 GiB per CPU. The `numactl` measurement and the `free` warnings:
  **confirmed**, unchanged.
- `notes.md`, `$WORK`: **amended** wording; the rule (declare no variable) is **confirmed**, and
  so is the test that pins it.
- `notes.md`, "Declare the compute target": **amended** wording.
- `notes.md`, "Submit and account": the QOS `debug` values pointer is **amended** to the `gpu*`
  row; the job-limit failure modes are **confirmed** and now say they were observed in `debug`; "the profile gives
  no charge rate for `debug`" was **deleted** and replaced by the 2-SU paragraph.
- `notes.md`, storage: the `/tmp` pointer is **amended** to the profile; the purge rule is
  **amended** with the guide's access-time clause.
- `notes.md`, QIO warning: "`$WORK` is unavailable in early access" **amended** to "not yet in
  service"; the warning, its position and its links are **confirmed**.
- The stack records' "early-access layout" scope limits, and
  `stacks/quda-cuda13-milc-cg-2026q3/notes.md` ("four GPUs and four ranks share one scheduler
  node during early access"): **confirmed**, unchanged. They record the validation context, and
  the unit is the same whole board.
- `incidents/`: searched; no statement about queues, the node definition or the charge.
- `tests/test_horizon_machine.py`: the node count, GPUs per node and first-section pins were
  **amended** with the profile and notes.

## 2026-12-14 — Dry-run harness 1.8.0: a job directory that exists only on the machine

A probe script for Aurora was prepared on a laptop, where the job directory on the machine's
project filesystem does not exist. The script named that directory by its absolute path, as
`machines/aurora/notes.md` requires under PBS. The harness maps only the script's own local
directory onto the job copy, and maps any `--rewrite-root` onto an empty sandbox directory, so
the script entered an empty directory and its job-directory assertion stopped the positive
control. The script was right; the harness had no way to be told where the job directory is.

**Change.** `--job-dir-as /ABSOLUTE/PATH` adds one rewrite, from that path to the job copy.
A relative value is refused. The receipt entry records the value as `job_dir_as`. Nothing else
in the environment model changes. With the option the same script passed its positive control,
and a perturbed required-file name fired its assertion. That run then exposed a reference to a
scheduler variable no surface declares, which was the harness working as intended.

**Tests.** `test_job_directory_named_by_its_path_on_the_machine` and
`test_job_dir_as_must_be_absolute`; both fail on 1.7.1.

**Not changed, deliberately.** The harness still models a start by the scheduler's submit
command: a spool copy as `$0`, and the surface's unpinned start directory. How a job started
through a facility API differs from that has not been observed, so nothing models it.

**Reconciliation.** Every statement about the job directory and its mapping in
`conventions/batch-scripts.md`, step 9:
- "Run a copy, never the real job directory": **confirmed**; the option maps onto the copy.
- "A root rewrite reaches every text file in the copy, hashed inputs included": **confirmed**,
  and it applies to this rewrite too.
- "Two things the harness passes through untouched" (`--env`, `--module-env`, `--stub`):
  **confirmed**, unchanged.
- The job-directory recipe under "The script's own directory is not `$0`": **confirmed**.
- `machines/aurora/notes.md`, "Change to the job directory by absolute path first":
  **confirmed**; this change is what lets the harness run a script that follows it from
  another machine.
A new bullet was added to step 9. Nothing was amended or deleted.

## 2026-12-14 — Work mode becomes inferred and announced

**Why.** The operator reported the declared-only work mode as too restrictive in use: work that
fell into none of the six modes still had to be given one, and a mode could not change, or run
beside another, without an explicit declaration. The startup question was also asked before the
request that answers it.

**Decision.** The **Work mode** and **Session start** rows of `ARCHITECTURE.md`
§decisions-operation were rewritten, with §work-mode-currency. A work mode is inferred from the
immediate decision and announced with its reason at the first substantive task and at every
shift. Several modes may be in play, or none. Each measurement, claim and deliverable belongs
to exactly one mode, so the tuning/benchmarking and performance/tuning boundaries now bind the
evidence and not the session. Three crossings keep operator confirmation: changing a frozen
benchmark contract, changing a settled production candidate, and moving from analysis-only to
hands-on work. Startup no longer asks for a mode. It closes with one question about the work:
it names the next action the working project's instructions or files make evident and asks
whether to do it, or asks what to work on. Developer mode is unchanged: still declared, never
inferred.

**Deferred by the operator.** Splitting each mode document into a short contract section and a
method body, so that several can be loaded together within the Tier-1 budget. To be revisited
after the new rule has been used.

**Tree.** New leaf `conventions/work-modes.md` owns the operative rule, because a Tier-2
document may not cite `ARCHITECTURE.md`. Tier 0 names the modes and points to the leaf. Changed
to match: `playbooks/start-session.md` step 5 and the opening of step 6, both start-session
skills, the header and the transition sentences of all six work-mode documents,
`modes/developer.md`, `conventions/repeated-work.md`, `playbooks/tune-solver.md`,
`playbooks/build-lqcd-stack.md`, `README.md`, and the `--work-mode` help text of
`tools/check-batch-script.py`, which now takes the mode of the job.

**Statements about declaring or changing a work mode, and what happened to each.**
- `AGENTS.md`, "Exactly one work mode is current … only when the operator explicitly declares a
  change", and "ask only for the current work mode": *amended*.
- `playbooks/start-session.md` step 5, "Ask one question only", and step 6, "Only after the
  current work mode is stated": *amended*. Tier-1 context now resolves at startup.
- Each work-mode document's header sentence and its "Done" transition sentence: *amended*.
- `modes/benchmarking.md`, "remain in benchmarking mode until the operator explicitly declares
  the transition": *amended* to the first confirmed crossing.
- `modes/production.md`, "remain in production mode until the operator explicitly declares it":
  *amended* to the second confirmed crossing.
- `modes/performance.md`, "Handoff to tuning": *amended*; applying a change from an
  analysis-only session is the third confirmed crossing.
- `modes/tuning.md`, "Handoff to benchmarking" step 4: *amended*; the series starts once the
  frozen contract is recorded.
- `modes/debugging.md` step 2, asking whether the task is analysis-only or hands-on when the
  operator has not said: *confirmed*; that question is the third crossing's confirmation.
- `conventions/batch-scripts.md`, "In every work mode except production": *confirmed*; the leaf
  states that the mode is the job's.
- `conventions/repeated-work.md`, the checkpoint "at each work-mode change": *confirmed*; its
  reason was *amended*, since a shift no longer forces a re-read of a document already loaded.
- `ROADMAP.md` slice 0 and slice 6 acceptance texts, "asks only for the work mode" and "declares
  performance mode": *left as written*; they record what was accepted at the time.

**Developer-document budget.** `ARCHITECTURE.md` and `ROADMAP.md` stood at 249,797 of 250,000
bytes before the change, and the first amendment took them to 253,627, which the validator
refused. Three trims brought them to 249,836: the new §work-mode-currency text was tightened and
its "how it is established" table replaced by a sentence; `ROADMAP.md` obligation 4.8, which its
own row recorded as complete, was removed; and the Slice 7 build-order paragraph was reduced to
its state, the dated narrative being already recorded here. Tier 0 went from 6,134 to 6,123 of
6,144 bytes.

**Tests.** `tests/test_work_modes.py` gains `WorkModeInferenceTests`: no entry surface or mode
document still requires a declared work mode, the entrypoint, the playbook and every work-mode
document route to the leaf, startup asks about the work and never the mode, and the leaf names the three crossings.
Four of its five tests fail on the tree before this change, the fifth being the control that the
retired phrases match the old rule. The mode-list parser now also reads an "and" list.
`tests/test_slice1.py` pins the new step-5 wording.

**Not checked by any test.** Whether a session actually announces a mode, or stops at a
crossing. That is behaviour, and the reopen trigger on the Work mode decision is the record of
what to watch for.

## 2026-12-16 — A capability loss is not a fix; compare with the validated stack first

**What happened.** A session driving Vista remotely built QUDA and MILC from the upstream
`systems/Vista` scripts. Their module lines resolve today to two different Open MPI builds,
neither the validated one. The MILC link failed on `libhcoll.so.1`, needed by the CUDA-aware
Open MPI. The session diagnosed from scratch, linked against the Open MPI without CUDA support,
and proposed a run with `QUDA_ENABLE_GDR=0`. The operator refused. The validated stack's
toolchain then failed the same way until the NVHPC bundle's `hcoll` directory was added to
`LD_LIBRARY_PATH`; with it both codes built and a four-node run completed with GDR in force.

**Why the handbook did not prevent it.** The facts were present: the Vista notes say to choose
the MPI from a validated stack, and the runtime leaf lists GDR as on. Nothing bound them to the
moment of failure. The build playbook loaded the nearest stack at the start and said nothing
about a failure or about a reference script that disagrees with the stack, and no rule covered
a workaround that removes a capability.

**Changes.**

- `conventions/capability-preserving-fixes.md`, new: the operator's rule that a
  capability-removing workaround comes last and needs explicit approval.
- `playbooks/build-lqcd-stack.md`: a reference script's toolchain is compared with the nearest
  stack before the first build and every difference is put to the operator as a choice; a new
  section orders what follows a build, link, or launch failure.
- `modes/debugging.md` step 4 routes a build, link, or launch failure to both.
- `software/quda/runtime-environment.md`: the GDR row forbids turning it off to get past a
  failure.
- `machines/vista/cuda-openmpi-libhcoll.md`, new, with pointers from `gpu-aware-mpi.md` and the
  two cuda13 stack notes.
- `machines/aurora/stacks/quda-sycl-milc-cg-2026q4/notes.md`: a link-flag regression on a newer
  `feature/sycl`, found the same day.

**Operator rulings on the proposal.** The stack does not win a disagreement with a reference
script automatically: the difference is the operator's choice. A rule that an untested
assumption about compute nodes gets the smallest job first was declined as too restrictive. A
note against copying the upstream Vista module lines was held back.

**Reconciliation with existing statements.**

- `software/quda/runtime-environment.md`, GDR row, "a machine may be the exception":
  *confirmed*; the new sentence concerns a failure, not a machine's validated verdict.
- `machines/vista/gpu-aware-mpi.md`, "Those are ways around the transport, not fixes":
  *amended* with the pointer to the convention.
- `machines/vista/gpu-aware-mpi.md`, the `openmpi/5.0.9` build "carries `RUNPATH` to UCX 1.20.0
  and agrees with its environment": *left as written*; it records 2026-09-28. The same modules
  loaded UCX 1.22.0 on 2026-12-16, which the new leaf records. The library's `RUNPATH` was not
  re-read.
- `machines/vista/stacks/quda-cuda12-milc-cg-2026q3/notes.md`, "`QUDA_ENABLE_GDR=0` and the
  policy restrictions above also avoid it, without GDR": *confirmed* as a statement of fact; the
  convention governs using it.
- `machines/vista/stacks/quda-cuda13-milc-cg-2026q3/notes.md`, "the installed tests resolved
  every library on the first attempt" and "Build on a compute node": *confirmed* as the record
  of that validation; a dated paragraph and sentence were added beside them.
- `machines/vista/notes.md`, "Choose the MPI module from a validated stack, not from the module
  list": *confirmed*.
- The Vista cuda13 `stack.yaml` files' `ucx` entries: *left as written*; a stack record is not
  rewritten from a later run.
- `machines/aurora/stacks/quda-sycl-milc-cg-2026q4/notes.md`, "Configure logs `With user
  SYCL_LINK_FLAGS:`": *confirmed* at the stack's commit; the newer commit logs `Using
  SYCL_LINK_FLAGS:`, recorded in the new subsection.
- `playbooks/build-lqcd-stack.md` step 3, "Escalate to those diagnostics only after a compile or
  link failure", and step 2, "Never substitute another remote or revision after a failure":
  *confirmed*; the new section says what comes first after the failure.

**Not changed.** `ARCHITECTURE.md` gains no decision row. Its Reference build scripts decision
already says a sample script is evidence and the stack notes own the procedure, and the two
developer documents stood at 249,903 of 250,000 bytes. Tier 0 is unchanged, with 25 bytes free;
the rule is reached from the playbook, the debugging mode and two leaves.

**Evidence limits.** The `libhcoll` fix rests on one login-node comparison, two builds and one
four-node run. Whether a job on the validated modules fails at launch without the directory was
not run. The Aurora fix is one failing and one passing build.

**Not checked by any test.** Whether a session makes the comparison or stops before a
capability loss. That is behaviour.

## 2026-12-17 — Remote machines enter the architecture

**What changed.** `ARCHITECTURE.md` gains [§remote-machines](ARCHITECTURE.md#remote-machines)
and a locked-decision row for it; the Session start and Budget rows, the directory layout and
the deny-list each gain a pointer. `ROADMAP.md` gains a slice row, obligations R.1 to R.6, and a
rewritten MCP deferral. `handbook.yaml` raises `developer_docs.max_combined_bytes` from 250,000
to 275,000. No leaf, playbook, tool or schema changed: the amendment precedes the tree.

**Why now.** The operator had ruled on 2026-12-14 that the handbook was not to change until each
machine's remote support was understood. By 2026-12-17 one test had passed on Aurora, Vista and
Perlmutter, driven from a laptop with no login shell: upload the upstream build scripts, build
QUDA and MILC, run the MILC sample on GPU nodes, analyse the output and copy it back. The three
passes used three unrelated mechanisms for running a command and two for submitting, which is
what separates the common rules from each facility's present interface.

**Operator rulings recorded here.** One detected local machine and any number of declared remote
machines, changeable in a session; every remote action names its machine; the local machine is
never also remote; session start lists every machine with a remote record, with access and
health; health is volunteered before a submission (a job had been submitted into an outage whose
status word read `active`); a command channel is part of remote access, reversing the first
draft, which had none; published API base URLs and facility transfer collections may enter the
handbook; ceilings are per machine; remote access does not un-park MCP.

**What the design deliberately leaves out.** No per-facility access schema: within one week one
facility moved its API from version 1 to version 2 and made every file call a POST, the same
facility began refusing a header it had accepted, and another's API refused every authenticated
call throughout. No translation of batch directives into a structured job specification: one job
on one machine has run that way. The record is prose per capability until a tool consumes it.

**The byte budget.** The two developer documents stood at 249,903 of 250,000 bytes, which is why
the previous entry added no decision row. This amendment adds 7,979 bytes. The operator set the
limit to 275,000 as a standing value, in place of trimming unrelated sections in the same change.

**Evidence limits.** The rules rest on three machines and one sample workload each. Frontier has
a file route only, and Horizon has none. A remote submission is not yet seen by the submission
guard (R.4), and nothing checks a structured job specification (R.5).

**Not checked by any test.** Whether a session declares a remote machine before opening its
profile, names the machine in each remote action, or checks health before submitting. Those are
behaviour until R.1 and R.3 land.

## 2026-12-17 — Remote machines: the convention leaf and the session-start step (R.1, R.6)

**What changed.** New leaf `conventions/remote-machines.md`. `playbooks/start-session.md` says
that the detector names the local machine, that a remote machine is declared, and where the
declaration steps live; its report lists remote machines declared or recorded.
`playbooks/build-lqcd-stack.md` and the job-directory bullet of `conventions/batch-scripts.md`
route to the leaf. `PRIVACY.md` admits a facility's published service addresses and denies what
an operator created. `ROADMAP.md` drops R.1 and R.6.

**Why.** The session-start playbook forbade opening any machine profile when the detector
reported `unknown`, so a laptop session that built and ran on a remote machine had to open that
machine's profile and stack against the letter of the playbook. And a remote submission passes
the submission guard unseen, which the leaf now states where the submission is prepared.

**Existing statements about the same objects.**

- `playbooks/start-session.md` step 4, "do not open `machines/INDEX.md`, any
  `machines/*/machine.yaml`, or any stack record": *confirmed* for the detected machine; the new
  paragraph scopes it to undeclared machines.
- `playbooks/start-session.md` step 6, "Do not inspect stacks for any other machine":
  *confirmed*; the new paragraph says it governs undeclared machines.
- `conventions/batch-scripts.md`, "A job directory that exists only on the machine is named, not
  faked": *amended* with the pointer.
- `conventions/batch-scripts.md`, "No indirect destructive behaviour ... a remote command":
  *confirmed*; the leaf cites it.
- `conventions/filesystem-discovery.md`: *left as written*; the leaf extends its bound to an API
  listing by reference. A sentence there is owed with the first route tool (R.4).
- `conventions/agent-sandbox.md`: *left as written*. It has no entry for a credential cache
  mounted read-only; the leaf states the symptom. An entry there is a separate change.
- `PRIVACY.md`, "internal hostnames beyond documented public login hosts": *amended*.

**Not routed from the mode documents.** Remote work starts when the operator declares a machine,
which the session-start playbook owns, and every mode already routes submission work to the
batch-script leaf. If a session is seen to act remotely without the leaf, add the pointer to the
mode routing sections then.

**Evidence limits.** As for the architecture entry above: three machines, one build and one
sample job each.

**Not checked by any test.** Whether a session declares before opening, names the machine, or
checks health. `tests/test_slice1.py` still pins the startup phrases it pinned before.

## 2026-12-17 — Remote-access records for Aurora, Perlmutter, Vista and Frontier (R.2)

**What changed.** Four new leaves, `machines/{aurora,perlmutter,vista,frontier}/remote-access.md`,
each a per-capability table of route, state and what was seen, with the facility's services and
the behaviours that change how a session works. `machines/INDEX.md` regenerated; `ROADMAP.md`
R.2 marked.

**Source and screening.** Written from the operator's working-project records of calls made
between 2026-12-14 and 2026-12-17. Kept out at the boundary: project and allocation names,
usernames and user paths, job numbers, client and endpoint identifiers, the names of the
operator's Tapis system and apps, balances, and the test directories left on each machine.
Admitted under the 2026-12-17 ruling: API base URLs and the facilities' own Globus collection
names. One public issue link is cited for the NERSC IRI refusal.

**Evidence labels.** Aurora, Perlmutter and Vista are `reproduced`: each route was used on at
least two days, and each carried one full build and one GPU job. Frontier is `docs`: most of
its leaf is what OLCF publishes, and the leaf says which three rows were seen in calls (the
health call and the listing twice, the transfer once). A first draft labelled it `observed`,
which the validator refused outside `incidents/`.

**Existing statements about the same objects.** `machines/aurora/notes.md` already records the
`project::suballocation` account form: *confirmed*, and the new leaf restates the form without
a value. `machines/vista/cuda-openmpi-libhcoll.md`: *confirmed*, linked from the Vista leaf. No
other handbook file mentions an API, a Globus collection or a remote route for these machines.

**Evidence limits.** One sample workload per machine. Cancelling a job, a failed or overwriting
transfer, upload size limits and writing to Frontier were not exercised and have no row.

**Not checked by any test.** That a row is still true. The leaves carry a three-month
`review_by` because nothing in a session's environment reveals an API change.

## 2026-12-17 — Facility health becomes a tool (R.3, first half)

**What changed.** New operational tool `tools/facility-health.py` with runner
`tools/run-facility-health` and `tests/test_facility_health.py`. `schemas/machine.schema.json`
gains an optional `remote_access.health` block, filled in for Aurora, Frontier, Perlmutter and
Vista. `conventions/remote-machines.md` and `playbooks/start-session.md` name the tool;
`ARCHITECTURE.md` records that health is the first remote-access fact to become schema-bound.

**Rulings (operator, 2026-12-17).** Health lands before the access check, because it needs no
login. The health call lives in `machine.yaml`. For the access half: one environment variable
per route, holding a location.

**Why the tool has three exit states.** The session that prompted the health rule submitted
into an outage because it never looked. A tool that printed nothing when it could not reach a
service would recreate that with a tool's authority behind it, so *unknown* is its own state
and its own exit status, and the message says a sandbox is the likely cause.

**What each interface gives.** NERSC's gives a status word and dated outage records, without a
time zone; the profile records the zone as an assumption and the tool says so in its output.
One record on that list was still marked open nine months after its window ended, so a record
whose window has passed is counted and not shown. ALCF's and OLCF's give a status word only.
No call was found for TACC, and the Vista profile records that as `interface: none`, which
reads as unknown. An address for TACC's notice page was tried, did not resolve, and was left
out.

**Existing statements about the same objects.** The four `remote-access.md` leaves' health
rows: *confirmed* by a live run of the tool on 2026-12-17, left as written.
`conventions/remote-machines.md` "Facility health": *amended* to route to the tool.

**Evidence limits.** One live run against three facilities, all healthy at the time; the
active-outage and unhealthy branches are exercised only by synthetic fixtures. No ALCF or OLCF
outage has been seen through these interfaces, so "status word only" may be an accident of a
quiet week.

**Not checked by any test.** That a facility's reply keeps its shape, and that a session
actually runs the tool before a submission: nothing enforces it until the guard recognises a
remote submission (R.4).

## 2026-12-17 — The remote-access status tool (R.3, second half)

**What changed.** New operational tool `tools/remote-access-status.py` with runner
`tools/run-remote-access-status` and `tests/test_remote_access_status.py`.
`schemas/machine.schema.json` gains `remote_access.access`, filled in for Aurora, Frontier,
Perlmutter and Vista. Each machine's `remote-access.md` lists the variables its routes read;
`conventions/remote-machines.md` gains the four states and what each calls for;
`playbooks/start-session.md` runs the tool; `ARCHITECTURE.md` records the crossing.

**Rulings (operator, 2026-12-17).** Four routes first: NERSC's Superfacility clients, ALCF's
token helper, the Tapis login, and the Globus sign-ins. Variables follow
`LQCD_REMOTE_<MACHINE>_<ROUTE>_<WHAT>`; the Globus client is shared by every machine and has no
machine in its name. No third-party package: try the standard library first.

**That worked.** The Superfacility token request is an RS256-signed assertion, which the
prototype made with a JWT package. `openssl dgst -sha256 -sign` on the key file produces the
same signature, and `openssl` reads past the identifier line above the PEM block, so the key
never leaves its file. Tapis needs only HTTPS.

**Why four states and not two.** In the session that wrote this tool, the ALCF helper and the
Globus client both failed inside the agent sandbox because their caches are mounted read-only
there, with messages that name a database or a connection. Earlier the same day that had been
reported to the operator as a login that might have expired. A helper whose output mentions a
read-only store is therefore *could not check*, and anything else without a token is *refused*.

**Evidence limits.** Live, from inside a sandbox: both Superfacility clients and the Tapis
login worked; the ALCF helper was *could not check*; the Globus sign-ins were not run, because
the client could not open its store. The operator then ran the tool in their own terminal:
all six routes on Aurora, Perlmutter and Vista reported `works`, and Frontier's sign-in, three
days old, reported `refused` with the renewal command. So every check has one live run, and
only the refused branch of the Globus check has been seen live. The Globus table layout the
check parses is still the one thing a client upgrade could silently break. The read-only wording is
matched by three substrings and will miss a helper that phrases it otherwise, which then reads
as *refused*.

**Existing statements about the same objects.** `conventions/remote-machines.md` declaration
step 5 ("one read-only call per route"): *amended* to name the tool. Its paragraph on ruling
out the sandbox before reporting an expired login: *confirmed*, and now mechanised for these
routes. `conventions/agent-sandbox.md` has no entry for a read-only credential cache: *left*,
still owed.

**Not checked by any test.** That a facility's reply or a helper's output keeps its shape.

## 2026-12-17 — The first route tool, and the guard sees a remote submission (R.4, Perlmutter)

**What changed.** New operational tool `tools/remote-sfapi.py` with runner
`tools/run-remote-sfapi` and `tests/test_remote_sfapi.py`: `run`, `put`, `get`, `job` and
`submit` on a NERSC machine through the Superfacility API. `tools/submission-guard.py`
recognises the route tools listed in `handbook.yaml` (`submission_guard.remote_submit_tools`);
its hook's prefilter passes them on. The machine schema's access entries gain `grants` and
`resource`, filled in for Perlmutter. `conventions/remote-machines.md`,
`conventions/batch-scripts.md`, Perlmutter's `remote-access.md` and `ARCHITECTURE.md` say so.

**Rulings (operator, 2026-12-17).** One route at a time, Perlmutter first. One tool per route
with the machine always named. A remote submit must satisfy four things: the local script
passes the checker and has its receipt; the guard judges it as a submission; the remote copy's
checksum equals the local one; the facility is healthy or the operator has been told. A command
channel may not carry a scheduler's submit command.

**Why the tool carries the tests and the guard repeats them.** The guard is offer-only and was
not installed in the session that wrote this, so a rule that lived only in the guard would not
have run. The tool calls the guard's own functions, so there is one implementation; the guard
adds refusal before the tool starts, and covers a session that reaches the tool another way.

**What the receipt must now say for a remote submission.** That its positive control was run
with `--job-dir-as` and for the machine named on the command line. A receipt made for a local
start is refused, because it certifies a directory that does not exist on the target.

**An installed guard becomes stale.** The hook shim changed, so
`tools/check-submission-guard.py` reports an installed copy as `stale` until the operator
reinstalls it. Until then the old shim's prefilter drops a remote submission before the guard
sees it; the tool's own tests still run.

**Evidence.** Live on Perlmutter from a laptop: `run` (exit status carried back), `run` refusing
a submit command, `put` and `get` of one small file with matching checksums, `job` on a
finished job, and `submit --check-only` on the script of a job that had run that day, which
matched its copy on the machine. **No submission was made with this tool.** The submit call
itself is the prototype's, which submitted two jobs on 2026-12-14 and 2026-12-17.

**Existing statements about the same objects.** `conventions/remote-machines.md` "The
submission guard does not see a remote submission": *amended*; true now only where a machine
has no route tool. `conventions/batch-scripts.md` step 9's `--job-dir-as` bullet: *amended* to
match. The guard's docstring line that a remote shell is not seen: *amended*.

**Evidence limits.** One machine, one facility API. Upload and download size limits are the
service's and were not probed. A command that outlives `--wait` is reported as possibly still
running; nothing reads it back.

**Not checked by any test.** That the ledger was debited, by design. That a remote command
stays inside a bounded directory: the tool cannot see the filesystem it acts on.

## 2026-12-17 — The Tapis route tool, and one home for the tests before a submission (R.4, Vista)

**What changed.** New operational tools `tools/remote-tapis.py` (runner
`tools/run-remote-tapis`, `tests/test_remote_tapis.py`) and `tools/remote_route.py`, the module
both route tools now share. `tools/remote-sfapi.py` is refactored onto it with no change in
behaviour; its tests pass unaltered. `tools/submission-guard.py` gains `submit_command_for` and
knows the new tool by name. The schema admits a `command_app` variable; Vista's access entry
gains it and its `grants`. Vista's `remote-access.md` documents the tool and the app it needs.

**Why a shared module after one tool.** The second route would otherwise have carried a copy of
the tests a submission must pass, and the copy that drifts is the one on the route used less.
The module holds the checker-and-receipt test, the health test and the checksum comparison;
a route supplies only how to read a checksum on its machine and how to hand over the script.

**What Tapis does with a command (seen in a live call).** A command that exited 3 came back as
a job in state `FINISHED` with a result of `0`, and its error output was in the standard-output
file. The prototype had printed that result as the exit status for two days. The tool wraps
the command so that its own status is printed after a one-time marker and removed from what
is shown; a command whose marker never appears is reported as unknown and counts as a failure.

**Files go through Tapis Files, not through a command.** A checksum read by downloading takes
seconds; one read by a command costs a Tapis job of a minute or more. So `put` verifies by
reading back, and `submit` compares against the downloaded copy. The price is that all three
are confined to the private system's root directory, and a path outside it is refused.

**Vista has no health call**, so its `submit` always needs `--operator-informed`. That is the
flag meaning what it says: with no notice to read, the operator is told that none can be read.

**Evidence.** Live on Vista from a laptop: `run` with a non-zero exit carried back, `run`
refusing a submit command, `put` and `get` of one small file, a refused path outside the root,
`job` on a finished Slurm job, and `submit --check-only` on the script of a job that had run
the day before, which matched its copy on the machine. **No submission was made**: the
operator's ceiling for Vista was spent. The submit line itself (`sbatch` by path through the
command app) is the one both earlier Vista jobs used.

**Existing statements about the same objects.** Vista's `remote-access.md` rows for commands
and job state: *confirmed*. Its "Each command costs a Tapis job": *confirmed*. Nothing there
had said how the exit status travels: *added*.

**Evidence limits.** One system, one app, one operator account. Tapis's own batch job type is
still untried. The accounting query uses fields the installed Slurm accepted once.

**Not checked by any test.** That the command app is the documented one: the tool cannot see
what an app does, only its name.

## 2026-12-18 — The IRI route tool builds the job specification (R.4 for Aurora, R.5)

**What changed.** New operational tool `tools/remote-iri.py` (runner `tools/run-remote-iri`,
`tests/test_remote_iri.py`): `job`, `checksum` and `submit` through a facility's IRI API.
`tools/submission-guard.py` gains `directive_prefix_for` and knows the tool by name. The schema
admits `files_resource`; Aurora's access entry gains it, `resource` and `grants`.
`conventions/remote-machines.md` and `ARCHITECTURE.md` replace "show the operator the
specification" with "never write one"; Aurora's `remote-access.md` documents the tool;
`ROADMAP.md` gains R.7.

**Rulings (operator, 2026-12-18).** The tool generates the job specification from the checked
script's directives and accepts no hand-written one; it prints the specification and needs no
approval per submission; the command route becomes its own tool, so that submission works
under any Python; the endpoint is named by a variable. And: Aurora's routes are to be revisited
as the IRI API changes, aiming at a pure IRI route in place of Globus Compute (R.7).

**Why generation and not a check.** R.5 asked for a check of a specification against its
script. Two statements of one request need a check for ever; one statement needs none. The
earlier Aurora job carried no directives at all and kept its account and walltime in a JSON
file beside the script, where the checker's directive checks could not see them and reported
them skipped. With the directives in the script, the checker reads them, and the tool is the
only writer of the specification.

**What is translated.** The eight things the one accepted job stated: account, queue, name,
node count, walltime, filesystems, and the two output paths. Anything else is refused by
name, including `-j` and a `select` with chunk resources, because a directive left out of the
specification is a request the scheduler never saw. The facility adds its own placement and
per-node selection to what it is sent; that was seen once and is not modelled.

**Only the read-only half has run against the facility.** The agent's sandbox cannot use the
ALCF token helper, so its tests are against a stand-in whose replies were written from the
records of 2026-12-14 to 2026-12-16 and from the published interface. The operator then ran two
calls in their own terminal: `job` on a finished job, given its bare number, returned its state
and exit code; `checksum` on a script on Flare returned the SHA-256 of the local copy.
**`submit` has not run against the facility**, nor has its `--check-only` form, because no
Aurora script yet carries `#PBS` lines. Still unverified: whether a job whose script holds
those lines behaves as one without them when run as `/bin/bash -l SCRIPT`. The first such job
decides it, and this entry is to be amended then.

**Existing statements about the same objects.** `conventions/remote-machines.md` "show the
operator the whole specification": *amended*; it now applies only where no route tool builds
one. `ARCHITECTURE.md` on the same: *amended*. Aurora's `remote-access.md` submission row
(`executable`, `arguments`, account form): *confirmed* and now produced by the tool. Its note
that the `Idempotency-Key` header is refused: *confirmed*; the tool sends none.

**Not checked by any test.** That the generated specification satisfies the facility's
published schema; that a multi-node or non-debug request is accepted.

## 2026-12-18 — Files on Aurora over the collection's HTTPS address (R.4)

**What changed.** New operational tool `tools/remote-globus-https.py` (runner
`tools/run-remote-globus-https`, `tests/test_remote_globus_https.py`): `put` and `get`. The
schema admits `files_url`, `files_root`, `files_collection`, `files_token_call` and
`files_renew` on an access entry; Aurora's IRI entry carries them and gains the `write` grant.
Aurora's `remote-access.md` documents the tool.

**Ruling (operator, 2026-12-18).** Of three ways to get a token for the collection's HTTPS
address, borrow the token helper's interpreter, for now.

**Why that needs saying.** ALCF's helper prints tokens for five services and the collection's
HTTPS address is not among them; the working prototype imported the helper's package. An
operational tool may not import it, so this one reads the interpreter line of the helper
program and runs that interpreter with a three-line request for the authorisation header. The
function it calls is the helper's own, undocumented as an interface, and is named in the
profile so that a rename is a one-line correction. The failure for a renamed function is
separate from the failure for an expired login and from the sandbox's read-only cache.

**This is a stopgap by design.** ROADMAP R.7 has the IRI API's own upload and download replace
it once ALCF answers them with something other than "not implemented".

**One round trip has run against the facility.** The agent's sandbox cannot use the ALCF token
helper, so its tests are against a stand-in. The operator then ran two calls in their own
terminal: `put` uploaded a one-line file to Flare, read it back and matched its checksum; `get`
downloaded it with the same checksum. So the borrowed interpreter yields a usable authorisation
header, and the address mapping, `PUT` and `GET` are as the prototype used them on 2026-12-14
and 2026-12-16. Not seen live: a file of more than a few bytes, an overwrite of an existing
file, and each of the three failure messages.

**Existing statements about the same objects.** Aurora's `remote-access.md` "Write files" row
(Globus HTTPS, no execute permission): *confirmed*, and now a tool. Its sentence that files and
commands had no tool: *amended*.

**Not checked by any test.** That the collection's HTTPS address is still the recorded one;
it is the facility's, and a session cannot derive it without the Globus Transfer API.

## 2026-12-18 — The access tool looks for the Tapis command app; a read-only credential cache under a sandbox

**What changed.** `tools/remote-access-status.py`: where a Tapis route records a `command_app`
variable, the check now also asks Tapis for that app. `conventions/agent-sandbox.md` gains a
section on a credential cache the sandbox may not write. `ROADMAP.md` R.4 drops the app check
from what is owed.

**The app check.** Commands and submission on a TACC machine go through an app the operator
created, and a missing or mistyped one failed only at the first command. Four outcomes: the
variable unset is `not configured`, with the statement that the login and the system work; an
app Tapis does not have, or one that is disabled, is `refused`; a value without a version is
`could not check`. Seen live for an existing app, a wrong version and a missing app (200, 404,
404); a disabled app is from the published field and a stand-in only.

**The sandbox section.** Three clients on one day gave nothing inside the agent's sandbox and
worked in the operator's terminal: a facility token helper, the Globus command-line client and
the Globus Compute client. The remote tools already classify this as "could not check"; the
convention now says why, and that a login is never run from inside the sandbox. Frontmatter
left as it was: the leaf's `observations` count and date describe its original subject, the
site-query rule.

**Existing statements about the same objects.** `conventions/remote-machines.md`, a refused
login is renewed by the operator: *confirmed*, and now pointed to. Vista's `remote-access.md`,
"the command app is the operator's to create": *confirmed*; the access tool now says when it
is missing.

**Not checked by any test.** That a sandbox's read-only store is recognised for a client
whose words differ from the three seen.

## 2026-12-18 — First live submission through a route tool

`tools/remote-sfapi.py submit` sent its first real job, on Perlmutter, under an operator's
declared account and ceiling. The tool's tests before a submission passed against the live
service (checker and receipt, facility health, equal checksums), the scheduler accepted the
script by path, and the job ran to completion; its state and accounting were then read with
the same tool's `job`. Until now only `--check-only` had run on any route. Not shown by this:
the submit calls of `remote-tapis.py` and `remote-iri.py`, which share those tests but send
the job their own way; `ROADMAP.md` R.4 still lists both.

## 2026-12-18 — A login client that cannot reach its service is not a refused login

**What changed.** `tools/remote-access-status.py`, `tools/remote-iri.py` and
`tools/remote-globus-https.py` recognise a client's connection failure and report "could not
reach its service", as `could not check` in the access tool, where they reported a refused or
expired login. One test each.

**Why.** From an agent sandbox that had not allowed the sign-in host, the access tool reported
a machine's Globus sign-in as `refused` while the same sign-in worked in the operator's
terminal. The client had said `GlobusConnectionError`; only a read-only credential store was
being recognised. `conventions/agent-sandbox.md` already says a login that fails inside a
sandbox is not checked; the tools now apply that to the second way it happens.

**Limit.** Recognition is by the client's words: a connection error, a name that does not
resolve, a refused or unreachable network, a timeout. A client that words it otherwise still
reads as refused. Seen live for the Globus client only; the token-helper case is by stand-in.

## 2026-12-18 — First live submission with the IRI route tool

`tools/remote-iri.py submit` sent its first real job, on Aurora, under an operator's declared
account and ceiling. The job specification built from the script's `#PBS` lines was accepted
as generated, and the job ran to completion; the scheduler's own record showed the queue,
account, walltime and filesystems as generated, with the placement and per-node selection the
facility adds. This settles the point the tool's first entry left open: **a script that
carries `#PBS` lines runs, as `/bin/bash -l SCRIPT`, exactly as one without them.** The script
was uploaded and its outputs copied back with `tools/remote-globus-https.py`, and copies were
compared with checksums from `remote-iri.py checksum`.

**What could not be done.** The budget ledger was bounded, not reconciled. This API reports a
job's state and exit code and no walltime; a scheduler query run inside the job is taken
before the job ends; and the machine's command route was unavailable that day. The reserved
amount was reduced to an upper bound from the times at which polling saw the job start and
finish, and marked provisional. `ROADMAP.md` R.4 now lists a way to read a finished job's
walltime without a command route.

## 2026-12-18 — First live submission with the Tapis route tool

`tools/remote-tapis.py submit` sent its first real job, on Vista, under an operator's declared
account and ceiling. The facility's health could not be read, so the tool submitted only with
`--operator-informed`, after the operator had been told so and had been shown the partition's
state from a login node. The job waited for a full partition, ran to completion, and its
state and accounting were read with the same tool's `job`. With this, each of the three route
tools has submitted a job that ran.

**A cost worth knowing.** Every `run` and `job` call through Tapis takes about a minute,
because Tapis runs it as a job of its own on the login node. Watching a queued job by polling
is therefore slow and leaves one Tapis job directory per poll; ask the scheduler for its
estimated start once and wait for it.

## 2026-12-18 — QUDA `develop` drain, `00c7ef33d` to `c1224c588`

The QUDA leaves were brought up to `develop` at `c1224c588`, sixteen first-parent merges past
the commit most of them were observed at. `tools/run-upstream-drift` flagged 37 leaves; six
read-only reviewers read the merges against them, and the highest-impact findings were checked
again against the source before any edit. Nothing was built or run: every new statement is
`source` evidence and says so.

**One commit, by operator instruction.** `modes/developer.md` asks for one merge and one fact
class per commit. The operator judged sixteen merges too many for that and directed a single
commit for this drain. The approval gate was kept: the edits were shown and approved as four
numbered batches.

**Decisions the operator made.**

- `QUDA_ENABLE_P2P_FORCE=1` is the default wherever GDR is on and peer-to-peer is not disabled,
  to keep the policy set earlier builds had under GDR. It rests on source reading, so
  `ROADMAP.md` X.21 owes the measurement.
- The source-backed half of the float-float review was admitted and the deferred-decision row
  rewritten; measured precision floors stay out.
- The time-slice smearing defect was admitted as a version-scoped warning on MILC's
  `WANT_GSMEAR_GPU`, not reproduced.

**Existing statements reconciled.**

- `software/quda/runtime-environment.md`: the `QUDA_ENABLE_P2P` row, the `p2p=7` witness and
  the two-node experiment were amended, each scoped to builds through `200cc07d5`; the
  `gdr=1` witness was confirmed.
- `software/quda/internals/rank-placement.md`: the two sentences on a two-rank guard were
  deleted, because the guard existed only for negative `QUDA_ENABLE_P2P` values and is gone;
  the hostname test was amended to exclude MNNVL builds.
- `software/quda/internals/autotuning.md`: the `p2p=` multiplier was amended from a build-time
  constant to the run-time mask.
- `software/quda/interface-layers.md`: `qudaExactCurrent` was removed from the adapter-debt
  list; the other three functions were confirmed.
- `software/quda/development.md`: the `compare_link` and outer-product-reference defects were
  amended to fixed-by-merge; the warning-suppression and `raw_pointer()` statements were
  confirmed.
- `software/quda/solvers/staggered-multigrid.md`: the batched-GCR update test and the
  `fixed_iteration` condition were amended; `software/quda/solvers/staggered-memory.md`
  records that the MMA observation's own invalidation condition has been met.
- `software/qio/parallel-singlefile-writes.md`: the reversed test names were amended to fixed;
  the QIO #19 and QUDA #1655 warnings were confirmed and stay.
- `machines/horizon/notes.md` and `software/quda/build.md`: the CMake minimum was amended.

**The full re-read.** The first pass was merge by merge and left most leaves flagged. On the
operator's question a second pass went leaf by leaf: six reviewers re-read all 34 flagged
leaves in full against `c1224c588`, and their findings were spot-checked against the source.
Every QUDA citation that describes current behaviour now points at that commit, body line
numbers moved with them, and `observed_on` moved on each leaf that was fully re-read and holds.
The pass found errors the merges did not cause, each amended: in
`software/quda/solvers/eigensolver.md`, the convergence test (`tol` times the Ritz value, not
`tol`) and the `a_min` option spellings; in
`software/quda/solvers/staggered-multigrid/coarse-deflation.md`, the Krylov rotation, which
the MILC interface runs unbatched; in `software/quda/solvers/staggered-multigrid.md`, `cacg`
and `cg3nr` listed as coarsest solvers the MILC parser does not accept; in
`software/quda/internals/managed-memory.md`, which allocator prefetches; in
`software/quda/profiling.md`, which HISQ force directions are template parameters. It also
corrected two sentences written earlier the same day, on when a coarse solver's
`compute_true_res` copy is taken and on the operator norm estimate printing only on
completion.

**What was not done.** Three leaves still flag, by design:
`software/qio/parallel-singlefile-writes.md` and
`software/quda/internals/error-exit-teardown.md` keep the commit of the runs they record, and
`software/quda/profiling.md` keeps one citation to a file since removed, which it names as the
earlier location. `software/quda/solvers/staggered-memory.md` and
`software/quda/internals/staggered-mg-setup-allocation.md` kept their `observed_on`: their
inventories were not re-derived at the new commit. Whether the padded-batch stall in
`software/quda/solvers/staggered-multigrid/diagnostics.md` can still occur was not
established; it needs a run. Citations in tool comments were left at their pinned commits.
Stack records were not touched: several carry `p2p=7`, `--unit-gauge true` or CCCL `v3.3.4`,
which a rebuild at the new commit will not reproduce.

**One more merge, the same day.** PR #1680 merged as `1739a0b6b` while the drain was open, and
the operator asked for it in the same commit. It only adds code: four resident momentum and
gauge save and restore calls for force-gradient integrators, with MILC wrappers and a feature
macro. Its whole diff was read. No existing statement needed amending; the calls are recorded
in `software/quda/interface-layers.md`. Citations into the four files it touched, and
`observed_on` on every leaf already at `c1224c588`, moved to `1739a0b6b`; citations into files
it did not touch stay at `c1224c588`.

## 2026-12-18 — MILC `develop` drain, `ab5011f5` to `75ae2b12`

The MILC leaves were brought up to `develop` at `75ae2b12`: one direct commit (`57a1782c`) and
pull requests #103, #105, #106, #107 and #112 past the commit most of them were observed at.
`tools/run-upstream-drift` flagged 14 leaves. The whole upstream diff was read, and each flagged
citation's claim was read against the new source before it was moved. Nothing was run on a
machine. One commit, as for the QUDA drain; the edits were shown and approved as one diff.

**What was admitted.**

- The force-gradient targets of `ks_imp_rhmc` (PR #112): targets, the two extra input lines, the
  run-time record, the requirement on QUDA, and the `n_pseudo 0` fix. `source` evidence; not
  built or run.
- A compile failure from `57a1782c`: the guard added to the host `project_out` in
  `generic_ks/f_meas_current.c` is malformed, so the `ks_measure` current targets compile only
  with `WANTQUDA` and `WANT_CURRENT_GPU`. Checked by preprocessing the file with the flags of a
  default CPU `ks_measure_current_hisq` build; the full build stopped earlier, on the QIO header.
- The index fix in MILC's host read of a QUDA-written eigenvector file (PR #103).
- The MPI-IO piece size (PR #106). The reason, an integer overflow in the ROMIO of Open MPI 4 and
  earlier, is the pull request's own statement and was not reproduced.

**Existing statements reconciled.**

- `software/quda/interface-layers.md`: "MILC `develop` at `75ae2b12` has no caller", written in
  the QUDA drain the same day, was wrong at the commit it names and was amended. The three
  properties of the save and restore calls were confirmed.
- `WANT_CURRENT_GPU`: the entry in `software/milc/project.yaml` was amended. The statements in
  `software/milc/applications/ks-measure.md`, `software/milc/quda-host-helpers.md`,
  `software/quda/internals/milc-deflation-space.md`, `software/milc/applications/ks-spectrum.md`
  and `software/quda/build-profiles.yaml` were confirmed: each concerns a build with the switch
  set, or a revision before the guard.
- `reload_mpiio` and `save_mpiio`: `software/milc/internals/gauge-io-cost.md` was amended, its
  summary included. The locking statements in `software/qio/parallel-singlefile-writes.md` and
  `machines/vista/notes.md` were confirmed; the piece size does not bear on them.
- Eigenvector files: "a regular file is read as a MILC SciDAC file" in
  `software/milc/internals/eigenvector-sources.md` was amended to include the QUDA-written case.
- `free_lattice()`: the statement in `software/milc/quda-host-helpers.md` was amended; the order
  before `finalize_quda()` and the sole managed-memory caller were confirmed.
- No statement about `n_pseudo`, the integrator, or the Polyakov loop existed before this entry.

**Citations.** 33 citations into changed files moved to `75ae2b12`, with six in-body line
numbers. Two in the RHMC guide had pointed past the end of their files and were given real
ranges. `observed_on` moved on eleven leaves. It stayed on
`software/qio/parallel-singlefile-writes.md` and `software/qmp/binary-reduction.md`, which record
runs at their commit. The drift tool then reported no MILC leaf to review.

**What was not done.** PR #107 and `free_nn_gathers` from PR #105 were not admitted: no handbook
statement concerns them. Leaves the tool did not flag keep their MILC commit, their cited files
being identical at `75ae2b12`. Stack records were not touched. The full re-read and the
`ks_measure` QIO fact, both left out of the first pass, followed in the second pass below.

**Second pass.** At the operator's request five reviewers re-read all 31 files that cite MILC
against `75ae2b12`, each statement against the source: about 580 statements, of which about
510 held. Each finding acted on was checked again against the source before the edit. All the
defects predate the drain except one in the `project_out` warning above.

Statements that were wrong and were amended:

- `software/milc/applications/ks-measure.md`: `deflate` is read per mass, not per set;
  `tol_restart` and `file_number_of_eigenpairs` predate `d17e9559` for a CG-plus-eigensolver
  build; `ks_measure`'s own setup prints no lowercase `error in input:`.
- `software/milc/applications/ks-spectrum.md`: the double baryon sum is absent at the observed
  revision, not present; fermion links do not survive between input sets; a QUDA-deflation
  build never called `ks_eigensolve_QUDA` from `ks_spectrum`.
- `software/milc/project.yaml` and `software/milc/quda-host-helpers.md`: `WANT_CL_BCG_GPU` does
  not define `USE_GAUGEFIX_OVR_GPU`; the multigrid cleanup in `finalize_quda()` was under
  `USE_CG_GPU` before `d17e9559` too.
- `software/qio/parallel-singlefile-writes.md`: the eigenvector reload's status is acted on
  from `d17e9559`; the "unchanged at `a5f8f9fa`" statement was narrowed to match.
- `software/milc/internals/gauge-read-dispatch.md`: the LIME header is zero-filled, not
  unassigned, so the parallel reader sees natural order.
- `software/quda/solvers/staggered-multigrid.md` and `software/quda/solvers/staggered-cg.md`:
  the first solve after creation no longer reports an update line, which the leaf's own
  earlier section already said; a block multigrid solve prints `fn_QUDA`, not `fn_QUDA_MG`.

The `project_out` warning written in the first pass was amended: the current targets cannot
compile under CMake at all, and the guard was meant as a run-time stop, not a build stop.

About thirty statements were made more exact without changing their sense, among them the
clean-proofread end marker, the comment positions a bare `scanf` forbids, `GS_TIME` and the
default `CTIME`, `WANT_MULTIGRID` outside `WANTQUDA`, the literal eigensolver struct size, and
MILC's L2-only convergence flag. Two facts were admitted: no `ks_measure` target compiles
without QIO at `75ae2b12`, observed in one build, with `software/milc/build.md` amended to say
its no-QIO statement covers `ks_spectrum` only; and the `random_complex_wall` normalization
runs off the time slice, read from source and not run.

Ten citation ranges were corrected: seven were too short for their claim, two ran past the
end of the file, and one showed the fixed baryon code where the bug was meant. `observed_on`
moved to `75ae2b12` on the fourteen re-read leaves that still carried an older MILC commit; it
stayed on the QIO and QMP leaves, as before, and on the two build-profile files.

Not acted on: findings that were observations with no wrong statement, and four statements the
reviewers could not verify from MILC source alone. The QUDA leaves were read for their
MILC-side statements only.

## 2026-12-18 — The Superfacility route tool moves past a refused client

From the laptop, Perlmutter's read client answered HTTP 403 while the submit client, made the
day before, worked. `tools/remote-sfapi.py` took the first recorded client allowed to do what an
action needs and never looked further, so every read (`get`, `job`) failed although the submit
client, which may also read, was valid. The tool now keeps every allowed client whose variable
is set, in the profile's order, and moves to the next one when the service refuses a token or
answers a call with 403, saying so on standard error. Any other answer is not retried, so a
request the service acted on is never sent twice. Three tests: a read reaches the second client
when the first is refused at the token endpoint or at the call; a refusal by every client is
still a refusal; an action only the submit client may make never falls back to the read client.
The first two fail on the earlier tool.

Statements about which client a read uses, checked: the tool's docstring (amended);
`machines/perlmutter/remote-access.md`'s variables table, "a client that may read (yellow or
above)" (confirmed) and the sentence after the key-file description (added); the test that an
unset submit variable still lets `job` run with the read client (confirmed). The access tool
checks each client separately and is unchanged.
