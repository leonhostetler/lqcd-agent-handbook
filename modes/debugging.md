# Debugging Mode

Debugging mode finds the cause of incorrect, unstable, or unexplained behavior and establishes
the narrowest justified correction. The mode is inferred and announced, and may run beside others: see [`conventions/work-modes.md`](../conventions/work-modes.md), which also names the crossings that need operator confirmation.

## Establish the task

Before editing, building, or running anything:

1. Obtain the problem statement and identify the code checkout, reproducer, expected behavior,
   and observed behavior. Detect repository and build state rather than asking for facts already
   available from the working directory.
2. If the operator has not already said, ask whether the task is **analysis-only** or
   **hands-on**. Hands-on means permission to edit, build, recompile, or run within the
   stated project scope; under the standing safeguards in canonical `AGENTS.md`, it does not
   authorize commits, pushes, pull requests, or scheduler submission.
3. Record the exact commit and branch, working-tree changes, build capabilities, runtime
   parameters, defaults, overrides, and relevant project instructions. Treat persistent notes
   as leads until reconciled with the current source and environment.
4. Resolve the machine, node type, and nearest validated stack. No matching stack is normal in
   debugging mode; report the unvalidated scope instead of treating it as established behavior.
   When the symptom is a build, link, or launch failure and a stack exists, compare with it
   first, as [`playbooks/build-lqcd-stack.md`](../playbooks/build-lqcd-stack.md) describes under
   "When a build, link, or launch fails". A way forward that turns off a capability the stack
   demonstrates follows
   [`conventions/capability-preserving-fixes.md`](../conventions/capability-preserving-fixes.md).

## Debugging method

1. Convert the symptom into an explicit correctness invariant. Trace the value or state that
   controls that invariant through every relevant construction and call path; distinguish
   control state from labels, diagnostics, and other presentation-only state.
2. When data are distributed, make invariant checks collective. A root-rank or single-partition
   scan establishes only local cleanliness. Reduce the failure predicate or count across all
   ranks and, on failure, retain a bounded localization record with rank, global index,
   component, and applicable right-hand side or parity. State explicitly when only local
   coverage was available.
3. Before calling a rerun a reproduction, compare a reproduction fingerprint: executable and
   input identity, RNG seed and state plus consumer order, rank topology and decomposition,
   tunecache, resident objects, and other persistent state. Regenerated data or a changed
   decomposition defines a different trial unless equivalence is demonstrated. If a symptom
   disappears, audit this fingerprint before attributing the change to a fix or to
   nondeterminism. For golden or reference artifacts, record both the producing code identity
   and the semantic contract they represent. An intentional correctness or normalization change
   invalidates an old golden result even when its filename and input are unchanged.
4. When algorithm semantics are uncertain, construct the smallest independent mathematical or
   computational reproducer. Prefer an existing result or a one-variable differential check
   before requesting another allocation-consuming run. Forward/adjoint duality, agreement
   between implementations that share a convention, and other self-consistency checks can all
   pass with the same normalization or boundary error; pair them with an independent oracle such
   as a free-field limit, analytic coefficient, host reference, cross-code comparison, or
   controlled convergence limit.
5. For an instrumented reproducer, minimize the work needed to exercise the invariant, not the
   rank count in isolation. Estimate completion time and resource cost from per-rank work and
   diagnostic overhead; fewer ranks can increase elapsed time. Prefer a topology already shown to
   complete, and keep it fixed across before/after comparisons unless topology is the tested variable.
6. Inspect what tests actually execute. Check defaults, test-harness rewrites, disabled
   features, and interactions among options; a parameter matrix is not coverage when the
   triggering feature is overwritten before execution. For distributed behavior, include a
   non-degenerate topology in which the affected halo, collective, or state transition must run,
   and retain a branch marker, topology record, or semantic event count as reachability evidence.
7. Treat compiler warnings as a set of root causes and reachability evidence, not a raw line
   count. Group repeated diagnostics by originating definition and configuration. Before
   suppressing or annotating an unused symbol, trace its intended callers and guards: an expected
   central routine becoming unused may mean the target path was compiled out or its dispatch was
   bypassed. Rebuild every affected legal configuration and compare the resulting warning set.
8. For interacting compile-time features, derive a state table from actual dispatch rather than
   option names. Distinguish capability, provider, owner, consumer, and cleanup state. Guard
   allocation, handoff, use, and cleanup by their own semantic preconditions; identical macro
   expressions are not required when the operations answer different questions. Compile the
   rare legal combinations that select different branches.
9. For an experiment intended to change control flow or remove work, derive the expected counts
   of semantically meaningful calls or markers from source before running it. Compare observed
   counts with that prediction. Counts can establish reachability and work removal; they do not
   establish numerical correctness, so pair them with an invariant or reference comparison. If
   source inspection says a path exists or is enabled while the predicted events never occur,
   treat the disagreement as evidence that an intervening state transition makes the path
   unreachable; reconcile the full state machine before blaming timing noise.
10. Put a correctness guard at the shared API or construction boundary when one exists. Express
    the supported invariant directly and reject every unsupported case, rather than enumerating
    only the failures known today.
11. When a fix changes transformed, cached, or restarted state, trace every representation
    through its write, read, restart, and external-output boundaries. Internal consistency does
    not establish that the boundary contract is correct.
12. Treat a change from eager to lazy work as a lifecycle change. Inventory every consumer and
    possible first-use order, the provenance metadata needed to interpret stored inputs, the
    operator, links, boundary conditions, precision, and persistent state present at the deferred
    point, and any output or save side effects that disappear when no consumer runs. Exercise
    cold-start cases in which the first consumer requests each supported transformed representation.
13. For dynamic-analysis campaigns, preserve a baseline pass without newly generated suppressions
    and classify findings by stack and provenance before adding narrow, documented suppressions.
    Track coverage by tool, configuration, and rank; a timeout leaves every unfinished cell
    incomplete even when earlier cells passed. Verify a fix by the disappearance of the targeted
    stack and its exact count or byte delta, not by an aggregate zero-error summary.
14. At host-device and other transfer boundaries, establish what each diagnostic tool can
    observe. Do not assume a host memory checker witnessed device-kernel writes or that a device
    sanitizer validated host-only work. Trace producer, transfer, and consumer before classifying
    undefinedness or ownership, then corroborate with a tool that observes the producer or with an
    independent checksum, reload, or result invariant.
15. Validate in layers: source mechanism, independent reproducer, compilation, focused runtime
    check, regression coverage, and integration exercise. State which layers were completed and
    never claim beyond the capabilities that were built and executed.
16. When a fault's only symptom is a secondary failure inside the error-reporting path, reduce
    scale to find the regime where the diagnostic survives rather than to make the fault go away.
    An error path that allocates, formats, or writes can itself be the thing that dies, in which
    case the message names the reporting failure and the real cause never escapes — confirm that
    by searching every log at the operating point for the expected primary message and reporting
    its count as zero, not by assuming it was absent. A fault that changes *character* with scale
    frequently has, below the operating point, a size at which it still fires and still explains
    itself; that regime is cheaper than an instrumented build and is the step to take before one.
    Relatedly, an allocator's abort message names the allocation that *detected* damage, never the
    code that wrote it, so it is a detector and not an attribution.
17. To attribute memory corruption to a library rather than to the caller, bracket the suspect
    entry point with an exerciser that forces the allocator through every bin class, including a
    large mapped allocation and a forced consolidation, and run it immediately before and
    immediately after. A clean pre-call result on every rank and a failing post-call result on
    every rank converts "something corrupts the heap" into "this call corrupts the heap", which is
    the claim a vendor report needs and the one a caller-side audit cannot reach.
18. When a failure looks like a scale threshold, hold the scale fixed and vary the formatting,
    encoding, or serialization parameter instead. A threshold that two units of scale straddle is a
    size limit on a *representation*, not on the thing represented — and the apparent threshold
    then moves with any parameter that changes the representation's density, so the same job can
    fail at a far smaller size under a different encoding. Establish which by measurement, because
    the two readings recommend opposite mitigations.
19. A conclusion drawn from a run in which several components moved together is not a controlled
    result, however decisive it looks. Before building on it, cost the single-variable version:
    once the fault's real trigger is known it is frequently reproducible at trivial scale, and a
    multi-component inference resting on a large run has been replaced by a three-leg test at two
    nodes in under a minute. Hold the *producer* of a disputed value fixed as well as the consumer.
20. State the founding assumption of every detector, and name the configuration in which it fails.
    A diagnostic whose validity rests on a condition that holds only in the degenerate test
    configuration produces false positives exactly when the work moves to the real one — in one
    recorded case the detector's only firing in its life was on the first leg with non-degenerate
    inputs, which was also the configuration the campaign was adopting as standard. Three rules
    follow. **A detector's two readings need not carry equal weight**: corroborate every positive
    against a second signal the run already emits, chosen so that a real event must move it — an
    event claiming a large state change while costing zero iterations is not credible. **A detector
    that has never fired on a known-true positive has not been validated**, so its silence carries
    no information; this is [`conventions/repeated-work.md`](../conventions/repeated-work.md)'s "a
    harness that cannot fail is the same defect as a guard that cannot fire", applied to a runtime
    diagnostic rather than to tooling. And **a detector that adds work inside the window it
    observes may mask the fault**, which is a live alternative explanation for its silence and must
    be listed beside "fixed" and "chance".
21. Before concluding an intermittent fault is fixed, compute what the clean streak actually
    excludes, at the *lower* bound of the fault rate rather than at its point estimate, and count
    **opportunities** rather than runs or legs. A rate estimated from two events supports readings
    from "overwhelming evidence of a fix" to "no evidence at all"; in the recorded case five clean
    opportunities left a better-than-even chance of a wholly unfixed fault, and seventeen were
    needed to exclude it. Where the answer is "not many", report the question as open. Paired runs
    that differ greatly in incidental timing — a cold-cache and a warm-cache execution of the same
    key, for instance — are a perturbation experiment nobody had to pay for: a fault that survives
    a large perturbation of its surroundings is unlikely to be suppressed by a small added
    operation, which discriminates "masked" from "fixed" at no cost.

## Permissions and safeguards

- In analysis-only work, inspect and report without editing, building, recompiling, or executing
  the target workload.
- In hands-on work, make only changes needed to test the stated hypothesis. Do not broaden a
  correctness fix into a feature, optimization, or refactor without operator direction. A
  feature or refactor is engineering mode, and an optimization kept because it measured better
  is tuning mode; either is announced as a shift.
- Never submit a scheduler job without an explicit campaign-scoped node-hour or GPU-hour
  ceiling and a working-directory budget ledger. Without both, prepare the job and give the
  submit command to the operator.
- Before any proposed submission, compare purpose, node count, walltime, and concurrency with
  the selected machine profile. When appropriate, prefer the documented debug or interactive
  class for faster turnaround. Record the suitability decision, selected class, and reason;
  this never overrides site policy or the budget rule.

## Tools and routing

Use the working project's instructions, the detected software profile, the selected machine
profile, and the nearest stack before applying machine- or software-specific advice. Use
`compute-sanitizer`, `valgrind4hpc`, or vendor diagnostics only when available and
appropriate to the suspected failure. Use `playbooks/build-lqcd-stack.md` when debugging
requires a new or rebuilt stack.

Load `conventions/batch-scripts.md` before writing, modifying, or reviewing any batch script or
preparing a submit command. A diagnostic rerun is still a submission, and debugging is where a
script is most likely to be edited quickly under pressure.

Load [`conventions/code-changes.md`](../conventions/code-changes.md) before writing a fix; what
its comments, messages, and tests may reference is defined there.

Load [`conventions/diagnostic-rigs.md`](../conventions/diagnostic-rigs.md) before designing,
scoring, or interpreting a diagnostic run made of several legs. Debugging is where rigs are built,
and a rig that is broken reports success — the evidence that would have contradicted it is the
evidence that went missing.

Load [`conventions/repeated-work.md`](../conventions/repeated-work.md) at each study or phase closure and at each work-mode change, to decide whether a procedure now repeated by hand should become a tool.

Keep raw outputs, diagnostics, temporary models, and run state in the working directory.
Only durable conclusions that pass the handbook admission and privacy rules may be proposed
for canonical knowledge.

## Done

Debugging is done when the cause is demonstrated or the remaining uncertainty is explicitly
bounded; the reproducer, environment, and violated invariant are recorded; any hands-on fix
is validated to its stated scope; and unresolved integration or regression risks are named. Before closing, run the automation checkpoint in [`conventions/repeated-work.md`](../conventions/repeated-work.md) and record its outcome, including candidates deliberately left manual.
A shift to engineering, performance, benchmarking, tuning, or production is announced under [`conventions/work-modes.md`](../conventions/work-modes.md).
