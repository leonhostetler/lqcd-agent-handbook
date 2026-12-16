---
title: A workaround that removes a validated capability is not a fix
summary: When a build, link, launch, or run fails, a way forward that turns off or downgrades something the validated stack demonstrates, such as GPU-Direct RDMA or GPU-aware MPI, is a capability loss. It comes after reproducing the validated stack and looking for a fix that keeps the capability, and it needs the operator's explicit approval.
scope: [universal]
load_when: A build, link, launch, or run has failed and a candidate way forward disables, bypasses, or downgrades something the nearest validated stack or the software's runtime defaults enable; or reviewing a script or record that carries such a setting.
evidence: operator
observed: "2026-12-16"
observed_on:
  requirements: capability-preserving-fixes
review_by: "2027-12-16"
---

# A workaround that removes a validated capability is not a fix

`[operator]` Running without a capability the validated stack demonstrates is strongly
discouraged whenever another solution exists. A failure is fixed when the same capabilities
work again, not when the job completes without them.

## What counts as a capability loss

A change that turns off, bypasses, or downgrades something the nearest validated stack
demonstrates, or that the software's runtime-defaults leaf enables. Examples:

- GPU-Direct RDMA off, or a transport setting that stages device memory through host memory;
- an MPI build without accelerator support in place of a GPU-aware one;
- peer-to-peer off where the stack validates it on;
- a more expensive link reconstruction or a different precision;
- a solver path, build-profile capability, or accelerator offload removed.

The list is illustrative. The test is whether the result still does what the stack's
validation showed.

## The order

1. **Reproduce the validated stack first.** Compare the failing toolchain and environment with
   the nearest validated stack and use its exact toolchain, as
   [`../playbooks/build-lqcd-stack.md`](../playbooks/build-lqcd-stack.md) describes under
   "When a build, link, or launch fails".
2. **Find the cause.** Name what the failing component needs and does not find.
3. **Look for a fix that keeps the capability**: a library path, a module version, a build
   option, a transport setting that leaves the capability in force.
4. **Only then offer the capability loss, and ask.** Tell the operator what would be lost,
   what it costs where a leaf records that, what was tried, and what remains untried. Wait for
   explicit approval. Approval covers that build or run and nothing later.

## When one is used

- The script and the run's record name it as a capability loss, and the handoff states it
  first, not among the details.
- The run is not evidence for the stack and does not validate it.

## What this does not cover

- **A diagnostic leg.** Turning a capability off to localize a fault is diagnosis
  ([`diagnostic-rigs.md`](diagnostic-rigs.md)). Its result is evidence about the fault and is
  never the deliverable.
- **A validated machine exception.** A setting that a stack's own validation ran with is part
  of that stack, not a loss.

## Why the rule exists

A run with a capability off completes and reads as a success. Nothing in its output marks what
was given up, and the capability goes untested from then on. In the session that prompted this
rule, a link failed against a GPU-aware MPI and the next step proposed was a run on a plain MPI
with GPU-Direct RDMA off, while the validated stack's own toolchain, one library path away,
kept it.
