---
title: Acting on a declared remote machine
summary: A session has one detected local machine and may act on others the operator declares, through a facility's services. What to load when one is declared, what to record, and the rules for a remote command, a moved file, a build and a submission, which are the local rules with the checks nothing enforces yet.
scope: [universal]
load_when: The operator names a machine other than the one the session's shell runs on, or the working project's instructions record one; and before any action on such a machine, whether a command, a file moved, a build, or a job submitted or read back.
evidence: reproduced
observations: 3
sources:
  - operator's remote-access test records on three machines
  - operator rulings on the machine model
observed: "2026-12-17"
observed_on:
  requirements: remote-machine-access
review_by: "2027-06-17"
---

# Acting on a declared remote machine

The **local machine** is where the session's shell runs. `tools/detect-machine.sh` detects it,
and on a laptop it reports `unknown`. A **remote machine** is any other machine the session acts
on, through a facility's services: an API, a transfer service, a command endpoint. The operator
declares it; it is never inferred from a hostname in a file, a stored login, or a campaign
record. The set may change during a session.

Three rules hold throughout:

- **Name the machine in every remote action**, in the command and in what you tell the
  operator. There is no current target. With two machines loaded, a default is how a job lands
  on the wrong one.
- **The local machine is never also a remote machine.** If the shell is on a machine, act on it
  through the shell.
- **Every rule that binds a local action binds the remote one.** A different transport changes
  how the action travels and nothing about what it may do.

## When a machine is declared

1. Open `machines/<name>/machine.yaml`, and `machines/<name>/remote-access.md` when it exists.
   Open nothing of any machine that was not declared.
2. Resolve the node type by the usual rule: the operator's declaration, or the sole
   `node_types` entry.
3. Load the nearest validated stack when the work builds or runs software.
4. Report what the remote-access record says can be done on the machine from elsewhere, and
   what it says cannot. **With no record, say so**: every route is then unestablished, and
   establishing one is work to agree with the operator, recorded in the working project from
   actual calls.
5. Check access with `"$LQCD_HANDBOOK/tools/run-remote-access-status" MACHINE` and report what
   it prints. For a route it does not cover, make one read-only call yourself.

**A login is the operator's act, in the operator's own terminal.** Never run one, never print a
token or key, and never ask for one to be pasted into the session. Before telling the operator
that a login has expired, rule out the sandbox: one that mounts a credential cache read-only
makes a valid login fail to refresh, and the error names connectivity or the login, not the
sandbox ([`agent-sandbox.md`](agent-sandbox.md)).

**Where a login lives is told to the tools through environment variables**, one per route, each
named in that machine's `remote-access.md`. A variable holds a location or a name the operator
chose, never a secret, and the operator sets it where sessions start. The access tool reports
each route as one of four states, and they call for different things:

| State | Meaning | What to do |
|---|---|---|
| `works` | one read-only call was answered | use the route |
| `refused` | the service or the login helper said no | tell the operator; the line says how to renew |
| `not configured` | a variable is unset; the line names it | ask the operator to set it, or say the route is unused |
| `could not check` | the check failed here, not the login | usually the sandbox: ask the operator to run the tool in their own terminal |

Its exit status is 0 when every recorded route works, 1 when one is refused, and 2 otherwise.
It prints no token, key or reply, and starts no login. Never report `could not check` or
`not configured` as an expired login.

## Records, in the working project

Declared machines are campaign state and stay out of the handbook. Keep, per machine: that it
was declared and by whom, the node type, the chargeable account, the ceiling, and the job
directory on the machine. Every ledger row names its machine, because node-hours on two machines
are not interchangeable and a ceiling granted for one authorises nothing on another. A new
session reports the machines it finds recorded and asks the operator to confirm them. It does
not resume acting on one because a record exists.

## Facility health

Before a submission, and when a machine is declared, read the facility's status **and** its
active and planned outages, and tell the operator what they say. A status word is not health:
one read `active` through an outage in which no job could start, and a job submitted into it
sat pending with its reservation on the ledger. Read the outage text and its time window, and
note that some facilities publish times without a time zone.

**Use the tool; do not write the calls by hand.**

```
"$LQCD_HANDBOOK/tools/run-facility-health" MACHINE [MACHINE ...]
```

It needs no login and reads each machine's call from its profile (`remote_access.health`). It
prints the status word, every active outage with the facility's own text, every planned one
with the hours until it starts, and what that facility's interface does not report. Its exit
status is 0 when nothing is wrong now, 1 when there is something to tell the operator, and 2
when health could not be established: the profile records no call, the facility has none, or
the service could not be reached. **2 is never "healthy".** Inside an agent sandbox it usually
means the facility's host needs allowing
([`agent-sandbox.md`](agent-sandbox.md)); say which machines are unknown rather than leaving
them out. A planned outage does not change the exit status: compare its start with the job's
walltime and expected queue wait, and tell the operator either way.

## A remote command is a shell command

It runs on a login node as the operator. So:

- the profile's login-node build limits apply, parallel job count included;
- the traversal bound in [`filesystem-discovery.md`](filesystem-discovery.md) applies to a
  remote `find` and to an API listing with a recursive option alike;
- nothing destructive is reached indirectly, as
  [`batch-scripts.md`](batch-scripts.md) says of a remote command by name.

**Work that outlives the call is started detached and polled through its log.** A command route
has a short time limit, and a later call may land on another login node. Start the work in its
own session with its output in a file on a shared filesystem, end that file with an explicit
exit marker and a timestamp, and judge the outcome by the marker.

A queue or job-state query may return every user's jobs. Filter to the operator's own before
reading further, and record none of the rest.

## Files

Verify every file moved in either direction by checksum, read on both sides. After an upload,
check the mode of anything that must be executable: one transfer route drops it. A script
prepared locally is the checked copy only while the copy on the machine has the same checksum,
so compare again immediately before submitting.

## A build

Follow [`../playbooks/build-lqcd-stack.md`](../playbooks/build-lqcd-stack.md); it applies
unchanged, including the comparison of a reference script with the nearest validated stack.
Save the module list the build ran under beside the build, so the job can refuse to run under a
different one.

## A submission

[`batch-scripts.md`](batch-scripts.md) applies in full, and its review list is run in its order.
What is particular to a remote machine:

- **The ceiling and the account are that machine's**, declared by the operator for it.
- **Dry-run with the job directory's path on the machine**, `--job-dir-as`, since the directory
  exists only there.
- **Proofread the input on the machine**, with the built executable, when the application
  supports it.
- **Submit an ordinary batch script by path where the route allows.** The checker and the
  dry-run receipt then cover exactly what runs.
- **Where the route takes only a structured job specification, never write one.** Give the
  script the scheduler's ordinary directives, so the checker reads them, and let the route tool
  build the specification from them; it prints the specification before sending it and
  refuses a directive it cannot carry. A specification written by hand is a second statement
  of the request that no checker reads. On a route with no such tool, show the operator the
  whole specification before submitting.
- **Debit the ledger at submission and reconcile from the scheduler's accounting record**, read
  after the job ends. A record the job writes about itself still says it is running.

**Submit only with the machine's route tool**, named in its `remote-access.md`. Its `submit`
takes the local, checked script and that script's path on the machine, and refuses unless the
script passes the checker and has a current receipt modelled with `--job-dir-as`, the copy on
the machine has the same checksum, and the facility reads healthy; with an outage or an unknown
health it submits only when given `--operator-informed`, which you pass after telling the
operator what it printed and hearing that they still want the job. `--check-only` runs every
test and submits nothing, for handing the submission to the operator.

**The submission guard sees that tool**, and judges its `submit` as it judges a local one. It
also refuses a remote command that invokes a scheduler's submit command, as the tool itself
does, so a remote job has one way in. It does not see a request written by hand to a
facility's API, and on a machine with no route tool nothing has changed: the checker, the dry
run and the health check then happen only because you run them. **The ledger is never read by
either**: debit it when the tool prints a job number.

## Afterwards

Copy the outputs back, verify them, and analyse them locally with the usual tools. Tell the
operator what remains on the machine and which filesystem's purge policy governs it.

## Evidence, scope and what will not last

The rules were exercised on three machines, by three unrelated mechanisms for running a command
and two for submitting, with one build and one sample job each. The model and the health rule
are operator rulings. Which route provides which capability on a machine belongs in that
machine's `remote-access.md`, not here: the services change quickly, and a published interface
lists operations a facility does not implement, so only a call establishes that one works.
