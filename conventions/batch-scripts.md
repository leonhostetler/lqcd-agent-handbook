---
title: Batch submission script safety and structure
summary: Invariants and required resolutions for writing, modifying, or reviewing a batch submission script on a shared system.
scope: [universal]
load_when: Writing, modifying, reviewing, or submitting a batch submission script, or preparing a submit command to hand to the operator.
evidence: operator
observed: "2026-09-24"
observed_on:
  requirements: batch-script-safety
review_by: "2027-08-28"
---

# Batch submission scripts

A batch script is the one artifact an agent writes that later executes on compute nodes with
the operator's full credentials. Nothing that constrains the agent's own tool calls
constrains it: no sandbox, no permission prompt, no approval step stands between the script
and the filesystem. Treat every line as code that will run unsupervised.

Nothing here names a scheduler. Directive prefixes, option names, and job variables come from
`conventions/scheduler-surfaces.yaml`, keyed by the machine profile's `scheduler.type`, with
any site override taken from the profile itself. Never write a directive or variable from
memory.

## Resolve these before writing a line

None of the four is inferable. Establish each, and say which are still unresolved rather than
choosing for the operator.

- **Node type.** From an explicit operator declaration, or the sole entry when a profile has
  one. A login host never reveals it.
- **Chargeable account.** See below — this is the one most often guessed.
- **Ceiling and balance.** An explicit campaign-scoped node-hour or GPU-hour ceiling must
  exist, with the current balance read from the working-directory ledger. Without a ceiling,
  prepare the job and hand the submit command to the operator; do not submit.
- **Scheduler class.** Compare purpose, node count, walltime, and concurrency against the
  machine profile's policy, and record the class chosen and why.

### The work must be projected to fit, and the limit belongs to the queue class

**No job should be submitted whose projected work cannot finish inside the limit it is
authorized for.** Project from *measured* stage times — setup, the slowest compatible recurring
unit times the number required, and the workload's own overhead — with a margin, and require the
total to fit. Where no measurement exists, the first job is itself the bounded probe that produces
one; that is a different thing from submitting a full run and hoping.

**The walltime limit is a property of the selected queue class, not of the site**, so never
hardcode it into a plan or a stop rule. Record the class, its limit, and where that limit came
from, and recompute whenever the class changes. The asymmetry is worth stating because it is easy
to get backwards: **a projection that fits a short queue also fits a long one; a projection that
fits a long queue says nothing about a short one.**

When the projection does not fit, the move is a bounded probe or a different queue — never a
submission in the hope that the work finishes.

### A record field may contain only variables, never a typed constant

Where a job writes its own provenance — the hierarchy it built, the state it started from, the
parameters it used — **every such field must be derived from the variable that drives the run.** A
hand-typed constant records what the author believed when they wrote the line, not what executed,
and the two part company silently the moment the script is copied and edited. The result is a
provenance record that is confidently wrong, which is worse than an absent one because nothing
downstream has reason to doubt it.

The exception worth naming is a value *computed* from the run's own inputs, which cannot drift from
them.

**One instance of this is not the fix.** In a recorded case the defect was found and patched, and
reappeared one event later in a line the patch did not cover — three times in all. When a typed
constant is found in a record, search every other field of the same kind rather than correcting the
one that was noticed.

### A runnable artifact is not one of these

**The presence of something that would run is not a precondition satisfied.** A workspace that
has submitted before is full of launchers, parameter files and input sets that still execute:
an earlier study's trial directory, a frozen campaign kept for provenance, a handoff or example
tree. None of them establishes a node type, an account, a ceiling or a scheduler class, and
finding one is not a reason to submit.

**The mechanism is that the two halves of a past submission decay at different rates.** What
made it legitimate — a live grant, a balance, a declared account, a verified baseline, an open
question worth the allocation — was external to the file and has since expired. What remains in
the tree is the executable half, complete and plausible, carrying no trace of the half that is
gone. A script cannot look expired, so its presence reads as permission when it is only
residue.

So treat a historical study directory as **evidence to read, not a template to run**. Where a
past launcher is genuinely the right starting point, copy it into the new job's own directory
and re-resolve all four preconditions from scratch rather than inheriting them — every value it
carries is a claim about a submission that already happened. The stale-account trap below is the
most expensive instance of this, not a separate rule.

### The chargeable account is never inferred

Operators routinely hold several submission accounts, and a wrong one spends someone else's
allocation irreversibly. Do not take it from a scheduler or environment default, from the
first row of an accounting query, from another script in the working directory, or from an
archived campaign script — stale accounts survive longest in old scripts. Enumerating the
available accounts and presenting them is useful; selecting one is not. **A single visible
account is still not a declaration**: what an agent can see is not necessarily what the
operator may charge for this campaign. Record it beside the ledger in the working directory,
never in the handbook.

## Filesystem discipline

**A batch script is append-only with respect to inputs and shared data: read what exists,
create what does not.** Treat everything under shared or project storage as an immutable
input. Copy a file into the job's own directory before doing anything to it; never edit a
shared script in place, never overwrite an input, and never write output beside an input
merely because that directory happens to be writable.

**Run-owned mutable state is the deliberate exception.** A tunecache, checkpoint, or restart
file inside the run directory or an explicitly designated cache path is written and rewritten
by design. The invariant protects inputs and shared data, not every byte on disk.

**Declare one run root and put every write under it.** It must be job-private, keyed on the
scheduler's job-id variable — and on the array variables when the job is an array, because
array tasks otherwise collide. Create it so that a collision is loud rather than silent: a
requeued job reuses its job id, and silently reusing a populated directory is exactly the
overwrite this section forbids. Anything written outside that root needs a destination the
operator designated explicitly.

**Destructive operations.** The following are illustrative, **not exhaustive** — treat an
absence from this list as an oversight, never as permission:

- removal or unlinking of anything pre-existing, including find-driven deletion and directory
  removal;
- **truncating redirection onto an existing file**, and its equivalents: non-appending `tee`,
  copying or installing over an existing target, in-place stream editing, replacing a symlink,
  extracting an archive over a populated tree;
- moving or renaming pre-existing project or shared files;
- recursive permission or group changes, ownership changes, filesystem creation;
- deletion driven by a synchronisation tool's delete flag;
- broad process or job cancellation.

The question that decides every case nobody enumerated: **name the approved writable root
this write lands under, or do not write it.** Do not add cleanup logic for tidiness. Leaving
temporary files behind is always preferable to risking data that cannot be recreated.

## Bind the ranks, and check the arithmetic against the allocation

**Binding is part of a validated stack, not a tuning option.** The stack records in this
handbook carry `cpu_binding` and `gpu_binding` under `runtime:` precisely because a run that
reproduces a stack's commits, toolchain and environment but launches with no binding has **not**
reproduced that stack. Nothing catches the omission: the lint has no notion of binding, no
validator compares a launcher against a stack's `runtime:` block, and the job does not fail. It
simply runs slower, or unevenly, indefinitely. Treat a stack's `runtime:` block as a
reproduction contract and diff the launcher against it before submitting.

**A stack record can be silent on a variable the run still needs, and a diff against silence
fires on nothing.** So diff the launcher's environment block against the defaults in
[`../software/quda/runtime-environment.md`](../software/quda/runtime-environment.md) as well,
export every row explicitly rather than inheriting one from a site module, and record each
value in force — set or deliberately unset — in the run's own manifest. That leaf also owns why
GPU-Direct RDMA is verified from the tunecache keys and never from the application log.

The failure mode is quiet in the way that costs most. With several ranks per node, many threads
each, and a thread-placement policy that spreads, dropping the binding wrapper lets every rank's
threads spread across all cores and all memory domains and overlap. There is no warning, and the
first symptom is a performance number nobody can explain — on a machine where the run that
produced it cost tens of node-hours.

### CPU and accelerator binding take opposite advice, and conflating them breaks the job

"Bind everything" is wrong, and the two halves must be stated separately:

- **CPU cores, host memory and the network interface: bind them**, per local rank, with an
  explicit mapping. This is what the validated stacks record.
- **Accelerators: do not restrict visibility.** Where the application library derives its device
  from a rank index counted across the node, making one device visible per rank aborts every
  local rank above the first. QUDA does exactly this, and the apparent workaround is worse than
  the problem — see
  [`../software/quda/internals/rank-placement.md`](../software/quda/internals/rank-placement.md),
  which owns the mechanism and the reason accelerator binding is recorded as *disabled* rather
  than merely unused.

A consequence worth stating on its own: because visibility must stay open, every rank's
pre-initialisation accelerator activity lands on the first device. Binding cannot fix that from
the launch environment; it has to be fixed inside the process. On Perlmutter that activity is
not hypothetical: GPU-aware MPI itself leaves one context per sibling rank on ordinal `0` of
every node of a multi-node job. The recommended response is to budget ordinal `0` for it; the
in-process fix, a preloaded constructor attached inside the per-task wrapper rather than on the
launcher, is measured at two nodes and untested at scale — see
[`../machines/perlmutter/gpu-aware-mpi-device-context.md`](../machines/perlmutter/gpu-aware-mpi-device-context.md).

### The wrapper's CPU indices must fit the cpuset the job actually holds

**When a binding wrapper names explicit CPU indices, the job must request at least as many CPUs
per node as the highest index it names, plus one.** Both sides are derivable — the wrapper's
ranges on one side, the surface record's per-task CPU count times its tasks-per-node option on
the other — so this is a check, not a judgement.

Getting it wrong kills every rank before the application is executed, with a complaint from the
binding tool that the CPU argument is out of range. **The discriminating signature is that only
the upper portion of each range is ever objected to**, the low half of every range going
unmentioned. That asymmetry identifies the cause uniquely: the cpuset is smaller than the
wrapper assumes, and **the fix is the allocation, not the wrapper.**

Four properties make this nastier than an ordinary mistake, and they are why it belongs in a
convention rather than a machine note:

1. **The wrapper is correct and unmodified.** It can be byte-identical to one that works at
   other node counts, so there is nothing in it to debug.
2. **The two halves live in different files.** The indices are inside the wrapper; the CPU count
   is a scheduler directive in the launcher. Neither is wrong alone and no diff shows the
   mismatch.
3. **It was invisible to static review, and this is the one of the four that tooling closes.**
   A reviewer sees a plausible directive and a plausible wrapper and nothing connects them, so
   `tools/check-batch-script.py` now derives both sides — the highest index named by the script
   or by a wrapper it references, against the per-task CPU count times the tasks-per-node count —
   and reports a mismatch as an error. It reports plainly when it could not read a wrapper, or
   when binding is by NUMA node rather than by index, rather than passing such a script silently.
4. **The per-task CPU count looks like a threading knob and is an addressing one.** On a machine
   with simultaneous multithreading the OpenMP thread count counts *cores* per rank while the
   scheduler's per-task CPU count claims *hardware threads* of those cores, so the two differ by
   the thread multiplier. **Setting them equal is the natural and wrong move**, and it produces
   a cpuset exactly half the size the wrapper addresses.

So resolve the node's **logical** CPU count from the machine profile rather than its physical
core count, and never infer one from the other without the profile's thread multiplier.

`tools/perlmutter-quda-bind.sh` is a worked example of both halves: it binds cores, memory and
the network interface per local rank, binds nothing about the accelerator, and its header states
the per-node CPU count its indices require.

**Its name carries two scopes because the script is two rules with different reach**, and that
is the general point rather than a detail of one machine. The CPU, memory and interface half is
machine knowledge and travels to any application at the same rank layout; the decision *not* to
bind the accelerator is application knowledge and travels nowhere. A binding wrapper adopted for
a new application therefore needs its accelerator half decided again from that application's own
device selection, even when the rest of it fits unchanged. A wrapper that silently assumes a
rank count is a trap rather than a default, and one that silently assumes an application is the
same trap a level up.

### Unbound ranks must not pin their threads

**Several ranks on one node that are not bound by the launcher must not set `OMP_PROC_BIND`.**
Either bind the ranks to disjoint cores, or leave the OpenMP runtime unpinned
(`OMP_PROC_BIND=false`). Never both unbound and pinned.

The mechanism is the OpenMP runtime building its places from the process's own affinity mask.
A bound rank sees only its cores, so its threads spread across those and nowhere else. An
unbound rank sees the whole node, and so does every other unbound rank on it: each computes the
same place list independently and pins thread *k* to the same core as every other rank's thread
*k*. Thread 0 of every rank then shares one core. That is the thread that drives the accelerator
and the communication library, and it spends its time spin-waiting on both, so the ranks
timeshare it in scheduler slices and every synchronisation stretches to that timescale.

**The failure is numerically silent, and it looks like a communication fault.** `[experiment]`
Four MILC ranks on one four-GPU node, with QUDA and one variable moved per leg. Unbound with
`OMP_PROC_BIND=spread`, each multi-GPU dslash took 13 ms, and the solve ran about 650 times slower
than on one GPU while converging correctly. Unbound with `OMP_PROC_BIND=false` it took 42 us, and
bound to 36-core blocks with `spread` it took 41 us. `OMP_DISPLAY_AFFINITY=true` showed thread 0 of
all four ranks on core 0 in the slow leg. QUDA's own CG test, launched unbound the same way, was
not affected, because its hot path enters no OpenMP region, which is where pinning takes effect.
So whether an application is exposed depends on its own host code, not on the library under it.

**Look for it where a launcher unbinds ranks you did not ask it to.** A site wrapper that runs a
subset of the allocation, or a launch whose binding option was dropped, produces unbound ranks
while the environment still carries the pinning policy from a template written for bound ones.
A rank count of one is safe: a single process has nothing to collide with.

## Instrument the run before you need the number

**In every work mode except production, a job on accelerated nodes runs the accelerator
memory monitor in the background for the whole run.** In production it is optional and still
useful for triage. The monitor belongs in the script from the start; it is not something
added after a run has already disappointed.

**The mechanism is that an application's own memory counters are printed on a clean exit, and
the runs that most need those counters do not have one.** A library that reports its
high-water allocation during teardown reports nothing when the process is killed by the
out-of-memory handler, by a signal, or at a walltime limit — which is exactly the set of
outcomes where the memory figure decides the diagnosis. **A background monitor is therefore
not redundant with those counters: it is the only source that survives the failure it exists
to explain.** A capacity model is not a substitute either, since a model predicts named
allocation phases and the peak can fall outside all of them.

Where nothing sampled, say so. A run with no telemetry yields `unknown`; do not infer a peak
from a scheduler summary or from a model ([`running.md`](running.md)).

### Run it as a plain background process, never as a job step

```bash
"$handbook/tools/monitor-gpu.sh" <interval> [vendor] > "$run_root/gpu-telemetry.out" 2>&1 &
monitor=$!
trap 'kill "$monitor" 2>/dev/null || true' EXIT
```

**The trap stops the monitor only when the script exits, which is after its last line.** A
teardown that copies, hashes or parses the telemetry file before then reads a file the monitor is
still appending to, so stop and reap it first — `kill "$monitor"`, then `wait "$monitor"` — and
keep the trap for the paths that never reach teardown. `[observed]` once, in a dry run whose stubbed
`sleep` made the monitor write continuously: a launcher that verified each copy by size and checksum
recorded the telemetry copy, and with it a clean job, as failed. On the machine the race needs a
sample to land between the copy and the check, which a short interval makes likely rather than rare.

**No parallel launcher appears in that command, and that is the whole point.** Launching a
sampler across the allocation through the parallel launcher creates a **second job step**, and
job steps do not share an allocation by default. A launcher that did exactly what an earlier
version of this leaf required — background sampler, across all nodes, bounded, non-fatal —
made the *application* step uncreatable for the entire job:

```text
srun: Job <id> step creation temporarily disabled, retrying (Requested nodes are busy)
error: *** JOB <id> ... CANCELLED AT ... DUE TO TIME LIMIT ***
```

The application never started, no log was written, and the sampler recorded an empty device on
every node for the full walltime. **The instrument added to satisfy the rule is what prevented
the measurement**, and it cost a whole multi-node allocation.

Two properties made it worse than an ordinary mistake, and both are general. It was
**invisible to static review** — the script satisfied every stated property and the handbook's
own lint passed it. And **step creation retries rather than failing**, so the job did not fail
fast and cheaply; it held the allocation doing nothing, which is the most expensive available
outcome. Where a job does create steps, bound that retry so a launcher defect becomes a cheap,
loud failure rather than a silent wait: a false abort costs one requeue, a silent wait costs
the job.

### What the monitor has to satisfy

`tools/monitor-gpu.sh` satisfies these in a few dozen lines of shell; the list is here
because a replacement must satisfy them too, and each item has a failure behind it rather
than a preference. **Keep such a replacement small.** This script runs inside the allocation
alongside the work, so every branch in it is a way to lose a run; the offline reader that
parses its output can afford care because its failures cost nothing but a re-read.

- **It dies with the job.** The *arrangement* is what guarantees this, not a timer inside the
  script: a plain background child of the batch script shares the job's process group and is
  reaped with it, and the `trap` above covers an ordinary exit. This is the one property the
  no-job-step form gets for free that a job-step sampler has to engineer, and it is why the
  monitor needs no deadline of its own. A monitor that survives its job is the watch defect in
  [`running.md`](running.md): a stale one cannot be told from a live one. Keep it a child of
  the job; never launch it detached.
- **It cannot fail the job.** A missing or unreadable accelerator tool degrades the record
  without costing the allocation. Record the absence; do not make it fatal.
- **Its vendor tool matches the machine profile's declared accelerator vendor**, never an
  assumption about the hardware. Resolve the vendor from the profile, then use the monitor for
  it. `monitor-gpu.sh` takes that vendor as its second argument: `nvidia` (the default) or
  `intel`, whose one parse of `xpu-smi` is `tools/xpu-smi-memory-rows.sh` and needs
  `xpu-smi` 1.3.5 or later. There is no AMD monitor yet, so on an AMD machine this rule cannot
  currently be met and that gap is recorded rather than papered over with a branch that only
  reports its own absence.
- **It reports every device on the node.** The vendor query is unfiltered, which is what makes
  per-device asymmetry readable — the observable that most often identifies which device
  exhausted its memory. A monitor that constrains itself to one ordinal cannot answer that,
  and looks healthy while failing to.
- **It records its own sampling period beside the samples.** A peak read at an unrecorded
  period is not a bound.
- **Its output is machine-readable, with a fixed field order and a header written once**, kept
  in its own file rather than interleaved into the application log. Take the field order from
  the vendor tool's *query* interface, never by parsing its human-readable table: the table is
  a presentation format that moves between driver releases, and parsing it would take exactly
  the exposure this handbook refuses to take for `rocm-smi`. Both shipped collectors emit the
  same seven fields, so one reader serves both.

One property it does **not** satisfy, deliberately: it covers **one node**, which the next
section states rather than hides.

### Choosing the sampling interval is the one decision left to the script's author

Everything else about this instrument is fixed. The period is not, because it cannot be:
**it must be short relative to the shortest phase whose peak has to be attributed.** A period
chosen for a long run can produce *zero* samples inside a short terminal phase, which is
indistinguishable from a phase that allocated nothing.

So the agent writing the script chooses it from the run's expected phase structure, and
**states the chosen interval and the reason for it to the operator** rather than burying it in
a command line. "10 s, because the shortest phase this run must attribute a peak to is the
coarsest eigensolve at roughly two minutes" is a reviewable statement; a bare `--interval 10`
is not. This handbook asserts no default period, because a default would be the handbook
claiming a sampling rate it has not measured — so the monitor requires the interval as its
one argument and refuses to start without it.

Sampling costs a negligible fraction of a node and buys the only memory figure an aborted run
will ever have, so **bias the choice toward sampling more often than seems necessary.** The
expensive mistake is the interval that was too coarse to resolve the phase that failed.

**Presence is not periodicity.** A static reviewer, including `tools/run-batch-script-check`,
can see that a monitor is invoked; it cannot see that it ran, covered the run, or wrote
anything. Confirm the output exists and spans the run before treating a missing peak as a
measured absence.

**Nor is the recorded interval the achieved period.** The header records the interval the
monitor was asked for; a vendor query that costs a large fraction of it stretches the real
period silently. One monitor asked for 2 s and sampled about every 9 s. The reader below
measures the achieved period from the samples' own timestamps and warns when it exceeds the
recorded interval, so qualify a peak by the achieved period, never by the header alone.

### It samples one node, and that limitation travels with every peak

The monitor covers the node the batch script runs on. **The node that exhausts its memory is
not necessarily that one**, so a peak read from this file is a **floor** for the allocation,
never the allocation's maximum. Say so wherever the figure is used; it does not stop being a
useful number, but it stops being the number people assume it is.

Sampling every node would remove that limitation, and it is the obvious thing to reach for
when a question genuinely requires attributing a peak to a particular node. **As a separate job
step it has never been done successfully here.** It needs a second job step, which is the
failure above, so both the monitor step and the application step must opt into sharing the
allocation — the option name belongs in [`scheduler-surfaces.yaml`](scheduler-surfaces.yaml),
not in prose — and a step launched at one task per node **inherits the job's per-task
accelerator allocation**, so with one accelerator per task the device cgroup hides the rest and
the sampler sees ordinal 0 only. Relaxing *binding* does not relax the *allocation*, and the
resulting file looks entirely healthy: right field order, right period, full node coverage,
three quarters of the devices missing.

**From inside the application's own step it has worked on one machine** `[experiment]`.
- **The arrangement:** a per-rank wrapper in the launch line. On the rank with local rank 0 of
  each node, it starts the sampler in the background before exec'ing the application, with a
  watchdog that stops it when the application exits. There is no second step, so nothing needs
  sharing, and the sampler sees whatever devices the application's step sees. There, that was
  all four GPUs per node, because the scheduler did not constrain devices and the application
  ranks left every device visible.
- **The evidence:** on 27 nodes, one job moved only the sampler: none, every node at 2 s and at
  10 s, the batch node only. No leg moved beyond the 0.2–0.3 % noise floor. Several more
  27-node jobs then sampled every node and every device with no failure.
- **The limits:** it is scoped to that machine, launcher and device policy. Where the scheduler
  constrains each step's devices, or the ranks narrow their own visible devices, check the
  ordinals as below; one task per node still sees only its own allocation.
- **Before relying on it:** prove the expected number of distinct device ordinals on every node
  before the application starts, and gate the rest of the job on that check. The rig's clock
  gate did exactly that. Keep the sampler's exit work short, for the reason in
  [`diagnostic-rigs.md`](diagnostic-rigs.md), "A teardown marker can also fail the other way".

`tools/gpu-memory-sampler.sh` remains in the tree as the fixed-field sampler that arrangement
would use. The script itself runs; what has never completed successfully is the arrangement
around it. **Treat all-node sampling by a separate step as untested work to be designed and
negative-tested on its own merits, not as a documented option to switch on.** For any
arrangement, prove the expected number of distinct device ordinals appears before the
application starts, because discovering otherwise at reconciliation wastes the whole
allocation.

### An instrument is a script plus a way to read it

**Shipping only the collector is how a measurement gets lost.** A collector writes samples,
not an answer: somebody still has to reduce thousands of rows to a per-device peak, and if the
reader and the format have drifted apart it will report a complete, healthy file as empty.
That has happened — a 148 KB file was declared to hold no parseable sample rows, and its peak
had to be recovered by hand. Keeping one field order across every collector is what stops that
recurring; adding a second output format is what causes it.

Read it with `tools/extract-gpu-telemetry.py`, which reports per-ordinal peak, capacity,
headroom, sample count, the recorded interval, the achieved period, and the spread across
ordinals. Three of its
behaviours are requirements of any replacement, each from a recorded defect:

1. **A zero peak is a measurement, not missing data.** The devices were sampled and held
   nothing. Collapsing that into an empty result loses the distinction exactly when it
   matters, because the two invite opposite next moves.
2. **It strips a parallel-launcher rank label.** A monitor ever launched under a launcher's
   line-labelling option prefixes every line, and an unstripped prefix silently breaks every
   match — producing the same empty result as an absent file.
3. **It reports no margin verdict.** The required operational headroom is a policy value, not
   a property of the telemetry; embedding one would make a policy change invisible. It reports
   capacity and headroom and lets the caller compare.

**Evidence and scope:** mechanism, universal to accelerated jobs under any scheduler. The
clean-exit limitation is a property of how libraries report teardown counters and is expected
to transfer. The step-contention failure is scheduler semantics rather than site-specific. No
sampling period, overhead figure, or per-vendor field layout is asserted here: establish each
against the tool actually installed. The Intel layout was established that way, against
`xpu-smi` 1.3.5 on Aurora, including a known allocation that moved the reading by the
amount held; the helper's header records what was run. AMD monitoring is unimplemented in both halves of the
pair, which is recorded rather than guessed at.
### Record what the scheduler already measured, before the job exits

**Every batch script ends by writing two scheduler records into the run root**, for this job's
own id, using the commands the surface record names: the **controller's job record** and the
**accounting record**. The last two lines of the script are enough.

They are not one query written twice. They differ in what they hold and, decisively, in **how
long they survive**:

| Record | Holds | Lifetime |
|---|---|---|
| controller job record | the allocation as requested and granted — nodes, tasks, CPUs and memory per node, limits, placement | **purged a site-configured interval after the job leaves the queue**; typically minutes |
| accounting record | per-step sampled maxima and final state | persists, and can be re-queried later |

**The first is the reason this belongs in the script at all.** It is the half nobody can
reconstruct afterwards, and it is the half the per-node memory comparison needs. A job that does
not capture it has lost it.

The second is a cheap snapshot rather than the measurement, for the reason below.
**The comparison this feeds cannot be reconstructed from memory either.** Attributing a
failure to host memory requires the job's *own* requested memory per node, divided by its
node count and then by ranks per node; a site-wide node capacity and a job-wide mean both
give the wrong answer ([`running.md`](running.md)). Both halves live in the job record, and
they are cheapest to capture while the job still is one.

Four properties, and the first two decide how the number may be used:

- **The per-step maximum is sampled, at the accounting system's own gather period**, so a
  short-lived peak can be missed exactly as a too-slow accelerator sampler misses one. Treat
  it as a **lower bound** on what the step actually held, never as the peak.
- **It is a maximum over the step's tasks, reported against the node that set it** — not a
  job-wide mean and not a per-node table. Record that node: the ceiling is per node, and the
  kill lands on the busiest one.
- **The step must have finished for its figures to be complete, and at teardown the job has
  not.** This is where an earlier form of this rule contradicted itself: it demanded the
  accounting record in the script and justified it with a reason that holds only for the
  controller's record. A teardown block runs while the job is still running, so the sampled
  maxima are not finalised, and the observed result is not an error but **a row with every
  memory column blank** — a file that exists, is non-empty, passes a presence check and carries
  nothing, which is the confidently-wrong record this leaf warns about elsewhere.

  **So capture both, and re-query the accounting record once the job has left the queue**,
  preferring that copy where the two disagree ([`running.md`](running.md)). A still-running step
  is a different query again, and the surface record names that one separately.
- **It must not fail the job.** The accounting database can be unreachable, and this runs in
  the teardown path where a failing command substitution costs the terminal records — the trap
  described under *Variables and paths* below. Guard it, record the failure, and carry on.

## Variables and paths

**Use `set -uo pipefail` unconditionally, and decide `-e` deliberately.** Quote every path
expansion. `-u` and `pipefail` have no downside and catch the undeclared-variable and
silent-pipeline-failure classes described below. `-e` is different: it is a policy about what a
failure should cost, and the right answer depends on which resource is scarce and on whether the
job's units of work are independent.

**Fail fast when the job is one unit of work, or when a later stage consumes an earlier one's
output.** Continuing burns allocation producing nothing, or — worse — produces a later result that
rests on a broken predecessor and carries no sign of it.

**Do not fail fast when independent legs sit behind a queue wait.**
[`measurement.md`](measurement.md) records that queue time is charged per submission regardless of
how little the job does, and that node-hours and wall-clock are different budgets that can pull
opposite ways. This is where they pull opposite: exiting on the first failing leg saves that leg's
node-hours and forfeits the whole wait, and every leg that never ran must be re-queued from the back
before it yields any data. At a long queue and a short job the wait dominates by an order of
magnitude or more. Guard each leg's launch explicitly, record the failure, and continue.

Two obligations come with that choice, because removing `-e` also removes the thing that was
concealing weak scoring. **A failure that compromises a shared precondition must still stop the
job** — a filled filesystem, a truncated shared input, a corrupted cache — since every later leg
then runs against a broken environment and will be scored as though it did not; one recorded run
lost thirteen of fourteen legs exactly this way, and scored four of the wreckage clean. And **the
results block must run on every exit path** and distinguish *failed* from *never ran*, so a missing
leg is reported rather than silently absent. See
[`diagnostic-rigs.md`](diagnostic-rigs.md) for the leg ordering and validity gates this implies.

Note separately that `set -e` does not reach inside a job step launched by the scheduler's parallel
launcher — check that step's exit status explicitly, whichever policy is in force.

**A step with several tasks must end when any one of them fails, or it waits.** A rank that exits
early, for example on a device it could not find, leaves the others blocked in their first
collective. Unless the launcher is told to end the step when any task exits non-zero, the step stays
up until a time limit stops it. Whether it ends on its own is a site default, not a property of the
script. In one recorded job, every two-rank step followed a one-rank leg. In each of those steps one
rank aborted while the other sat out its step limit. The job then reached its walltime, and the
waiting cost two GPU-hours at a doubled charge rate. So every launcher step with more than one task
passes the parallel launcher's kill-on-bad-exit option explicitly
(`launcher_kill_on_bad_exit_option` in [`scheduler-surfaces.yaml`](scheduler-surfaces.yaml)). The
launcher's exit status then reports the failure, and the check above sees it.

**Give every launcher step its own time limit, set from the leg's measured or predicted
duration.** Kill-on-bad-exit covers a task that dies, but not one that hangs, and a library's error
path can hang instead of exiting. With a step time limit (`launcher_time_limit_option`), a hung leg
ordinarily costs its own limit plus a margin, and the legs after it still run. Without one, the hang
takes the rest of the job's walltime and every leg after it. Under the continue-past-failure policy
above, this is what keeps one bad leg from losing the job.

**The step limit cancels the step; it does not make the launcher return.** The scheduler ends a
step by signalling its tasks, and a task it cannot kill keeps the launcher waiting. In one recorded
job, a task on an accelerator that had faulted and needed a reset held the launcher past its step
limit until the job's own walltime ended it, and no later leg ran
([incident](../machines/perlmutter/incidents/2026-10-20-launcher-outlives-step-limit.md)). The
mechanism is inferred, and an outer bound that does not wait for the launcher has not been tested.
Until one has, do not count on the step limit to cap a leg's cost: keep the job's walltime near
the predicted total of its legs rather than padded, and run first the legs that must survive.

A site launcher recorded as
`scheduler.site_launcher` has options of its own. Establish its equivalents from its manual page
before relying on them; an unrecorded equivalent is unknown, not absent.

**Reference only variables the machine profile declares.** A profile records the filesystem
roots its site provides and, in its scheduler block, whether the site exports a node-local
temporary directory at all. An explicit `null` there means the site provides none; an absent
key means nobody has established it, so ask rather than assume. The mechanism matters: under
`set -u` an undeclared variable aborts the job, and without `set -u` it expands to nothing,
turning a path into an absolute one at the filesystem root.

**Command substitution takes the status of the command inside it, and that reaches teardown.**
`sum=$(checksum "$f" | field 1)` assigns the *pipeline's* status, so under `set -euo pipefail` a
missing file aborts the script at that line. In a teardown path this is doubly costly: the job
loses the terminal records it was about to write — including the ones that say how it ended — and
exits with a status describing the teardown rather than the run, so the failure is reported as
something it was not. Guard such assignments explicitly, or accept a failing status with `|| true`
where absence is legitimate, and never let the last records depend on a file that may not exist.

**An unbound variable inside a pipeline does not stop the script.** Under `set -u` a reference to
an unset variable aborts a non-interactive shell, except inside a pipeline stage. Bash runs each
stage in a subshell, so only that stage dies: the message goes to stderr and the script carries
on. `pipefail` does not catch it unless the pipeline's status is tested. A record line such as
`echo "UCX_TLS=$UCX_TLS" | tee -a "$log"` therefore turns the one line that would have exposed a
missing variable into a stray line of stderr. `[observed]`: a trial script exported a variable
that a later line of its inherited template unset. It passed its dry-run positive control; the
defect surfaced only in a sibling script where an unrelated error followed. Write record lines
as plain commands, one `echo ... >> "$log"` per destination, so an unbound reference stops the
job.

### The script's own directory is not `$0`, and modules resolve at start time

Two things a batch script believes about its own environment are established when the job
**starts**, not when it was written or submitted. Both failures are invisible on a login node, so
both survive careful reading and a dry run and fail only once the allocation is held.

**The script that runs is a copy.** Schedulers commonly stage the submitted script into a spool
directory owned by the system and execute it there, so `dirname "$0"` resolves to that spool copy —
not to the directory holding the job's inputs. One rig resolved itself this way and ran with no
inputs, no auxiliary files and nowhere writable: **zero of sixteen legs, on a full-scale allocation,
in thirteen seconds.**

**The submission-directory variable is not the job directory either.** It names wherever the
submit command was *typed*, and under the working-directory directive this leaf requires (see
"Directives and submission") the scheduler starts the job somewhere else: the directory the
directive pins. Submitting by absolute path from a campaign root — the normal procedure — makes
the two differ on every submission. A launcher that resolved its job directory from that
variable followed an earlier version of this recipe exactly, passed a dry run that had not
modelled the variable, and died in its own first assertion ten seconds into a two-day queue
wait. The assertion did precisely what it was written to do. It was the last line of defence,
and the only one.

**Resolve from `$PWD`, which the directive set, and assert.** Under a pinned working directory
`$PWD` is the one location the scheduler guarantees; the submission-directory variable is
diagnostic — record it, never `cd` to it — and `$0` is the spool copy.

**Where the scheduler has no working-directory directive, the script pins it itself.** The
surface record says so with a null working-directory option, and names where an unpinned job
starts instead — under PBS, the home directory. Make the script's first action a `cd` to the
job directory by absolute path, then resolve from `$PWD` as below. Everything else holds:
the submission-directory variable is still only where the submit command ran.

```bash
here=$(pwd -P)   # what the working-directory directive pinned; nothing else is authoritative
for f in <the files this job cannot run without>; do
  [ -r "$here/$f" ] || { echo "FATAL: $here is not the job directory ($f missing)"; exit 1; }
done
```

Keep the assertion — it is still right as the last line. But it fires at launch, after the queue
wait, so it must never be the first: `tools/check-batch-script.py` reports a location resolved
from the submission-directory variable under a pinned working directory as an **error** and one
resolved from `$0` as a warning, and `tools/dry-run-batch-script.py` runs the script with that
variable pointing away from the job directory, so the assertion fires on a login node instead.

**Modules resolve to whatever the site default is when the job starts.** A script that resets the
module environment or loads an unversioned module binds to the defaults in force at start time.
Across a long queue wait the site may have changed them: one job built under one programming
environment sat queued for roughly thirty-three hours, started after the site advanced its defaults,
and lost every leg in seconds to unresolved shared libraries from the previous accelerator-toolkit
major version. Nothing else about the run was wrong, and the rebuild then met an unrelated defect in
the newly-defaulted communication library, so the queue wait cost two submissions rather than one.

So **pin exact module versions in the script**, record the build-time module set beside the binary,
and have the job compare the two and abort on a mismatch rather than running into a link failure.
The exposure window is the queue wait, so it grows with exactly the jobs that cost most to lose.

**And check module state without a pipeline.** Piping a module command into another command runs it
in a subshell, so the environment change is discarded and the check reports on an environment that
was never established.

Never build a destructive target from an unvalidated variable, a `..` segment, a wildcard, or
command substitution. **Never rely on a preceding `cd` for safety** — a failed or unexpected
`cd`, a symlink, or a later edit to the script makes the target something else entirely.
Prefer creating new paths over recursive deletion of existing ones.

## Directives and submission

**Scheduler directives are writes too.** The output and error targets truncate by default, so
a review that only inspects commands will miss them; use the surface record's append option
when a job may be requeued. Pin the working directory and the output destination explicitly
rather than letting the scheduler inherit them — an inherited submission directory has already
put scheduler output somewhere it did not belong. Schedulers differ here in a way that
punishes assumption: some start a job in the submission directory, others in the home
directory.

**A batch script must not submit another job.** No nested submission or interactive
allocation unless the operator explicitly asked for a workflow that requires it. This is the
one mistake with unbounded, unrecoverable cost.

**No indirect destructive behaviour.** These rules follow the behaviour, not the syntax. They
apply equally inside another shell script, an inline interpreter command, an evaluated string,
an argument-dispatching helper, a generated script, a remote command, and any script the agent
itself wrote or modified.

## Review before submission

In this order, because the irreversible items come first:

1. Confirm the ceiling exists and the balance covers the reservation; debit at submit.
2. Confirm the account came from the operator, not from inference.
3. Proofread the input the job will consume, using the application's own parser, **now**.
   An application that validates its input before computing will reject a bad one at run
   time anyway — seconds in, having already spent the queue wait and the submission. The
   only moment this is worth anything is while the script and input are being written.
   MILC ships this as `prompt 2`, but **ten of its forty applications act on it and the
   rest run the real calculation instead**, so go through
   `tools/milc-proofread-input.sh`, which carries the list and refuses otherwise. Judge by
   the log, never by the exit code.
4. Read the complete script, including every directive.
5. List every command that creates, modifies, moves, or deletes, and every program or script
   it invokes.
6. Verify each write lands under a named, approved root.
7. Check for unsafe expansion, indirect execution, and nested submission.
8. Show the operator anything that could touch pre-existing data, and wait.
9. Run the script with every external effect stubbed, and prove each guard fires.

`tools/run-batch-script-check` mechanises the parts of steps 4 to 7 that a machine can
decide — nested submission, destructive operations, hardening, indirect execution, and the
directives whose defaults are unsafe. Pass `--machine` to enable the directive checks, which
need the profile. It is advisory: it reports what it examined and states plainly that
approved-root, invoked-program, and intent checks were not performed. Running it does not
discharge this review; failing to run it is not an excuse for skipping one.

When uncertain whether an operation could affect shared or pre-existing data, leave it out and
ask. A non-destructive alternative that costs disk space is always the better trade.

**Anything decidable before submission is decided before submission.** A guard in the script that
fires at launch has already spent the queue wait, and at a long queue and a short job the wait
*is* the cost: one launcher lost two days to a ten-second failure in its own first assertion. A
launch-time assertion is therefore the last line of defence, never the first. Whatever it could
decide from the script text and the scheduler surface, the checker decides at step 4; whatever it
could decide from the environment, the harness decides at step 9 by presenting that environment.
A script whose correctness rests on a launch-time guard alone is not ready.

**Where the frontend can intercept the submit command, it does.** `tools/install-submission-guard.py`
installs a pre-tool hook that refuses the surface's submit command unless the checker reports no
error and a current dry-run receipt shows the positive control passed and a negative test fired
(`tools/submission-guard.py`; `tools/check-submission-guard.py` reports at startup whether it is
installed). It acts only in a session launched through the handbook, fails closed when it cannot
run, and has no override: an operator who must submit an unchecked script does so from their own
shell. Both frontends speak the same command-hook protocol, so one shim serves both; Codex runs
a non-managed hook only after the operator reviews and trusts it in `/hooks`, and until then the
checker reports it as `configured`, not enforcing.

### Step 9: a guard that never fires looks exactly like one that passes

Steps 4 to 8 and the checker are **static**. They can tell you a guard is present and
plausible; **none of them can tell you it fires.** A guard with an inverted test, a variable
that is empty at the moment it is read, or a condition that silently exits zero reads as
correct on every inspection and protects nothing on the night. Submissions have been lost
this way, to defects catchable on a login node for no allocation at all.

So execute the script before submitting it, with everything that reaches outside replaced by
a stub. **`tools/dry-run-batch-script.py`, run through `tools/run-dry-run-batch-script`, is that
execution**: it does everything below and writes the receipt the submission guard reads. If it
cannot run your script, fix it and bump its version. Do not substitute a private harness — one
written by the session that wrote the script shares the script's assumptions and cannot surprise
it, which is how a launcher and its private harness came to agree on the assumption that killed
the job.

- **Run a copy, never the real job directory.** The point is to reach *past* the preflight,
  which means the script will create and write things.
- **A job directory that exists only on the machine is named, not faked.** A script prepared
  away from where it will run names its job directory by its path on the machine. Give the
  harness that path with `--job-dir-as`; it maps the path onto the job copy, as it maps the
  script's own directory. Without it the script meets an empty directory and its own
  job-directory assertion stops the positive control. The option maps a path and nothing
  else, so the receipt still certifies a start by the scheduler's submit command. `[source]`,
  harness 1.8.0. A script submitted to a machine from elsewhere is this case; read
  [`remote-machines.md`](remote-machines.md) before submitting one: it is submitted with that
  machine's route tool, which the submission guard recognises.
- **Present the scheduler's environment, not your shell's.** The working directory is what the
  directive pins, or, where the scheduler has none, where its surface record says an unpinned
  job starts; the submission-directory variable names a directory that is *not* the job
  directory; `$0` is a spool copy; the job-id variable is set, and so is the per-task CPU
  variable when the script's directive requests a count, as the scheduler sets it only then;
  nothing else the scheduler exports is, so an undeclared variable aborts here rather than on the
  machine. A harness that inherits the shell's environment tests a case the machine never
  presents — and every harness before this one did. Arguments the submit command passes to the
  script go in with `--arg`, one per argument; the receipt records them, but it certifies the
  script text, not an argument list.
- **Stub every external effect**: the parallel launcher and any site launcher the machine
  profile records, the modules system, scheduler queries, compiler or version probes, and any
  sleep. A launcher stub runs nothing, so a guard that reads launched output needs that output
  supplied (`--launcher-output`), and the receipt says nothing about the launch itself. Stub
  the submission command itself so that it **refuses** — a batch script must never submit
  another job, and the refusal turns that mistake into a visible failure. A stub answers on
  the stream the real command uses: a modules listing that arrives on stdout where the real
  one arrives on stderr certifies nothing about a guard that reads stderr, and the harness's
  modules stub answers both the listing and `module is-loaded` from the same record, so a drift
  guard written either way can be made to fire. A stub also changes what
  the real command changes: `module reset` rebuilds the job shell's library path, so a script
  that runs a real library check after it needs the site's values supplied at the reset
  (`--module-env`), not before it (`--env`). **On a login node without the accelerator driver
  those values are not enough for an `ldd` guard.** The driver's own libraries — for CUDA,
  `libcuda.so.1` and `libnvidia-ml.so.1` — exist only where the driver is installed, so a
  guard that refuses to launch on `ldd`'s `not found` stops the positive control on a correct
  script. Present what the compute node provides: link the toolkit's stub libraries under the
  driver's names in a directory outside the job copy, and append that directory to the library
  path given at the reset. Never weaken the guard to get past the dry run. The receipt does not
  record the harness's options, so write the stub directory into the job's own check record,
  where a later session repeating the dry run will look for it. `[inferred]` from where the
  driver installs its libraries, and `[observed]` once, 2026-10-27, with a QUDA-linked MILC
  executable on a GPU-less login node.
- **Make sure the stubs win.** A shell startup file or an exported shell function can put the
  real command back ahead of them; run with an empty environment, or the run silently tests
  nothing. A command invoked by absolute path bypasses every stub, and a program the script runs
  can hold such a path that the script never wrote: a test driver may record its launcher at
  configure time and call the real one from inside the dry run. Launch those cases from the script
  through a `PATH`-resolved launcher instead. The script can do the same to itself: an environment
  file it sources may prepend its own `bin` to `PATH`, putting the real launcher in front of the
  stub, and the dry run then executes it. An MPI distribution's init script is the usual case.
  `[observed]`: HPC-X's `hpcx_load` did this, and a dry run invoked the real `mpirun` on a login
  node; it refused to launch, so nothing ran. Where a script sources such a file, look for the
  launcher's stub line in the dry-run log and treat its absence as an unstubbed launch.
- **Do not fake anything verified by checksum.** No stand-in satisfies a hash, and those
  inputs are read-only, so leave them at their real paths. A guard that checks only a *size*
  can be satisfied by a sparse file, so even a very large input costs no space — but **confine
  every stand-in to the harness's own sandbox**, refusing a declaration that is relative,
  unexpanded, or outside it rather than creating it. A harness that created stand-ins wherever
  declarations pointed left hundreds of gigabytes of apparent, zero-block files in a workspace
  root.
- **A root rewrite reaches every text file in the copy, hashed inputs included.** The harness's
  `--rewrite-root` replaces the real root in each text file under 1 MiB in the job copy, not
  only in the script. So an input that names a rewritten root no longer matches its frozen
  checksum, and the script's own hash guard fails the positive control. The guard is right; the
  input's design is the defect. **Keep absolute roots out of checksummed inputs**: give the input
  a relative name and let the script create what it points to, for example a link from the
  invocation directory to an output directory outside the job. `[observed]` once: an MG
  parameter file that named its vector-output directory.
- **Two things the harness passes through untouched.** `--env` and `--module-env` values reach
  the script verbatim, so a root written there is the real one, not the sandbox mapping: give
  the rewritten form, or derive the root inside the script from a directive. And a `--stub`
  prints the same text for every argument, so a guard that queries one command about several
  objects — the commit of each of two repositories, say — cannot be made to see different answers.
  Compare such things by exit status (an ancestry test that succeeds or fails) rather than by
  printed text. `[source]`, harness 1.6.0.
- **Never wait without a bound on background work the stubs cannot shorten.** Stubs make every
  leg return in seconds, so a closing `wait` on a background whole-file hash, copy or scan
  leaves that work as the only thing running, and in the dry run it does it for real on a login
  node. Against an input of hundreds of gigabytes that is many minutes of login-node I/O, and
  then the harness timeout. Where the work normally finishes long before the legs do, test at
  the end whether it is still running, stop it and log that it did not finish, instead of
  waiting for it. `[inferred]` from the harness's stubbing and caught before a run.
- **Positive control:** on correct inputs the script must run to completion, and no launcher
  step may be refused along the way. A script that tolerates a failed leg exits 0 past a refused
  step, while on the machine that step waits for the allocation until the walltime ends. If
  either fails, that is a defect in the script, not in the harness — do not submit. A
  background process still running when the script ends is killed and reported, as the
  scheduler kills it at job end; a script that has not ended after `--timeout` fails, and a
  negative run that hangs is not counted as a guard firing. New rig
  machinery is the part most likely to be wrong, and a second recorded loss was introduced **by
  the fix for the first**. A rig's preamble — directory resolution, input assertions, module
  pinning, placement checks — is independent of node count, so it can be exercised in full on
  one node in a debug class before the machinery goes to scale. Do that for any preamble that
  changed.
- **Negative test, one guard at a time:** perturb the input that guard protects and require
  the run to fail. **A perturbation that changed nothing is not a test** — confirm the file
  actually differs before believing the result, because an expression that matched nothing
  produces the same clean output as a guard that works. A perturbed directive reaches the run,
  because the harness reads directives from the perturbed copy. The harness refuses a
  working-directory directive that names a missing directory, because it does not model what
  the scheduler does then.
  **A non-zero exit is not evidence that the targeted guard fired.** Name the message the guard
  prints and confirm it in the output: a perturbation that breaks the script's own syntax exits
  non-zero before any guard runs, and the harness refuses one that leaves a shell script
  unparsable, as it refuses a no-op. Two failures it cannot see. **Perturb what the guard
  measures, never a constant it shares with the measurement**: a probe that writes `N` bytes and
  checks for `N`, "tested" by changing `N`, moves both sides and passes. **A stubbed
  precondition must cross the guard's own threshold**: a free-space stub above the script's
  minimum changes the stub text and exercises nothing, so derive the stubbed value from the
  threshold and require the run to fail. `[observed]` each in one operator campaign; the
  reasoning holds for any guard.

The harness is subject to the same rule it enforces: `tests/test_dry_run_batch_script.py` makes
it fail on purpose — a refused stand-in, a refused no-op perturbation, and the submission-directory
recipe above dying under the modelled environment — because a harness that cannot fail is the
same defect as a guard that cannot fire. The receipt it writes, `<script>.dry-run-receipt.json`,
records the script's hash, the latest positive control and every fired negative against that
exact text; editing the script starts a fresh receipt, so a dry run never certifies a script it
did not run.
