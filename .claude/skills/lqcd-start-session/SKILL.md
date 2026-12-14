---
name: lqcd-start-session
description: Orient an LQCD session by validating handbook loading and freshness, detecting machine and software state, and establishing modes. Use at the start of every session using this handbook.
---

# Start an LQCD session in Claude Code

Before project work, follow `$LQCD_HANDBOOK/playbooks/start-session.md` exactly. It routes
first through `$LQCD_HANDBOOK/playbooks/start-session-claude.md`.

## Preconditions and independent safeguards

The session must have been started through `$LQCD_HANDBOOK/tools/lqcd-claude`. If
`LQCD_HANDBOOK_LAUNCHED=1`, `LQCD_HANDBOOK_FRONTEND=claude`, or
`CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` is absent, report partial loading and stop;
do not proceed under procedures without Tier-0 rules.

Until orientation completes:

- default to user mode and do not edit handbook files outside new unique `inbox/` entries;
- do not submit scheduler jobs without an explicit campaign-scoped node/GPU-hour ceiling;
- do not admit private, unpublished, credential, allocation, or local-path material;
- do not guess which handbook clone, machine, node type, software, stack, or mode applies.

Report detected facts, then name the evident next action and ask whether to do it, or ask
what to work on. Never ask for a work mode; it is inferred from the task. Developer mode is accepted
only when the operator declares it explicitly.
