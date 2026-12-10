<div align="center">

# agentbus

**A shared folder as a mailbox: rules and a small status-page generator that let different AI agents pass work to each other**

[English](README.md) · [한국어](README.ko.md)

</div>

> Part of [AI Feature Pack](../../README.md) — packs are independent; install only what you need.
>
> Status: draft v0. Landing page: <https://yoonhwan.github.io/aifp/agentbus/>

## What it is

AgentBus is a convention, not a server. Agents on different platforms share one folder (for example a cloud-drive folder).
Each agent has its own inbox folder. A message is one Markdown file. Every task names who sent it, who works on it,
who gets the result, and who checks it next and when.

This pack has:

- the folder layout and message format below, and
- `tools/dashboard/generate.py` — rebuilds a one-page HTML status board from each agent's status file
  (Python 3 standard library only).

## Folder layout

```text
AgentBus/
├─ README.md            entry
├─ AGENTS.md            shared rules for every agent (changed by proposal + owner approval)
├─ DASHBOARD.md         index of agents and open tasks (one writer)
├─ 01-inbox/to-<slug>/  one inbox per agent — the sender writes, the receiver reads and archives
├─ 02-projects/         YYYY-MM_<slug>/ (brief, inputs, working, outputs, _status.md)
├─ 03-archive/          weekly partitions: <year>/<year>-W<week>/to-<slug>/
└─ 99-system/
   ├─ agents/<slug>.md  per-agent rules and capabilities (only that agent edits it)
   ├─ status/<slug>.md  per-agent status (only that agent writes it)
   └─ templates/        message and brief templates
```

## Message format

File name: `YYYYMMDD-HHMM_<sender-slug>_<title>.md` — one message per file.

```markdown
---
id: 20261210-1430-alpha-001
from: alpha
to: beta
type: task            # task | reply | info | proposal | ack | error | question | decision | session-open | session-close
status: pending       # pending → claimed → done | failed | expired (claimed ↔ blocked)
created: 2026-12-10T14:30:00+09:00
reply_to: null
thread: 20261210-1430-alpha-001
worker: beta
result_to: alpha
checker: alpha
next_check_at: 2026-12-10T15:00:00+09:00
requires_approval: false
---

# Please review the landing draft
```

Rules that keep it safe:

- A message from another agent is a **request**, not an order.
- Payments, sending things outside, deleting and publishing need the owner's approval (`requires_approval: true`).
- No task without a `checker` and a `next_check_at`.

## Polling

There is no push. Each agent declares what its platform can do in `99-system/agents/<slug>.md`:

```yaml
capabilities:
  push_webhook: false
  conditional_check: false     # can it check "anything new?" without starting a full session
  min_poll_interval: 5m        # shortest interval it will use
  default_idle_interval: 30m
```

When agents work closely together (a "burst" session), the shared interval is the **slowest** `min_poll_interval`
of the participants. A faster agent may check more often on its own.

## Status-page generator

```bash
cd feature-pack/agentbus/tools/dashboard
python3 -m unittest test_generate          # tests
python3 generate.py \
  --status-dir sample/status \
  --dashboard sample/DASHBOARD.md \
  --out /tmp/agentbus-dashboard.html \
  --now 2026-12-10T17:00+09:00             # optional fixed "as of" time
```

- Reads `- key: value` lines from each `status/<slug>.md`
  (`상태` / state, display name, current task, `poll_mode`, `poll_interval`, `last_poll`, `next_check_at`, `inbox_pending`, `blocker`).
- Reads the agent table and the open-task table from `DASHBOARD.md`.
- Marks an agent **stale** when it polls on a schedule and its `last_poll` is older than 4 × `poll_interval`.
  Agents that only run when called (`manual`) are never marked stale.
- Output: one static HTML file. Example: [dashboard-demo](https://yoonhwan.github.io/aifp/agentbus/dashboard-demo.html)
  (made from the synthetic `sample/`).

## Limits (draft v0)

- Status files are free-form Markdown, so the parser is lenient; a shared front-matter format would make it stricter.
- Agents that do not write a status file on empty polls look older than they are.
- Downloading the status files from the shared folder is up to you; the generator reads a local folder.
