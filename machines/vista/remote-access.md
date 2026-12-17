---
title: Acting on Vista from elsewhere
summary: What can be done on Vista without a login shell, per capability, through TACC's Tapis API - commands on a login node as a Tapis job of a registered app, files through Tapis Files, and an ordinary Slurm script submitted with sbatch through the command route. Needs a private Tapis system the operator creates; the public one takes container jobs only.
scope: [machine:vista]
load_when: Vista is declared as a remote machine, or a task needs a command run, a file moved, or a job submitted or read back on Vista from another machine.
evidence: reproduced
observations: 2
sources:
  - operator's remote-access test records
  - https://tapis.readthedocs.io/en/latest/
observed: "2026-12-16"
observed_on:
  machine: vista
review_by: "2027-03-17"
---

# Acting on Vista from elsewhere

Read [`../../conventions/remote-machines.md`](../../conventions/remote-machines.md) first; it
owns the rules. This page records which route provides each capability on Vista and what was
seen when it was used. A row is dated by its last successful use.

## Services

- **Tapis v3**, tenant `https://tacc.tapis.io`. TACC is not part of the IRI API. The operator
  logs in once in a browser; the login yields a long-lived refresh token, from which short
  access tokens are made without the operator. Tapis then reaches Vista itself with keys from
  TACC's key service, so no multi-factor prompt occurs per action.
- **A Tapis "system" is the unit of access**, and the public one, `vista-tapis`, does not serve
  this work: it takes container jobs only, and its login method cannot reach a multi-factor
  host. The operator creates a **private system** that uses the key-service login method
  (`TMS_KEYS`). That system, its apps and its credential are the operator's working state and
  are never recorded here.

## Variables the tools read

| Variable | Holds |
|---|---|
| `LQCD_REMOTE_VISTA_TAPIS_LOGIN` | the directory of the stored Tapis login |
| `LQCD_REMOTE_VISTA_TAPIS_SYSTEM` | the name of the operator's private Tapis system |

The login directory holds either `client.json` (fields `client_id`, `client_key`) with
`credential.json` (field `refresh_token.refresh_token`), from which a short token is made in
memory and nothing is written, or a file `token` holding a short access token.

## Capabilities

| Capability | State | Route | What was seen |
|---|---|---|---|
| Run a command | works, 2026-12-16 | Tapis job of type FORK | Runs on a login node as the operator, outside Slurm, without charge. Tapis runs only a registered **app**, so a free-form command needs an app that executes its argument. One to three minutes per call. A QUDA and a MILC build were run this way, detached and polled |
| List, read and write files | works, 2026-12-16 | Tapis Files | Within the private system's root directory. Reading a build log this way takes seconds, against minutes for a command |
| Job submission | works, 2026-12-16 | `sbatch` by path, through the command route | **An ordinary Slurm script**, so the checker and the dry-run receipt cover exactly what runs |
| Job state | works, 2026-12-16 | Slurm's own queries through the command route | State, exit code and elapsed time of a batch job were read this way. Tapis reports state only for its own jobs |
| Allocation balance | works, 2026-12-14 | TACC's `taccinfo` on a login node, through the command route | Project balances with expiry dates, and disk quotas |

No call for facility health was found: TACC publishes user updates on a web page. Tapis's own
batch job type, in which Tapis writes the batch script from job fields, was not tried. No Tapis
system exists for Horizon or Ranch.

## What changes how you work

- **A system's root directory is fixed when it is created**, and with key-service login it
  cannot be given as `$SCRATCH`. Find the real scratch path first, for instance from the job
  directory Tapis resolves for a job on a system rooted at `/`.
- **An app in the plain runtime is an archive holding `tapisjob_app.sh`.** Tapis unpacks it in a
  per-job directory and writes standard output to `output/tapisjob.out` there.
- **Each command costs a Tapis job**, so batch several steps into one call and poll logs
  through Tapis Files.
- **A Tapis HTTP 500 has occurred on a valid request** and cleared on retry. Before retrying a
  call that submits, check whether it took effect.
- **A stored credential cannot be read back**, even by its owner.
- **A free-form command app runs any command its token holder sends**, as the operator. It is
  the operator's to create and remove.
- The upstream MILC build script for Vista does not link as written; see
  [`cuda-openmpi-libhcoll.md`](cuda-openmpi-libhcoll.md) before a remote build.
