---
title: Runtime environment a MILC-driven QUDA job carries by default
summary: The environment variables a MILC/QUDA job sets unless the operator says otherwise, why each one, the machine exceptions, the rule that a run records every entry set or deliberately unset, why GDR is verified from the tunecache keys rather than from QUDA's announcement line, and why the transport's protocol tables are needed to show GPU-to-GPU transfer.
scope: [software:quda, software:milc]
load_when: Writing or reviewing the environment block of a MILC/QUDA launcher, diffing a launcher against a stack record, verifying that GPU-Direct RDMA or peer-to-peer was actually in force, or comparing two runs whose environment may differ.
evidence: operator
sources:
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/communicator_quda.h#L579-L590
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/communicator_quda.h#L264-L386
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/communicator_quda.h#L691-L692
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/communicator_quda.h#L722-L761
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/communicator_quda.h#L830
  - https://github.com/lattice/quda/blob/00c7ef33dacadfb94860e3ca1cc06862926182dc/include/communicator_quda.h#L193-L258
  - https://github.com/lattice/quda/blob/00c7ef33dacadfb94860e3ca1cc06862926182dc/include/communicator_quda.h#L619-L634
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/communicator_qmp.cpp#L180
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/communicator_mpi.cpp#L118
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/dslash_policy.hpp#L2070-L2073
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/dslash_policy.hpp#L1798-L1826
  - operator's screened runtime and launcher records
  - operator's screened diagnostic-rig records (UCX protocol tables, Vista)
  - https://github.com/lattice/quda/blob/00c7ef33dacadfb94860e3ca1cc06862926182dc/lib/tune.cpp#L727-L747
  - https://github.com/lattice/quda/blob/00c7ef33dacadfb94860e3ca1cc06862926182dc/include/dslash.h#L102-L115
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/blas_quda.hpp#L22
  - https://github.com/lattice/quda/blob/00c7ef33dacadfb94860e3ca1cc06862926182dc/include/tune_quda.h#L334
  - operator's screened carve-out tuning trial (Horizon, 2026-10-09)
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/lattice_field.cpp#L720-L751
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/include/lattice_field.h#L804-L814
  - https://github.com/lattice/quda/blob/c1224c5881a3cd947952de7ebf817319b9a6af61/lib/milc_interface_internal.cpp#L275-L325
observed: "2026-12-18"
observed_on:
  software:
    quda:
      commit: 1739a0b6b6a0c7ad7e89183da25fe734f8e74dc1
      branch: develop
    milc:
      commit: 6b9b8a06eec5746187bbfd197eac2629ab8d8e72
      branch: develop
---

# Runtime environment a MILC-driven QUDA job carries by default

A MILC/QUDA job is configured by environment variables that appear in no input file, no
multigrid parameter file and no build option. Each one has a silent failure mode when it is
omitted: a default that is the slow or expensive end, a value inherited from a site module and
never recorded, a thread count that quietly starves the node. The stack records carry these
values piecemeal, and one that is silent on a variable gives a launcher author nothing to diff
against — a campaign ran several large trials with GPU-Direct RDMA off for exactly that reason,
because the nearest stack record had no row to fire on.

**This leaf states the defaults in one place.** `[operator]` Unless the operator specifies
otherwise for a run, a MILC-driven QUDA job sets:

| Setting | Default | Reason and scope |
|---|---|---|
| `QUDA_ENABLE_GDR=1` | on | GPU-Direct RDMA: QUDA hands device buffers to GPU-aware MPI instead of staging every inter-node halo through pinned host memory. **QUDA's own default is off** — `[source]` the flag is read once and enables GDR only when the string is exactly `1`. On for most systems; **a machine may be the exception**, so record the machine's own verdict in its profile or validated stack rather than assuming either way. **Never turn it off to get past a build, link, launch, or run failure**: that is a capability loss, offered last and only with the operator's approval ([`../../conventions/capability-preserving-fixes.md`](../../conventions/capability-preserving-fixes.md)). Such a failure usually lies in the MPI or its transport library, so reproduce the validated stack's toolchain first |
| `MPICH_GPU_SUPPORT_ENABLED=1` | on | GPU-aware Cray MPICH. Set on every Cray MPICH system in this catalogue. **Export it explicitly rather than inheriting it from a site module**, so the run's own record carries it; a value that arrived through `module load` is invisible to a reader of the launcher. On Perlmutter the transport itself holds device memory: one context per sibling rank on ordinal `0` of every node in a multi-node job, budgeted per [`../../machines/perlmutter/gpu-aware-mpi-device-context.md`](../../machines/perlmutter/gpu-aware-mpi-device-context.md) |
| `QUDA_MILC_HISQ_RECONSTRUCT=13` and `QUDA_MILC_HISQ_RECONSTRUCT_SLOPPY=9` | always, both | The established pair. Unset means `18`, the most expensive storage, and the sloppy partner inherits the outer value when unset, so setting one is not half of setting both. [`internals/milc-gauge-reconstruct.md`](internals/milc-gauge-reconstruct.md) owns the mechanism |
| `QUDA_ENABLE_P2P` | **leave unset** | QUDA then enables both peer-to-peer mechanisms, `[source]` copy engines and direct load/store. Through `200cc07d5`, GDR on also removed the non-peer-to-peer policy from the tuner's candidates; from merge `8a9f5ead7` (PR #1668) it does not, and `QUDA_ENABLE_P2P_FORCE` in the next row decides that. From the same merge a value must be one digit, `0` to `3`, and anything else stops in `errorQuda`; the `5` to `7` and negative values earlier builds accepted are gone. **State explicitly that unset is the deliberate choice**, not an omission. Machine exception: the validated Frontier stacks set `QUDA_ENABLE_P2P=0`, because the cited MILC notes report incorrect halo exchange and crashes with peer-to-peer enabled on the ROCm versions tested there; that value is part of those stacks' validated environment and is not a default elsewhere |
| `QUDA_ENABLE_P2P_FORCE=1` | on, wherever `QUDA_ENABLE_GDR=1` and `QUDA_ENABLE_P2P` is not `0` | `[source]` Read from merge `8a9f5ead7` (PR #1668); a build before it never reads the variable, so exporting it there changes nothing. `1` removes the non-peer-to-peer policy from the tuner's candidates wherever a peer-to-peer link exists, which GDR on did implicitly through `200cc07d5`. `[operator]` Set so that a build from that merge keeps the policy set every stack and performance reference in this catalogue was measured under. Upstream excluded that policy under GDR to avoid MPI and QUDA opening the same IPC memory handles under GPU-aware MPI, and the merge removes the exclusion without saying the conflict is gone. Unset, the tuner also times plain MPI on those links, and that policy is the starting one when tuning is off. Whether it is ever faster is not measured here. **Never set it together with `QUDA_ENABLE_P2P=0`**: QUDA stops with `QUDA_ENABLE_P2P_FORCE=1 requires QUDA_ENABLE_P2P to be nonzero`, so launchers for the Frontier and Aurora stacks, which set `QUDA_ENABLE_P2P=0`, leave it unset |
| `OMP_NUM_THREADS` | `16` | `[operator]` Provided **more than** `16` CPUs are requested per rank, which leaves headroom for system processes. In one recent controlled observation, performance dropped materially when the requested CPUs per rank **equalled** `OMP_NUM_THREADS` and recovered when the CPU request per rank was raised above it. This is a **distinct rule from the binding arithmetic** in [`../../conventions/batch-scripts.md`](../../conventions/batch-scripts.md), which concerns the wrapper's CPU indices and the hardware-thread multiplier; both bind. The magnitude is unquantified and must not be quoted as a number |
| `QUDA_DETERMINISTIC_REDUCE` | **leave unset** | `[source]` Read once; `1` selects deterministic reductions. A debugging option with a negative performance effect. Set it only for a declared determinism check, and record it either way |
| `QUDA_ENABLE_TUNING_SHARED_CARVE_OUT` | **leave unset** | `[source]` Read once in `Tunable::tuneSharedCarveOut()`; `1` adds the shared-memory/L1 carve-out (0 or 100 %) to the autotuner's sweep for **non-dslash kernels only**. Dslash kernels already sweep it by default wherever the device supports it, through `QUDA_ENABLE_TUNING_SHARED_CARVE_OUT_DSLASH`, which only `0` turns off. The BLAS kernels use no shared memory and keep carve-out 0, which prefers L1. Setting it roughly doubles those keys' tuning time, and on one Horizon spectroscopy trial it made no measurable difference to CG time `[experiment]`. It is not a lever for the solve |
| `QUDA_TUNE_BACKUP_MEMORY` | **leave unset** | `[source]` Read once, from merge `bb4a95a60` (PR #1671); a build before it always backs up to pageable host memory. `host` (the default), `pinned` or `device`, matched without regard to case; any other value stops in `errorQuda`. It chooses where a device field is copied while a kernel that overwrites it is tuned. `device` saves the copy to the host and back but adds a device allocation the size of that field, outside the pool, for the length of the tune, so a cold run's device high-water rises and is not comparable with a memory figure taken under host backups. Not run here; [`internals/autotuning.md`](internals/autotuning.md) owns the mechanism |
| `QUDA_MILC_MG_COLLAPSE_MRHS` | **leave unset** | `[source]` Read from merge `c1224c588` (PR #1540), each time the MILC interface sets multigrid parameters: a comma-separated list of multigrid levels on which a batch of right-hand sides is packed into one wider coarse field. No parameter-file key sets it. Level `0` is ignored and a level outside the hierarchy stops in `errorQuda`. On a listed level with `use_mma` on, it also turns on the MMA transfer on the level above and, unless the level is the coarsest, on the level itself; without `use_mma` it only warns. It changes the coarse solve path and its memory, and no stack in this catalogue has run it |
| `MPICH_ENV_DISPLAY=1` | on, in MPICH environments | `[operator]` Logging practice, not a performance setting: Cray MPICH then prints the MPICH environment settings in force at initialisation into the job's own output, which is what makes a variable inherited from a site module — `MPICH_GPU_SUPPORT_ENABLED` above being the usual one — visible in the run's record rather than only in the module it came from |
| `MPICH_OFI_NIC_VERBOSE=2` | on, in MPICH environments | `[operator]` Logging practice: Cray MPICH prints its per-rank network-interface selection, so the interface binding the launch wrapper requested can be confirmed from the log rather than assumed. Costs a few lines of output per rank at start-up and nothing thereafter |

**Read the validated stacks' thread rows against that rule before copying one.** Most record
`OMP_NUM_THREADS: 16` at `32` CPUs per rank, which satisfies it. One Perlmutter stack records
`32` threads at `32` CPUs per rank — the equal case. That record validated correctness on a tiny
lattice and is not invalidated by the rule, but a performance run must not copy its thread pair.

## A run records every entry, set or deliberately unset

A launcher exports every row above, or states in its own provenance record that a row is
deliberately unset, and the run's execution manifest carries the value in force for each.
"Unset" and "not recorded" are different states: the first is a decision a reader can check,
the second is the omission this leaf exists to prevent. Stack records carry the same rows under
`runtime:` so that a launcher diffed against a stack has something to fire on, and a stack whose
validation run did not record a variable says so rather than leaving the row absent.

Recording is what makes a comparison between two runs honest. Every setting above changes
memory, communication path or arithmetic, so two runs that differ in one of them are not a
matched pair, and a difference that was never recorded cannot be found afterwards.

## Verify GDR from the tunecache keys, never from QUDA's announcement line

The natural check — grep the log for `Enabling GPU-Direct RDMA access` — is wrong under the
communicator backend every validated MILC stack in this catalogue uses, and it is wrong in the
direction that reads as *GDR off*.

`[source]` In `comm_peer2peer_init`, every message gated on rank `0` — `Enabling GPU-Direct RDMA
access`, `Disabling GPU-Direct RDMA access`, and all the `Enabling peer-to-peer ...` and `Disabling
peer-to-peer ...` variants — tests the `Communicator::rank` **data member**, not `comm_rank()`. That
member is initialised to `-1`. The **QMP** backend never assigns it: its `comm_rank()` reads the QMP
node number directly, so `rank` stays `-1` and none of those lines can print, at any verbosity,
whatever the setting. The **MPI** backend does assign it, through `MPI_Comm_rank`, so the same lines
print there — which is why the omission is easy to carry from one build to another unnoticed. The
ungated per-link lines from the same function, `Peer-to-peer enabled for rank ...` through
`bb4a95a60` and `Peer-to-peer candidate for rank ...` from merge `200cc07d5` (PR #1667), print
normally under QMP, so a reader sees the initialisation happen and the announcement missing, and
concludes GDR was off.

**What does confirm it.** The tunecache config string is built from the same `comm_gdr_enabled()`
and stamped on every multi-GPU dslash *policy* key:

```text
,p2p=<N>,gdr=<0|1>,nvshmem=<0|1>                    through 200cc07d5
,p2p=<0-3>,p2p_force=<0|1>,gdr=<0|1>,nvshmem=<0|1>  from merge 8a9f5ead7 (PR #1668)
```

`gdr=1` is the setting itself, in both forms. **Through `200cc07d5`**, `p2p=7` rather than `p2p=3`
is a second, independent witness: the value is the enabled-feature mask, `3` by default, and `4` is
added **only through the GDR branch**, so `7` is unreachable with GDR off. **From merge
`8a9f5ead7`** GDR adds nothing to the mask, so a GDR-on run with on-node peers shows `p2p=3`,
`p2p=7` cannot occur, and `gdr=1` is the only witness; `p2p_force=` records `QUDA_ENABLE_P2P_FORCE`.
The newer form also carries `,p2p_max_access_rank=<n>` when that cap is set. Because the string
changed, no policy row tuned by a build on one side of the merge matches a build on the other. A
cold-cache run writes these keys by its first solve; read the run's own tunecache and record what it
says in the execution manifest. [`internals/autotuning.md`](internals/autotuning.md) owns the key
structure.

`[experiment]` Confirmed, on a build before `8a9f5ead7`, on a two-node rig with GDR off and on,
twice each: the off legs carry `p2p=3,gdr=0` on every policy key, the on legs `p2p=7,gdr=1`, and no
leg carries the announcement. Two large GDR-on logs from a separate campaign carry none either.

**Actionable consequence.** A launcher that gates on the announcement line either aborts a correct
run or, more likely, records zero and lets a reader conclude the setting failed; one diagnostic rig
labelled six valid legs indeterminate on exactly that gate. Verify `QUDA_ENABLE_GDR`,
`QUDA_ENABLE_P2P` and `QUDA_ENABLE_P2P_FORCE` from the `gdr=`, `p2p=` and `p2p_force=` fields of the
tunecache keys, and state the backend when reporting, so a reader on an MPI-backend build
understands why their log does carry the line. Upstream, the gates should call `comm_rank()`. The
`Forcing peer-to-peer policies where eligible links exist` line that `QUDA_ENABLE_P2P_FORCE=1` adds
sits behind the same gate, so it cannot print under QMP either.

**The keys record QUDA's choice; the transport makes its own.** `gdr=1` means QUDA handed
device buffers to MPI. Whether the network adapter then read and wrote GPU memory directly is
decided underneath, per message size, by the MPI transport — which may stage the data through
host memory instead, or fail to register the buffer at all. `[experiment]` Where MPI runs over
UCX, `UCX_PROTO_INFO=y` prints the protocol chosen for each memory type and size band, and a
receive that fetched GPU to GPU logs `rendezvous data fetch into cuda/GPU0 from cuda`; `from
host` means the sender's data was staged. On one machine a test with `gdr=1` on every policy key
moved its halos only through host-sourced fetches, while a rebuilt stack with a newer MPI and
transport fetched GPU to GPU at the same volume ([`../../machines/vista/gpu-aware-mpi.md`](../../machines/vista/gpu-aware-mpi.md)).
So a validation that must show GPUDirect RDMA working, rather than requested:

- records the protocol tables, and the transport version the run actually loaded
  (`UCX_LOG_LEVEL=info` prints it), not the version the module list names;
- includes a halo large enough to reach the transport's rendezvous band — QUDA's small test
  lattices stay in the eager band, which exercises a different protocol; and
- treats a passing run without either as evidence that QUDA's GDR path is correct, not that
  GPU-to-GPU transfer occurred.

`tools/quda-tunecache-policies.py` reads the policy keys for you: the `p2p`/`gdr` pairs, the
`commDim` masks, and the slowest and fastest multi-GPU dslash policy with its kernel. Its
`--expect-gdr 1` fails a run with no communicating policy row, because QUDA stamps `gdr=1` on a
single-GPU policy too (`commDim=0000`), where nothing crossed a link. Its `--max-policy-seconds`
fails a pathologically slow halo exchange, which a solver's iteration count and residual never
show: in one recorded case every dslash took about 13 ms against about 40 us with the run still
numerically correct.

## What GDR is worth, as far as it has been measured here

`[experiment]` One measurement exists: on a two-node, eight-rank staggered CG problem at a small
local volume, `QUDA_ENABLE_GDR=1` ran of order ten percent faster than off, in two repeats and two
iteration classes, against a repeat spread of about one and a half percent. That is a lower-bound
class datum at a volume where little of the halo crosses the fabric, not the large-lattice
number; do not quote it as the effect at production scale.

## Scope and evidence

The default table is operator policy from experience across the machines in this catalogue,
including one recent controlled observation on the thread rule; it is not a measured optimum for any
workload, and every stack record remains canonical for what its own validation run set. The GDR
default, the P2P mask and force flag, the deterministic-reduce flag, the tuning-backup and collapse
variables, the announcement gates and the tune-key config string are read from the QUDA source at
the observed revision; statements scoped to an earlier build were read at `00c7ef33d`. The dead-code
finding is invalidated by an upstream change that assigns `Communicator::rank` in the QMP backend or
gates the messages on `comm_rank()`; re-check the cited lines before relying on it at another
revision.