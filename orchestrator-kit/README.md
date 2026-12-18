# Orchestrator kit for Claude Code

One Claude Code session plans and delegates. Subagents do the work. A local wiki holds the state and what was learned, so nothing important lives only in a chat that can be compacted or closed.

## The parts

| Part | What it is | What it does |
|---|---|---|
| **Orchestrator** | Your normal session, started with `/orchestrate <request>` | Plans, briefs workers, checks their claims, keeps one board per feature, asks you. It never finishes a task itself, so its context stays small. |
| **Worker** | Subagent (`agents/worker.md`, Sonnet by default) | Does exactly one briefed task in a fresh context. Stops at a big choice instead of making it. Writes a full report to the wiki and returns a short summary. |
| **Advisor** | Subagent (`agents/advisor.md`, Opus) | Counsels the orchestrator on open choices, failed tasks and the plan of a large feature. Reads the code itself, recommends, and names what only you can decide. |
| **Scribe** | Subagent (`agents/scribe.md`, Sonnet) | Turns reports and closed boards into wiki pages, and lints them. |
| **LLM wiki** | Markdown in `<repo>/.scratch/wiki`, its own git repo, ignored by the project | Shared memory: boards (live state), raw reports (immutable), pages (entities, decisions, lessons). Rules are in its `SCHEMA.md`. |
| **`bin/wiki-boards`** | Script and `SessionStart` hook | Saves a board with its owner, keeps the board lists in `index.md`, warns when a board is out of date. After a compaction it points the session back at its own boards. |
| **`bin/heavy-run`** | Script and `PreToolUse` hook | At most two test suites or builds run at once on the machine, across all sessions. |
| **`hooks/worker-brief.py`** | `PreToolUse` and `SubagentStop` hook | Refuses an incomplete brief, work that continues an undecided task, and a worktree copied from the wiki repo. |

```
              you
               ^
               |  approvals, big decisions
               v
         ORCHESTRATOR <--- question / advice ---> ADVISOR
           |       ^
     brief |       | report
           v       |
            WORKER ----- full report ----> wiki/raw ---> SCRIBE ---> wiki/pages
```

## Who decides

| The worker reports | What happens |
|---|---|
| `done`, small choices only | The orchestrator accepts it |
| A small choice that the code, an ADR, a wiki page or a reviewer's evidence settles | The orchestrator settles it: `DECISION: ... (orchestrator)`, with the evidence on the board |
| `blocked` on `setup` | The orchestrator fixes the dispatch |
| `blocked` on `user` (sign-in, access) | It asks you |
| `blocked` on `decision`, `failed`, or a big choice inside a `done` report | It consults the advisor, then puts a `DECISION: ... (advisor)` line in the next brief |
| A choice that changes the product's behaviour, the scope, stored production data, security, cost or an earlier decision, or that cannot be undone | It asks you, with the advisor's recommendation |

The hook enforces an `(advisor)` or `(user)` line after a `failed` or undecided report, and refuses `(advisor)` when no advisor answered in the thread. It cannot see a big choice inside a `done` report or a big choice labelled `(orchestrator)`, and it cannot check that `(user)` is true: only the role texts and the board cover those.

## Setup

Requires Claude Code, git and Python 3.9+ on macOS or Linux. Run from the `orchestrator-kit/` folder of a clone of this repo. To update later, pull and repeat steps 1 and 2.

**1. Install the skill, agents, scripts and hook (user level, works in every repo):**

```sh
mkdir -p ~/.claude/skills ~/.claude/agents ~/.claude/hooks ~/.claude/bin
cp -R skills/orchestrate ~/.claude/skills/
cp agents/*.md ~/.claude/agents/
cp hooks/worker-brief.py ~/.claude/hooks/
cp bin/heavy-run bin/wiki-boards ~/.claude/bin/ && chmod +x ~/.claude/bin/heavy-run ~/.claude/bin/wiki-boards
```

Check first that you have no other `worker.md`, `scribe.md` or `advisor.md` in `~/.claude/agents/`; `cp` overwrites them.

**2. Register the hooks.** Back up `~/.claude/settings.json`, then merge these entries into `hooks` (keep your existing entries):

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "compact|resume|clear",
        "hooks": [{ "type": "command", "command": "\"$HOME/.claude/bin/wiki-boards\" --hook" }]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [{ "type": "command", "command": "\"$HOME/.claude/bin/heavy-run\" --hook", "timeout": 10 }]
      },
      {
        "matcher": "Agent|SendMessage",
        "hooks": [{ "type": "command", "command": "python3 \"$HOME/.claude/hooks/worker-brief.py\"", "timeout": 10 }]
      }
    ],
    "SubagentStop": [
      {
        "matcher": "worker|advisor",
        "hooks": [{ "type": "command", "command": "python3 \"$HOME/.claude/hooks/worker-brief.py\"", "timeout": 10 }]
      }
    ]
  }
}
```

They go in user settings, not the project's, because worktrees do not get a copy of `settings.local.json`. If you installed an earlier version, remove its `wiki-boards.sh` entry and file.

The `heavy-run` hook applies to every session, also without `/orchestrate`. Leave its entry out if you do not want that. Its limit (`SLOTS = 2`) was measured on an 8-core, 16 GB laptop: change it for your machine.

**3. Create the wiki in each repo you want to orchestrate (main checkout, not a worktree):**

```sh
cd <your repo>
git check-ignore -q .scratch/ || echo ".scratch/" >> .git/info/exclude   # keep it out of the project repo
mkdir -p .scratch && cp -R <path to>/orchestrator-kit/wiki-template .scratch/wiki
git -C .scratch/wiki init -q && git -C .scratch/wiki add -A && git -C .scratch/wiki commit -qm "init wiki"
```

Then edit the first line of `.scratch/wiki/SCHEMA.md` to name your repo. The wiki is personal (ignored by the project), so each teammate has their own.

To update an existing wiki, replace its `SCHEMA.md` (keep your own additions), give each board in `now/` the front matter that the schema shows, and run `~/.claude/bin/wiki-boards index`.

**4. Start a new Claude Code session** (agents load at startup) and try a small, low-risk task:

```
/orchestrate <small task>
```

Check afterwards: a board in `.scratch/wiki/now/` with a `thread:`, and a report in `raw/`.

## Using it

| Situation | Do this |
|---|---|
| New feature or fix | `/orchestrate <feature>`. Keep talking to it as usual: redirect, add scope, answer questions. |
| Several features | The same long session is fine: one board each, a fresh worker per task. Give a feature its own session when it needs a long design or more than about 6 tickets. |
| Context compacted | Nothing to do. The hook points the session back at its boards. |
| Feature finished | The orchestrator closes the board; the scribe moves what was learned into pages. |
| A useful answer outside `/orchestrate` | Save it to `raw/` and ask for the scribe to ingest it. |

**Models:** workers default to Sonnet; the orchestrator picks Opus per task for design, cross-module changes or hard debugging (table in `SKILL.md`). The advisor is always Opus.

**Review:** every MR gets a review by a second worker before you are asked to merge. The skill uses `scrutinize-until-ship` when you have it, and a plain cold review when you do not.

## Known gotchas

- **A running session keeps the agent texts from its start.** After an update, restart it, or tell it to add "Read `~/.claude/agents/worker.md` first" to its briefs.
- **Worker in a worktree can't write `raw/`:** the harness sometimes refuses writes outside the worktree. Fallback: the worker puts the report in its final message and a new worker or the orchestrator saves it.
- **`isolation: worktree` copies the repo of the current folder.** From inside the wiki that is the wiki repo, so the hook refuses it.
- **A big feature outgrows its board:** `wiki-boards` warns at 15 KB. Ask the scribe to shrink it.
- **Trust, but check:** a worker report is a claim. The orchestrator and advisor verify it against the diff and test output; keep that habit when you review.

## Files

```
orchestrator-kit/
  skills/orchestrate/SKILL.md   the orchestrator's playbook (/orchestrate)
  agents/worker.md              one task, report to raw/, stops at big choices
  agents/advisor.md             plan check, recommendation, lessons
  agents/scribe.md              raw/boards -> pages, index, log, lint
  bin/wiki-boards               save boards, rebuild the index, compaction hook
  bin/heavy-run                 limit test suites and builds, with its hook
  hooks/worker-brief.py         guard briefs, decisions and worktrees
  wiki-template/                empty wiki: SCHEMA.md, index.md, log.md, folders
```
