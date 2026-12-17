# Start Session Playbook

Use this playbook before any project action. Report each stage concisely and stop on a hard
gate rather than guessing.

## 1. Verify the frontend preflight

Require `LQCD_HANDBOOK_FRONTEND` to identify a supported adapter, then follow its preflight:

- `claude`: `playbooks/start-session-claude.md`
- `codex`: `playbooks/start-session-codex.md`

A missing or unknown frontend marker means handbook loading is unverified. Report partial
loading and stop. Never repair it by assuming that another frontend's loading rules apply.

## 2. Validate identity and freshness

Resolve `LQCD_HANDBOOK` with `realpath`. Confirm `handbook.yaml` names
`lqcd-agent-handbook`, canonical `AGENTS.md` exists, and the active frontend's entrypoint
and skill named in `launcher.frontends` exist. Confirm every declared entrypoint mirror is
byte-for-byte equal to `AGENTS.md`.

If `repository.canonical_remote` is set, require `origin` to match it exactly. During
bootstrap, when it is unset, report that exact remote identity cannot yet be checked; if
`origin` exists, its repository basename must still be `lqcd-agent-handbook`.

List `inbox/proposals/` and `inbox/rejections/`, ignoring `.gitkeep`. Every entry found is
pending intake awaiting a developer-mode decision, whether or not Git tracks it: a committed
entry is one transported from another clone for review, never one already admitted. Report
every entry and its tracked state. A committed entry produces no status output, so this
listing — not `git status` — is what detects intake.

Then inspect `git status --porcelain=v1 --untracked-files=all`. Classify a path as untracked
pending intake only when Git reports `??`, the path is directly under `inbox/proposals/` or
`inbox/rejections/`, and its name follows `<ISO8601>-<machine>-<uuid>.yaml`. This status
classification is structural: it does not inspect or clear the file's contents. Any other
status entry is a hard gate.

The tooling paths an agent sandbox writes placeholders into — `.mcp.json`, `.claude/*`,
`.agents/*`, excluding the handbook-owned `skills/` directories — are ignored in
`.gitignore`, so they never reach that gate whatever the sandbox makes them. Extend the
ignore list when a frontend adds a tooling path, and never add an entry to wave through a
path the gate stops on: outside those declared paths, a `??` entry is real.

Fetch the configured upstream when available. If the fetch fails because the environment
cannot take Git's credential lock — a sandbox with a read-only `HOME` reports
`unable to get credential storage lock` — retry once as
`GIT_TERMINAL_PROMPT=0 git -c credential.helper= fetch`. That needs no credentials for a
public HTTPS remote and fails fast instead of hanging on a prompt. That lock error is a denied
write wearing a misleading message; see [`../conventions/agent-sandbox.md`](../conventions/agent-sandbox.md)
for the class. If the retry also fails,
freshness is unverified: report that and stop rather than continuing on possibly stale
knowledge. If local HEAD matches upstream, continue.
If upstream is a fast-forward and the tree is clean or contains only untracked pending
intake, pull with `git pull --ff-only`. On an incoming-path collision, other dirtiness, an
ahead branch, a missing upstream, or divergence, report the state and stop before using
potentially stale knowledge. Developer mode additionally requires a clean tracked tree;
untracked pending intake is the sole exception, and committed intake needs none because it
leaves the tree clean.

## 3. Check user-wide session logging

First run `"$LQCD_HANDBOOK/tools/setup-tool-python" --check` and record its state. The developer
tools — the validator, the index builders, the change-proposal harness and the test suite — need
an interpreter carrying the packages in `tools/requirements.txt`; the checks below and every
other operational tool need only Python 3.10+. The check reports `ready` when the per-user tool
Python is built and current, and `not needed`, naming the interpreter, when the dispatcher
already selects another interpreter that carries those packages. That is the default, and it is
never a reason to offer the build. A user-mode session reports the state in one line and makes no
offer. In developer mode, only when it is `missing`, `stale`, or `broken` — no interpreter
carries the packages — include one non-blocking offer: "The tool Python is <state>. Say \"set up
the tool Python\" to build it for this user account." If a developer tool later fails for want of
a package on the interpreter it selected, make the same offer then. The handbook mode is settled
in step 5, so make the offer in the final report, or when developer mode is declared later in the
session. On explicit acceptance run `"$LQCD_HANDBOOK/tools/setup-tool-python"`, which needs
access to the Python package index.

Run `"$LQCD_HANDBOOK/tools/run-session-logging-python"
"$LQCD_HANDBOOK/tools/check-session-logging.py" --frontend
"$LQCD_HANDBOOK_FRONTEND"` after freshness is established. The runner selects a compatible
versioned interpreter without changing the module environment. This is a diagnostic, not a
hard gate. Do not install or repair user-level hooks automatically.

Record the reported state for the final orientation summary. When it is `missing`,
`stale`, or `broken`, include one non-blocking offer: "Session logging is <state>. Say
\"enable session logging\" to install or repair it for this user account." Do not ask a
second mandatory startup question. On explicit acceptance, follow
`playbooks/session-logging.md`.

In the same step run `"$LQCD_HANDBOOK/tools/run-session-logging-python"
"$LQCD_HANDBOOK/tools/check-submission-guard.py" --frontend "$LQCD_HANDBOOK_FRONTEND"` and
record its state too. It is the pre-tool interception of the scheduler submit command described
in `conventions/batch-scripts.md`; a session without it relies on the agent's diligence to run
the checker and the dry-run harness, which is the diligence that has failed. When the state is
`missing`, `stale`, or `broken`, add the same kind of non-blocking offer — "The submission guard
is <state>. Say \"enable the submission guard\" to install it" — and on explicit acceptance run
`"$LQCD_HANDBOOK/tools/run-session-logging-python"
"$LQCD_HANDBOOK/tools/install-submission-guard.py" --frontend "$LQCD_HANDBOOK_FRONTEND"`.
Under Codex the state after installation is `configured`, not `enabled`: the handler is in
place but Codex runs it only once the operator has reviewed and trusted it in `/hooks`. Report
that plainly — "the submission guard is configured but not yet trusted; open `/hooks` and trust
the PreToolUse guard" — and never treat a configured-but-untrusted guard as enforcing.

## 4. Detect machine and software

Report rather than ask. Run the handbook detector exactly once:

```bash
"$LQCD_HANDBOOK/tools/detect-machine.sh"
```

Record its exact output as the detected machine. The detector owns machine-profile
selection; do not identify the machine by listing or reading profiles. If it reports
`unknown`, report that result and do not open `machines/INDEX.md`, any
`machines/*/machine.yaml`, or any stack record. The node type is then undeclared and there
is no matching validated stack.

The detector names the **local machine**, where this shell runs. A machine the session acts on
from elsewhere is a **remote machine**: it is declared by the operator, never detected, and
nothing of it is opened before that. `unknown` is the ordinary result on a laptop and does not
prevent declaring one.

Detect working-directory software and version from `git remote -v`, `git rev-parse HEAD`,
branch, and recognizable project files. If the working directory is not a Git checkout,
use the already-loaded project instructions and a bounded check of top-level project
markers; do not recursively inventory the workspace. At this stage do not load a machine
profile, software profile, stack, or work-mode document.

## 5. Establish modes

Default the handbook mode to **user**. Accept **developer** only when explicitly declared;
then read `ARCHITECTURE.md`, `ROADMAP.md`, `handbook.yaml`, and `modes/developer.md`.
Do not read `DEVLOG.md` at startup; it is opened by name when an episode's evidence is
needed.

Do not ask for a work mode. The work modes are debugging,
engineering, performance, benchmarking, tuning, and production. They are inferred and announced
at the first substantive task and at each shift, under `conventions/work-modes.md`: read
`modes/<work-mode>.md` for each mode announced, when it exists. If the operator states a mode
at startup, record it and read its document then. If a mode document has not landed during
bootstrap, report that limitation and use no unrecorded conventions.

## 6. Resolve targeted Tier-1 context

Once the handbook mode is settled:

- when the detected machine is not `unknown`, open only
  `machines/<machine>/machine.yaml`; do not open `machines/INDEX.md` or any other machine
  profile;
- when the working-directory software is recognized and its profile exists, open only the
  matching `software/<software>/project.yaml`;
- derive the nearest validated stack only from the detected machine's `stacks/` and the
  detected software and environment. Do not inspect stacks for any other machine, and load
  only the nearest matching `stack.yaml` when one exists. Otherwise report
  `no matching validated stack`.
- when a detected software has a Git checkout in the working directory and a
  `software/<name>/project.yaml`, run
  `"$LQCD_HANDBOOK/tools/run-upstream-drift" --checkout <name>=<checkout>` and report its
  final summary line; in developer mode also report its per-merge rollup. It names the leaves
  whose cited files, lines, or merge status moved since they were observed and judges no
  claim. If no interpreter carries PyYAML, report that the drift check did not run.
- when a candidate stack records `superseded_by`, report the supersession — successor and
  covered work — whenever that candidate is nearest or tied for nearest. For the covered
  work, prefer a listed successor whose `validated_on` includes the resolved node type, even
  when the superseded stack matches the environment more closely; say that you did so, and
  load the successor's `stack.yaml` in its place. With node type undeclared, report the
  supersession without choosing. A superseded stack stays nearest for work outside the covered
  work and for reproducing its own results.

When the operator declares a remote machine, at startup or later, read
[`../conventions/remote-machines.md`](../conventions/remote-machines.md) and follow its
declaration steps: they open that machine's `machine.yaml`, its `remote-access.md` when one
exists, and its nearest stack when the work needs one. The rule against other machines'
profiles and stacks above governs undeclared machines. If the working project's instructions
record remote machines, list them in the orientation report as recorded and unconfirmed, and
act on none until the operator confirms it. For each machine listed, declared or recorded, run
`"$LQCD_HANDBOOK/tools/run-facility-health" MACHINE ...` and report what it prints, including
any machine whose health it could not establish; the tool uses no login and changes nothing.
Run `"$LQCD_HANDBOOK/tools/run-remote-access-status" MACHINE ...` for the same machines and
report each route's state as printed, keeping *not configured* and *could not check* apart
from *refused*.

A login host alone cannot reveal the intended node type. An explicit operator declaration
wins; without one, resolve the sole `node_types` entry in the matching machine profile as
the default. If the profile has multiple entries, leave node type undeclared until the
operator selects one. Reconcile the resolved type with accelerator telemetry once a job
runs.

Routing does not end here. `INDEX.md` and the domain indices — `conventions/INDEX.md` included —
are **task-time** surfaces to re-consult whenever the task narrows or changes, not session-start
loads. Naming them at orientation is deliberate: a convention whose only pointer is a Tier-0
standing rule has been observed not to load at the moment it applied.

End with a compact orientation report: frontend, handbook identity/freshness, handbook
mode, any work mode the operator already stated, machine, any remote machines declared or recorded, software/commit, node type, nearest stack and any supersession of
it, any staleness warning, and pending intake — stating the count and tracked state, or that
the inbox is empty — plus the tool-Python, session-logging and submission-guard states and
offers when applicable. Never report the inbox as empty on the strength of a clean `git status`.

Close the report with one question about the work. When the already-loaded project instructions
or the top-level project files checked in step 4 make the logical next action clear, name that
action and ask whether the operator wants to do it. When the working directory is new or shows
no clear next action, ask what the operator wants to work on. Do not begin the action before the
operator answers. Do not widen the bounded check of step 4 to look for one, and do not read
`session_*.log` for one.
