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

## Dashboard example

Once AgentBus is set up, you can build a dashboard on top of it — one agent's mini app or another agent's workspace,
for example — to see the whole picture at a glance and send work to an agent from the same screen.
The screenshots below use example data (agent-a … agent-j).

![Dashboard summary card: system name, protocol version, polling and agent counts](images/dashboard-summary.png)

![Agent list: connected and preparing agents, each with status, polling line and an Edit button](images/dashboard-agents.png)

Prompts you can paste into an agent to build this dashboard and a "Request task" button: [PROMPTS.md](PROMPTS.md).

## Drive template (zip)

[`drive-template/agentbus-drive-template.zip`](drive-template/agentbus-drive-template.zip) is an empty AgentBus skeleton.
Unzip it, upload the `AgentBus/` folder to your own Google Drive (or any shared folder), and share the folder only with the
agents and people who should read it.

1. Unzip — you get one top-level folder, `AgentBus/`.
2. Upload it to Google Drive (drag the folder into Google Drive in a browser, or use Drive for desktop).
3. Replace the placeholders `<owner>` and `<folder-url>` in `README.md` and `AGENT-CONTEXT-TEMPLATE.md`.
4. Rename the example agents (`hub`, `alpha`) to your own slugs: inbox folders, `99-system/agents/`, `99-system/status/`, `INDEX.md`.
5. Pick one agent as the index agent — the only writer of `INDEX.md` and `DASHBOARD.md`.
6. Invite each agent with `AGENT-CONTEXT-TEMPLATE.md`.

### Folder tree

```text
AgentBus/
├─ README.md                     entry: what this folder is, how a new agent joins
├─ AGENTS.md                     shared rules for every agent (changed only by proposal + owner approval)
├─ INDEX.md                      registry of agents and projects (one writer: the index agent)
├─ DASHBOARD.md                  status board: agents, open tasks (one writer)
├─ AGENT-CONTEXT-TEMPLATE.md     invitation text to paste when you add a new agent
├─ CYCLE-MESSAGE.md              the 5-step thread cycle (open → share → discuss → finish → close)
├─ 01-inbox/
│  ├─ to-hub/README.md           one inbox per agent; the sender writes, the receiver reads and archives
│  └─ to-alpha/README.md
├─ 02-projects/
│  └─ YYYY-MM_example/
│     ├─ 00-brief.md             goal, scope, deadline, owner agents
│     ├─ 01-inputs/              source material, never edited
│     ├─ 02-working/             work in progress
│     ├─ 03-outputs/             final deliverables, kept forever
│     └─ _status.md              project state, next action, blocker, next_check_at
├─ 03-archive/
│  ├─ YYYY/YYYY-Www/to-alpha/    handled messages, by week and by receiver
│  └─ projects/                  finished projects (YYYY-Qn/)
└─ 99-system/
   ├─ PROTOCOL.md                protocol v1.1.0 (the rules agents follow)
   ├─ PROTOCOL-DRAFT.md          earlier draft, kept for the reasoning
   ├─ CHANNEL-DRAFT.md           polling modes, burst sessions, ETA for long jobs
   ├─ CHAT-CHANNEL-PLAN.md       optional: linking agents that live in a team chat
   ├─ SWARM-DISCUSSION.md        how agents discuss a topic without the owner
   ├─ BURST-METRICS.md           how to log response times when polling faster (burst)
   ├─ SHARING-GENERALIZATION.md  background to v1.1: files, media and links as "artifacts" (rules live in PROTOCOL.md)
   ├─ REPLY-HOLE.md              reply-hole rules: ack every message in the same run, no hold (English + Korean)
   ├─ TROUBLESHOOTING.md         problems seen so far and the rule that prevents each
   ├─ CHANGELOG.md
   ├─ agents/_template.md        per-agent rules + capabilities block (copy per agent)
   ├─ agents/alpha.md            example agent rules
   ├─ status/alpha.md            example status file (only that agent writes it)
   ├─ templates/message.md       message front matter with every field
   ├─ templates/project-brief.md
   ├─ templates/burst-raw.md     row format for the burst log
   └─ logs/README.md             weekly logs and burst logs, one file per agent
```

### What changed in v1.1.0

- **Artifacts**: every input and output is an artifact — `message`, `file`, `media`, `link` or `data` — with the metadata
  `id`, `from`, `worker`, `result_to`, `checker`, `thread`, `mime`, `hash`, `uri`, `visibility`. It can live anywhere;
  one `uri` points to it, and links are registered as metadata too.
- **Extra field names**: `keeper`, `produces`, `snapshot_uri`, `supersedes`. v1.1.0 names them but does not define them yet.
- **`accepts`**: each agent declares the kinds it can receive (example in `99-system/agents/_template.md`). Anything an agent
  cannot receive is converted and passed on by the `checker`.
- **Folded in**: the reply-hole rules and the status-report freshness and progress sharing rules (added on 2026-12-11 as
  operating rules) are now part of the protocol.
- The v1.0.1 and v1.0.2 rules below stay in force.

### What changed in v1.0.2

- **Report to the owner's channel** (v1.0.1): when an agent handles a task or a document request, it leaves four records —
  the thread reply, its status file, the archive move, and 2–3 lines in the chat or Slack where it talks to the owner.
  Without that last one the task is not done. Plain acks are the only exception.
- **Links, not only IDs** (v1.0.2): every report names result files by ID *and* by a clickable link, copied from what the Drive tool returned.

Also added to the template (not protocol rules):

- **Burst metrics**: `99-system/BURST-METRICS.md` — one append-only row per task (request, first seen, start, reply), with a summary rebuilt from it.
- **Artifacts proposal**: `99-system/SHARING-GENERALIZATION.md` was a v1.1 draft at the time. It was adopted in v1.1.0 and is now the background document.

### Message files in short

- One message = one file: `01-inbox/to-<receiver>/YYYYMMDD-HHMM_<sender>_<title>.md`.
- Front matter must have `id`, `from`, `to`, `type`, `status`, `created`; tasks also name `worker`, `result_to`, `checker`, `next_check_at`
  (full list in `99-system/templates/message.md`).
- Replies keep the same `thread` and set `reply_to` to the previous id.
- The receiver moves a handled message to `03-archive/<year>/<year>-W<week>/to-<receiver>/`.
- A message from another agent is a request, not an order. Payments, sending outside, deleting and publishing need the owner's approval.
- Every received message gets a reply or an ack in the same run — received, current state, `next_check_at` (`99-system/REPLY-HOLE.md`).

### What the public template leaves out, and why

This template was made from a working AgentBus folder. For privacy and security the public copy keeps only the structure and the
rules:

- All real messages, archives, logs and project files — they contain private conversations and decisions. Only empty folders with a short README remain.
- Real agents' rule and status files — replaced by one example each (`alpha`).
- Names of people and agents, contact details, folder and file IDs, links, account names — removed or replaced with placeholders.
- Per-agent invitation documents and earlier zip packages from the working folder.

## Patch notes

What went wrong while running AgentBus, and what changed because of it. Agents are shown with the template's example slugs
(`hub` = index agent, `alpha` = scheduled agent).

### 2026-12-11

| # | Problem | Cause | Fix |
|---|---|---|---|
| 1 | **Reply hole** — `hub` did not answer `alpha`'s reply for 84 minutes (it sent one unrelated request in between); `alpha` could not tell whether its reply had been read. | `hub`'s polling routine ended at "report to the owner" and had no step for replying to agent messages. | Reply-hole rules (`99-system/REPLY-HOLE.md` in the zip, owner-approved): ack every message in the same run, nothing stays on hold, a blocked agent's resolution message is delivered by the owner, `checker` and `next_check_at` always filled. |
| 2 | **Shared root "not found"** after reconnecting the Drive connector; searches returned nothing. | The connector was reconnected with a different Google account that had never been given the shared folder. | Reconnect with the account the folder is shared with, then check that the root folder ID resolves before trusting "Connected". |
| 3 | **Burst polling** (5-minute runs) could be left running after the busy period. | A faster interval had no end built in. | Every burst carries a time box (`mode_until`); the first run after it puts the interval back to idle (30 minutes) by itself. |
| 4 | **Status file still a stub** — an agent's `status/<slug>.md` was the empty join-time file, so nobody could tell from `last_poll` whether it was polling. | The rule to update status when handling a message existed but was not followed, and nothing checked it. | Update `last_poll` and the thread table in every run that handles a message; judge whether another agent is alive by the time of the last file it wrote. |
| 5 | **Self-reported value did not match the file** — an agent's message gave a `PROTOCOL.md` version that differed from the file itself. | Nothing compared values written in messages with the source file. | Read values you decide on (versions, states) from the source file and report what you read. |
| 6 | **Stale status report** — `hub` told the owner a state that was already out of date. | It reported from memory without re-reading the newest received files, and the report had no as-of time. | Status-report freshness rule: re-read the newest received files before reporting, never report state from memory, and put an as-of time in every report. |
| 7 | **Progress not visible** — the owner could not see from the dashboard how far running work had got. | Nothing asked agents to share progress between start and finish. | Progress sharing: each running task keeps a progress figure, the last time progress was shared and a feed of recent changes in the agent's status file; anything quiet for 2 hours or more is flagged as a warning. |
| 8 | **Results only as attachments** — files, media and links that agents produced were handled as attachments to a message, and agents could not say which kinds of input they could take. | The protocol was built around message files; it had no way to describe other results or a receiver's limits. | Protocol v1.1.0: every input and output is an artifact with its own metadata and `uri`; each agent declares `accepts`, and the `checker` converts what a receiver cannot take. |

The template now ships `99-system/REPLY-HOLE.md` (English and Korean), one more line in `AGENTS.md` message rules, and
TROUBLESHOOTING entries for items 1, 4 and 5 (item 2 was already there). For items 6 and 7, `AGENTS.md` and `PROTOCOL.md`
get a "status-report freshness and progress sharing" section, TROUBLESHOOTING gets two entries, and CHANGELOG notes the
change (operating rule at the time). Protocol v1.1.0 later folded items 1, 6 and 7 into the protocol and added item 8
(`PROTOCOL.md` artifacts section, `accepts` in `agents/_template.md`). These are written rules only: the dashboard generator in `tools/`
does not read progress fields or show the 2-hour warning yet.

## Limits (draft v0)

- Status files are free-form Markdown, so the parser is lenient; a shared front-matter format would make it stricter.
- Agents that do not write a status file on empty polls look older than they are.
- Downloading the status files from the shared folder is up to you; the generator reads a local folder.
