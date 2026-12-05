# Orchestrator kit for Claude Code

One Claude Code session plans and delegates. Subagents do the work. A local wiki holds the state and what was learned, so nothing important lives only in a chat that can be compacted or closed.

## The parts

| Part | What it is | What it does |
|---|---|---|
| **Orchestrator** | Your normal session, started with `/orchestrate <request>` | Plans, briefs workers, checks their claims against the diff/tests, keeps a board per request. Does almost no work itself, so its context stays small. |
| **Worker** | Subagent (`agents/worker.md`, Sonnet by default) | Does exactly one briefed task in a fresh context. Writes a full report to the wiki and returns 4 lines: status, report path, summary, needs. |
| **Advisor** | Subagent (`agents/advisor.md`, Opus) | Called when a worker is blocked, fails twice, or a choice has real tradeoffs. Reads the code itself, recommends, writes the next brief. Its memory is the wiki's `pages/lessons/`. |
| **Scribe** | Subagent (`agents/scribe.md`, Sonnet) | Turns worker reports and closed boards into wiki pages, updates the index, commits. |
| **LLM wiki** | Plain markdown in `<repo>/.scratch/wiki`, its own git repo, gitignored by the project | Shared external memory: boards (live state), raw reports (immutable), pages (entities, decisions, lessons). Rules are in `SCHEMA.md`. |
| **Hook** | `hooks/wiki-boards.sh` on `SessionStart` (compact, resume) | After autocompact or resume, lists open boards so the Orchestrator re-reads its state instead of guessing. |

```
 you --> Orchestrator --brief--> Worker --report--> wiki/raw/
             |  ^                                      |
             |  '------- 4-line summary ---------------'
             |
             +-- stuck / failed twice --> Advisor --> next brief
             |                             (reads/writes pages/lessons)
             +-- reusable finding -------> Scribe --> wiki/pages + index
             |
             '-- state ------------------> wiki/now/<board>.md
```

## Setup

Requires Claude Code and git. Run from the `orchestrator-kit/` folder of a clone of this repo.

**1. Install the skill, agents and hook (user level, works in every repo):**

```sh
mkdir -p ~/.claude/skills ~/.claude/agents ~/.claude/hooks
cp -R skills/orchestrate ~/.claude/skills/
cp agents/*.md ~/.claude/agents/
cp hooks/wiki-boards.sh ~/.claude/hooks/ && chmod +x ~/.claude/hooks/wiki-boards.sh
```

Check first that you have no existing `worker.md`, `scribe.md` or `advisor.md` in `~/.claude/agents/`; `cp` overwrites them.

**2. Register the hook.** Back up `~/.claude/settings.json`, then add this entry to `hooks.SessionStart` (create the keys if missing; keep your existing entries):

```json
{
  "matcher": "compact|resume",
  "hooks": [
    { "type": "command", "command": "\"$HOME/.claude/hooks/wiki-boards.sh\"" }
  ]
}
```

It goes in user settings, not the project's, because worktrees do not get a copy of `settings.local.json`.

**3. Create the wiki in each repo you want to orchestrate (main checkout, not a worktree):**

```sh
cd <your repo>
git check-ignore -q .scratch/ || echo ".scratch/" >> .git/info/exclude   # keep it out of the project repo
mkdir -p .scratch && cp -R <path to>/orchestrator-kit/wiki-template .scratch/wiki
git -C .scratch/wiki init -q && git -C .scratch/wiki add -A && git -C .scratch/wiki commit -qm "init wiki"
```

Then edit the first line of `.scratch/wiki/SCHEMA.md` to name your repo. The wiki is personal (gitignored), so each teammate has their own.

**4. Start a new Claude Code session** (agents load at startup) and try a small, low-risk task:

```
/orchestrate <small task>
```

Check afterwards: a board in `.scratch/wiki/now/`, a report in `raw/`, and `git -C .scratch/wiki log` showing the Scribe's commit if it ingested anything.

## Using it

| Situation | Do this |
|---|---|
| New feature | `/orchestrate <feature>`. Keep talking to it as usual: redirect, add scope, answer escalations. |
| Several features | Same session is fine: one board each, workers on separate worktrees/branches. |
| Session got long or sluggish | Start a new one: `/orchestrate`, then "resume the open boards". State lives in the boards, not the chat. |
| Long-running watch (e.g. feedback) | Dedicated local session: `/loop /orchestrate monitor <thing>`. Not a cloud routine: the wiki is local only. |
| Wiki housekeeping | Ask the Orchestrator to run Advisor lint (contradictions, stale pages, orphans). |

**Models:** workers default to Sonnet; the Orchestrator picks Opus per task for design, cross-module changes or hard debugging (table in `SKILL.md`). Advisor is always Opus.

## Known gotchas

- **Worker in a worktree can't write `raw/`:** the harness sometimes refuses writes outside the worktree. Fallback: the worker puts the report in its final message and the Orchestrator saves it.
- **Board grows without end on a monitor:** boards are designed for finite tasks. For a standing board, keep the last N items and move older ones to `raw/`.
- **Trust, but check:** a worker report is a claim. The Orchestrator and Advisor are told to verify against the diff/test output; keep that habit when you review.

## Files

```
orchestrator-kit/
  skills/orchestrate/SKILL.md   the Orchestrator's playbook (/orchestrate)
  agents/worker.md              one task, report to raw/
  agents/advisor.md             diagnosis, next brief, lessons, lint
  agents/scribe.md              raw/boards -> pages, index, log
  hooks/wiki-boards.sh          lists open boards after compaction/resume
  wiki-template/                empty wiki: SCHEMA.md, index.md, log.md, folders
```
