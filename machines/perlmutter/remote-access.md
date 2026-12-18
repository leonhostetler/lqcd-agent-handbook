---
title: Acting on Perlmutter from elsewhere
summary: What can be done on Perlmutter without a login shell, per capability - NERSC's Superfacility API for health, job state, files, commands and submission of an ordinary Slurm script, with clients whose level and lifetime decide what is possible, and Globus for transfers. NERSC's IRI API refused every authenticated call when last tried.
scope: [machine:perlmutter]
load_when: Perlmutter is declared as a remote machine, or a task needs a command run, a file moved, or a job submitted or read back on Perlmutter from another machine.
evidence: reproduced
observations: 3
sources:
  - operator's remote-access test records
  - https://docs.nersc.gov/services/sfapi/
  - https://api.nersc.gov/api/v1.2/openapi.json
observed: "2026-12-17"
observed_on:
  machine: perlmutter
review_by: "2027-03-17"
---

# Acting on Perlmutter from elsewhere

Read [`../../conventions/remote-machines.md`](../../conventions/remote-machines.md) first; it
owns the rules. This page records which route provides each capability on Perlmutter and what
was seen when it was used. A row is dated by its last successful use.

## Services

- **NERSC's Superfacility API**, base `https://api.nersc.gov/api/v1.2`. It is older than the
  IRI API, separate from it, and has its own login: a **client** the operator creates in NERSC's
  account portal. A client has a level, and the level sets what it may do and how long it lives.
- **NERSC's IRI API**, base `https://api.iri.nersc.gov`, with the `nersc-tokens` helper. Every
  authenticated call was refused with HTTP 401 from 2026-12-11 to 2026-12-14, and it has not
  been retried since. The token helper's own test hides the response; call the API with the
  token to see it. A public report of the same symptom:
  <https://github.com/NERSC/iri-api-get-globus-token/issues/3>.
- **Globus**, collection "NERSC Perlmutter", after its `data_access` consent is added to the
  login. Its paths are the machine's real absolute paths.

| Client level | Adds | Lifetime |
|---|---|---|
| green | job state and cancel, listing, tasks, account and allocation | 60 days |
| yellow | file download, listing jobs | about two months as issued |
| orange | upload, starting a Globus transfer | not established |
| red | **job submission and running a command** | **2 days** |

So reading can go unattended for weeks, and anything that submits or runs a command needs a
client the operator recreates every two days.

## Variables the tools read

| Variable | Holds |
|---|---|
| `LQCD_REMOTE_PERLMUTTER_SFAPI_READ_KEY` | the path of a key file for a client that may read (yellow or above) |
| `LQCD_REMOTE_PERLMUTTER_SFAPI_SUBMIT_KEY` | the path of a key file for a red client |
| `LQCD_REMOTE_GLOBUS_CLI` | the path of the `globus` command-line client, shared by every machine |

A key file is the client's identifier on its first line and the client's private key in PEM
form below it, readable by the operator only. The tools sign with the system `openssl` command.
A read is tried with the read client first; if the service refuses it, the route tool says so
and uses the red client, so a read client that is expired or bound to another address does not
stop a read while a red client is alive.
The IRI API has no variable: it refused every call when last tried.

## The route tool

`"$LQCD_HANDBOOK/tools/run-remote-sfapi" perlmutter ACTION ...` covers the Superfacility rows
below, with the variables above. It needs only Python and `openssl`.

| Action | Does |
|---|---|
| `run 'COMMAND'` | one command line on a login node; refuses a scheduler submit command |
| `put LOCAL /REMOTE/PATH` | upload one file and compare checksums; `--executable` sets the execute bit |
| `get /REMOTE/PATH ... --into DIR` | download small files and print each checksum |
| `job JOBID` | the accounting record, with node-hours for the ledger |
| `submit SCRIPT --remote-path /REMOTE/PATH` | submit the checked script by path; `--check-only` stops before submitting |

`run` waits two minutes by default (`--wait`); a longer job of work is started detached.

## Capabilities

| Capability | State | Route | What was seen |
|---|---|---|---|
| Facility health | works, 2026-12-17 | Superfacility, no login | `/status`, the machine's outages, and planned outages. Timestamps carry no time zone |
| Job state and history | works, 2026-12-17 | Superfacility, yellow | Live queue and accounting, filterable to the operator's own jobs. An accounting record carries state, exit code, elapsed time, nodes and account, which is what ledger reconciliation needs. A pending job's record carries the scheduler's reason |
| Allocation balance | works, 2026-12-14 | Superfacility, yellow | Hours given and used per project, CPU and GPU separately |
| List and read files | works, 2026-12-17 | Superfacility, yellow | Listing is synchronous. Download returns small files inside the reply |
| Write files | works, 2026-12-17 | Superfacility, red | Upload, checksum read back through the command route |
| Run a command | works, 2026-12-17 | Superfacility, red | Runs on a login node as the operator, starting in the home directory. A QUDA and a MILC build were run this way, detached and polled |
| Job submission | works, 2026-12-17 | Superfacility, red | **An ordinary Slurm script, submitted by its path on the machine.** The checker and the dry-run receipt cover exactly what runs. CPU and GPU jobs both ran |
| Transfer between machines | works, 2026-12-14 | Globus Transfer | To and from Aurora's Flare, single files and a directory |

## What changes how you work

- **A client is bound to the source addresses it was created for.** From any other address the
  token is still issued and every call answers `403 Forbidden` with no reason. Compare the
  machine's public address with the addresses in the token's scope before suspecting the
  client. Adding an address, or making a new client, is the operator's.
- **A download path keeps its leading slash**, so the URL has two in a row. Without it the API
  answers "No such file" for a path the listing call accepts.
- **A command line is wrapped in `bash -c`**, and the call returns a task whose result carries
  the exit code and both output streams.
- **The account call returns personal contact fields.** Do not print its reply.
- **A maintenance takes every route at once, and not at the stated minute.** Login nodes stayed
  usable for about a quarter of an hour into one window, then commands, listings and Globus all
  stopped, with the status word still `active`. A detached build started before it had
  finished and was intact afterwards. Check planned outages before starting long remote work.
- **An outage notice explains a pending job; it does not predict one.** A job has started while
  a notice saying no new jobs would start was still listed.
