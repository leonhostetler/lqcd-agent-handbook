---
title: Work modes are inferred, announced, and confirmed at three crossings
summary: How a session decides which work modes apply, when it says so, when several or none apply, and the three crossings that need operator confirmation.
scope: [universal]
load_when: Starting the first substantive task of a session, noticing that the work has shifted to a different kind of decision, or about to change a frozen benchmark contract, a settled production candidate, or an analysis-only task into hands-on work.
evidence: operator
observed: "2026-12-14"
observed_on:
  requirements: work-mode-inference
review_by: "2027-12-14"
---

# Work modes: inferred, announced, confirmed at three crossings

A work mode is a method and a set of evidence rules, one document each under `modes/`. Nobody
declares one at startup. The session reads the mode from the work, says which it is using, and
asks the operator only at the three crossings below.

## Infer the mode from the immediate decision

Read it from the request, the working project's instructions and files, and what the session is
doing. The mode follows the decision being made, not the tool in use: a timer or a profiler
appears in several modes.

| The immediate decision | Mode |
|---|---|
| why is this wrong, unstable, or unexplained | debugging |
| change the software to meet a stated contract | engineering |
| where does the time go, and why | performance |
| which candidate to try next | tuning |
| what a frozen candidate achieves or costs | benchmarking |
| run and monitor a settled campaign | production |
| none of these | no work mode |

An operator statement of the mode wins over any inference.

## Announce it

At the first substantive task and at every shift, state in one line the modes in use and the
reason, then read `modes/<mode>.md` for each one not yet read:

```text
Work mode: tuning — we are choosing the next candidate from the last trial's result.
```

The announcement exists so that a wrong reading costs the operator one sentence to correct.
Without it a session drifts, and one mode's rules get applied to another kind of work with
nothing to show that it happened. After a context compaction, derive and announce the mode
again and re-read its document, because the document went with the summary. A shift is also
one of the two moments for the checkpoint in [`repeated-work.md`](repeated-work.md).

## Several modes, or none

Two modes' methods may run together: an engineering change that uncovers an older defect, or a
profile read inside a tuning loop. Announce both and read both documents. Where they limit one
act differently, the stricter limit applies.

Work that fits no row of the table has no work mode. Say so, read no mode document, and work
under the standing rules and task-time routing. Do not force it into the nearest mode: that
mode's requirements were not written for it.

## One mode per measurement, claim, and deliverable

The boundaries between modes are rules about evidence, so they bind the evidence and not the
session:

- A measurement that informed the choice of a later candidate is exploratory tuning evidence,
  whatever the session announced. It cannot be relabelled as a benchmark result.
- A benchmark series is confirmatory only because its candidate and measurement contract were
  recorded before its first measured run.
- A figure is a performance diagnosis or a trial result, never both.
- A rule keyed on a mode binds the act. The production exemption in
  [`batch-scripts.md`](batch-scripts.md) belongs to a job that runs settled campaign work, so
  `tools/check-batch-script.py --work-mode` takes the mode of the job, not of the session.

## Three crossings need operator confirmation

Each raises what the session may change or claim, and no gate on submission, accounts, or
commits catches it. Name the crossing, say why you recommend it, and wait for the answer.

1. **Changing a frozen benchmark contract**: the candidate, workload, or measurement contract
   of a series under way. The change ends the series, and what follows is tuning evidence.
2. **Changing a settled production candidate**: any parameter, build, or workflow choice of a
   campaign in production.
3. **Moving from analysis-only to hands-on**: editing source, rebuilding, or running the code.
   The request decides which applies. Where it does not, the work is analysis-only.

Every other shift proceeds on its announcement.
