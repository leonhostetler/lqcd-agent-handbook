---
title: Acting on Frontier from elsewhere
summary: What can be done on Frontier without a login shell - files only, through OLCF's high-assurance Globus collection, which needs a sign-in with an OLCF identity renewed every three days. No route for commands, job submission or allocation balances has been used; OLCF's IRI endpoint lists Frontier with compute support and needs a token that was not available.
scope: [machine:frontier]
load_when: Frontier is declared as a remote machine, or a task needs files listed on or moved from Frontier, or asks whether a job or command can be run on Frontier from another machine.
evidence: docs
sources:
  - operator's remote-access test records
  - https://docs.olcf.ornl.gov/services_and_applications/s3m/
  - https://amsc-moderate.s3m.olcf.ornl.gov/api/v2/openapi.json
observed: "2026-12-17"
observed_on:
  machine: frontier
review_by: "2027-03-17"
---

# Acting on Frontier from elsewhere

Read [`../../conventions/remote-machines.md`](../../conventions/remote-machines.md) first; it
owns the rules. Most of this page is what OLCF publishes. The three rows under "Used" were
seen in calls: the health call and the listing twice each, the transfer once.

## Used

| Capability | State | Route | What was seen |
|---|---|---|---|
| Facility health | works, 2026-12-17 | OLCF's API, no login | `status/resources` lists Frontier and its state |
| List files | works, 2026-12-14 | Globus Transfer | Collection "OLCF DTN (Globus 5)" |
| Transfer to another machine | works, 2026-12-14 | Globus Transfer | One file to Aurora's Flare, checksum verified by Globus. File mode is not preserved. Writing to Frontier was not tried |

**The collection is high-assurance.** It is authorised by a recent sign-in with an OLCF
identity in the Globus session, not by a per-collection consent, and the sign-in lasts three
days. The official Globus command-line client can request it (`globus session update` with
OLCF's identity provider); a facility-specific token helper for another site cannot. A checksum
on Frontier can be read only by Globus during a transfer, so it cannot be checked independently.

## Variables the tools read

| Variable | Holds |
|---|---|
| `LQCD_REMOTE_GLOBUS_CLI` | the path of the `globus` command-line client, shared by every machine |

## Published, not used

- **OLCF's IRI endpoint**, base `https://amsc-moderate.s3m.olcf.ornl.gov/api/v2`. Without a
  login it lists Frontier with compute support. Its published interface declares the same job
  specification and the same compute calls as ALCF's, and **no file, account or task calls**.
  It needs a personal access token that was not available, so no authenticated call was made.
- **OLCF's S3M API**, base `https://s3m.olcf.ornl.gov`, which OLCF labels early release. Its
  compute documentation covers testbed machines only. Its tokens belong to a project, and a
  job submitted with one runs as a project account, not as the operator, which changes who owns
  the files and how the account rule reads.

No route was found for running a command or reading an allocation balance. With the IRI
endpoint and no command route, a build would have to run as a batch job, under a ceiling.
