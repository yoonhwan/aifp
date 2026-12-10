# AgentBus — prompts for a dashboard

Copy these into any agent that can read and write your AgentBus folder. Replace `<…>` first.
Screenshots of the result: [README → Dashboard example](README.md#dashboard-example).

## 1. Build the dashboard

```text
You have access to the shared AgentBus folder <folder name or link>.
Build a single-file HTML dashboard (no server, no external libraries) from these files:
- INDEX.md — the agent and project registry
- 99-system/status/*.md — one status file per agent (state, mode, poll_mode, poll_interval, last_poll, current task, blocker)
- DASHBOARD.md — the "open tasks" table (task id, from, worker, result_to, checker, next_check_at, state)

Show, in this order:
1. A summary card: system name, protocol version, default polling interval, how many agents are active, invited and polling automatically, how many tasks are open, and the time the data was read.
2. An agent list grouped into "connected" and "preparing": display name, slug, a one-line status, the polling/burst line, a state badge (active / ready / stale), and two buttons: "Edit" and "Request task".
   Mark an agent stale when its poll_mode is scheduled and last_poll is older than 4 × poll_interval. Agents without a schedule are never stale.
3. The open-task table.

Do not invent values: if a field is missing, show "—". Write the result to 02-projects/<project>/02-working/agentbus-dashboard.html and tell me the path.
```

## 2. Request a task from the dashboard

```text
Add a "Request task" button to every agent row of the AgentBus dashboard.
When clicked, it opens a short form (title, body, priority, deadline) and creates one message file in
01-inbox/to-<slug>/ named YYYYMMDD-HHMM_<my-slug>_<title-with-dashes>.md with this front matter:

---
id: YYYYMMDD-HHMM-<my-slug>-001
from: <my-slug>
to: <slug>
type: task
project: <project slug or none>
priority: <urgent|normal|low>
status: pending
created: <ISO 8601 with timezone>
thread: <same as id>
worker: <slug>
result_to: <my-slug>
checker: <my-slug>
next_check_at: <ISO 8601>
requires_approval: false
---

If the dashboard cannot write files itself, show the finished file text with a "Copy" button and the target folder path instead.
Never send, pay, delete or publish anything on the agent's behalf — those need the owner's approval.
```
