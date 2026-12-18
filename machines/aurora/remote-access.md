---
title: Acting on Aurora from elsewhere
summary: What can be done on Aurora without a login shell, per capability, and by which service - ALCF's IRI API for job state, submission and reading files on Flare, Globus for writing and transferring files, and an operator-run Globus Compute endpoint for commands. Includes the calls the API lists but does not implement.
scope: [machine:aurora]
load_when: Aurora is declared as a remote machine, or a task needs a command run, a file moved, or a job submitted or read back on Aurora from another machine.
evidence: reproduced
observations: 3
sources:
  - operator's remote-access test records
  - https://docs.alcf.anl.gov/services/iri-api/
  - https://api.alcf.anl.gov/api/v2/openapi.json
observed: "2026-12-16"
observed_on:
  machine: aurora
review_by: "2027-03-17"
---

# Acting on Aurora from elsewhere

Read [`../../conventions/remote-machines.md`](../../conventions/remote-machines.md) first; it
owns the rules. This page records which route provides each capability on Aurora and what was
seen when it was used. A row is dated by its last successful use. Routes here change quickly:
treat a row older than a few weeks as a lead to recheck with one read-only call.

## Services

- **ALCF's IRI API**, base `https://api.alcf.anl.gov/api/v2`. Version 1 still answers. Login is
  ALCF's own token helper, `alcf-tokens`, renewed weekly by the operator. A token from another
  facility's helper is read and refused, because the identity it carries is not ALCF's.
- **Globus**, collection `alcf#dtn_flare`, whose root is the Flare projects directory, so its
  paths start at the project name. File upload and download over the collection's HTTPS address
  need the transfer authorisation added to the same login.
- **Globus Compute.** ALCF runs no facility endpoint for Aurora. The command route is a
  single-user endpoint the operator starts on a login node. ALCF's view of a standing endpoint
  that runs commands is unconfirmed.

**Only Flare is reachable.** The API's resource called "Home" is not Aurora's home directory.
Work that must be seen from elsewhere lives on Flare, and a job's output paths are set
explicitly, because a job submitted through the API starts in a home directory nothing remote
can read.

## Variables the tools read

| Variable | Holds |
|---|---|
| `LQCD_REMOTE_AURORA_IRI_TOKEN_HELPER` | the path of the `alcf-tokens` program |
| `LQCD_REMOTE_GLOBUS_CLI` | the path of the `globus` command-line client, shared by every machine |

The Globus Compute endpoint has no variable yet: no shipped tool uses it.

## The route tool for the IRI API

`"$LQCD_HANDBOOK/tools/run-remote-iri" aurora ACTION ...`, with
`LQCD_REMOTE_AURORA_IRI_TOKEN_HELPER`. It needs only Python and the token helper.

| Action | Does |
|---|---|
| `job JOBID` | the job's state and exit code; this API gives no times |
| `checksum /REMOTE/PATH ...` | SHA-256 of files on Flare |
| `submit SCRIPT --remote-path /REMOTE/PATH` | submit the checked script; `--check-only` stops before submitting |

**Write an Aurora script with ordinary `#PBS` lines**, though a job submitted this way never
passes through `qsub`. `submit` builds the job specification from them and sends
`/bin/bash -l SCRIPT`, so the lines are read once, by the checker and by this tool. It carries
`-A`, `-q`, `-N`, `-o`, `-e`, `-l walltime=`, `-l filesystems=` and `-l select=N` with a plain
number, requires all but `-N`, and refuses anything else, `-j` and a chunked `select` included.
The job's directory is the one the dry run was modelled at (`--job-dir-as`).

Uploading, downloading and running a command are not in this tool: the IRI API here refuses
the first two and has no call for the third (below).

## The route tool for files

`"$LQCD_HANDBOOK/tools/run-remote-globus-https" aurora ACTION ...`, with the same variable.

| Action | Does |
|---|---|
| `put LOCAL /REMOTE/PATH` | upload one file over the Flare collection's HTTPS address, read it back and compare checksums |
| `get /REMOTE/PATH ... --into DIR` | download files and print each checksum |

Paths are Aurora's absolute paths under the Flare projects directory, the only tree the
collection serves. The login needs the collection's transfer consent
(`alcf-tokens login iri --authorize-transfer flare:https`). An uploaded file has no execute
permission, and needs none to be submitted, since a job runs it as `/bin/bash -l SCRIPT`.

**This tool leans on something ALCF does not promise.** The helper's command line prints no
token for a collection's HTTPS address; its Python package can produce one. The tool finds the
interpreter the helper runs under and asks it, through the function named in the profile
(`files_token_call`). If ALCF renames that function the tool says so, and the profile is where
to correct it. It is to be replaced by the IRI API's own upload and download when ALCF
implements them.

Running a command has no tool yet: it goes through the operator's Globus Compute endpoint, by
hand, by the rules in `conventions/remote-machines.md`.

## Capabilities

| Capability | State | Route | What was seen |
|---|---|---|---|
| Facility health | works, 2026-12-17 | IRI, no login | `status/resources` lists Aurora and its state. The incident and event calls were not exercised |
| Job state | works, 2026-12-16 | IRI | The queue query returns every user's jobs; a state filter works, a filter to one's own jobs was not found. The single-job call gives state, exit code, queue and account, and no times |
| Job submission | works, 2026-12-16 | IRI | A structured job specification, not a script: `executable` `/bin/bash`, `arguments` `["-l", "<script>"]`. The account takes the `project::suballocation` form. The API adds `place=scatter` and a whole-node `select` |
| List and read files | works, 2026-12-16 | IRI | `ls`, `view`, `head`, `tail`, `checksum`, `file`, on Flare |
| Make a directory, change a mode | works, 2026-12-16 | IRI | `mkdir`, `chmod` |
| Write files | works, 2026-12-16 | Globus HTTPS | `PUT` and `GET` under the collection's HTTPS address. A file arrives without execute permission |
| Transfer between machines | works, 2026-12-14 | Globus Transfer | To and from Perlmutter, and from Frontier. File mode is not preserved |
| Run a command | works, 2026-12-16 | Globus Compute endpoint | Runs on a login node as the operator, without charge. A QUDA and a MILC build were run this way, detached and polled |
| Allocation balance | works, 2026-12-16 | `sbank` through the command route | Balances, suballocation names and their user lists |

## Listed by the API, refused when called

- `upload`, `download`, `cp`, `mv`, `stat`, `symlink`, `compress`, `extract`: HTTP 501. No file
  content can be written through the IRI file calls, which is why writing goes through Globus.
- Allocation balances (`project_allocations`): HTTP 500 for most projects.
- The `Idempotency-Key` header on submission, which the published interface declares: answered
  with 501, "no idempotency store is configured", on 2026-12-16, and no job was created.
  Submit without it, and check the queue before retrying a submission whose reply was lost.

## What changes how you work

- **In version 2 every file call is a POST with a JSON body, `rm` included.** The HTTP method
  does not separate reading from changing; the operation name does.
- **File calls are asynchronous, and a failure arrives inside a completed HTTP 200 task.** Read
  the task's result, not the status code.
- **A rejected submission creates no job.** An account the operator is not listed on is refused
  with HTTP 500 naming the suballocation, and nothing is charged.
- **The job specification is not read by the batch-script checker.** Show it to the operator in
  full, as the convention requires, and keep the script it launches under the usual checks.
- **Through Globus Compute, send a command with the client's direct run call**, not through the
  executor interface, and clear the endpoint's own Python environment before calling a site tool
  such as `sbank`, which otherwise fails inside it.
- **An endpoint with no function restriction runs any code its token holder sends.** It is the
  operator's to start, restrict and stop.
