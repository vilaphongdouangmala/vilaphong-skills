# vilaphong-skills

My personal [Claude Code](https://docs.claude.com/en/docs/claude-code) configuration, shared publicly. Two things live here:

- **[`CLAUDE.md`](#claudemd--global-guidelines)** — behavioral guidelines Claude follows in every project.
- **[`skills/`](#skills)** — installable agent skills.
- **[`orchestrator-kit/`](./orchestrator-kit)**: an orchestrator workflow (skill, worker/advisor/scribe subagents, hooks and a per-repo LLM wiki template).

Take whichever you want; the install steps for each are below.

---

## `CLAUDE.md` — global guidelines

Behavioral instructions that reduce common LLM coding mistakes (think before coding, keep changes surgical, prefer simplicity). Adapted from [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills/blob/main/CLAUDE.md), with four added sections: diagramming code paths when explaining flows (§6), working with GitLab via the `glab` CLI (§7), explaining in ASD-STE100 Simplified Technical English (§8), and using a repo's LLM wiki (§9).

Claude Code automatically reads `~/.claude/CLAUDE.md` and merges it into **every** project on your machine. Set it up once:

```bash
# Optional: back up an existing global file first
cp ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.backup 2>/dev/null || true

# Install
mkdir -p ~/.claude
curl -fsSL https://raw.githubusercontent.com/vilaphongdouangmala/vilaphong-skills/main/CLAUDE.md \
  -o ~/.claude/CLAUDE.md
```

Open Claude Code in any project and it now follows these instructions. Re-run the `curl` to update later.

---

## Skills

Reusable [agent skills](https://docs.claude.com/en/docs/claude-code/skills) under [`skills/`](./skills), grouped into categories. Each skill is a directory with a `SKILL.md` that Claude loads on demand when your request matches it.

### Available

| Skill | Category | What it does |
|-------|----------|--------------|
| [`before-after-map`](./skills/engineering/before-after-map) | `engineering` | Build a one-page Artifact that shows how an MR or a planned change alters architecture, component wiring, call sequences, or user journeys: each lens a Before / After pair with the delta marked. Overview only. Ships with a fictional worked example. Invoke explicitly with `/before-after-map`. |
| [`html-diagram-layout`](./skills/engineering/html-diagram-layout) | `engineering` | Build a boxes-and-arrows system diagram as an HTML artifact from a generated SVG, with a gate script that rejects overlapping wires and overflowing labels before publish. Used by `before-after-map` for graphs that are not simple chains. Invoke explicitly with `/html-diagram-layout`. |
| [`mr-visual-review`](./skills/engineering/mr-visual-review) | `engineering` | Build a one-page visual review (Artifact) of a large MR before merge: before/after file trees, plain-language changes per child MR, a docs line diff, and merge notes. Every number comes from a bundled `collect.sh`. Invoke explicitly with `/mr-visual-review`. |
| [`upward-comms`](./skills/workflow/upward-comms) | `workflow` | Rewrite engineer-to-engineer content for engineering-org leadership (VPs, directors, PMs, release managers) and shape it for the channel: ticket comment, chat post, async standup, email, or meeting talking-points. Platform-agnostic, draft-only. |
| [`write-ticket`](./skills/workflow/write-ticket) | `workflow` | Turn raw material (requirements, a client's bug report, meeting notes) into a paste-ready ticket that passes a Definition of Ready — classifies the work type, asks for gaps in one round, and outputs a title, description, and labels. Ships with the full ticket convention. |

### Install

Copy a skill directory into your Claude Code skills folder — `~/.claude/skills/` for every project, or `<project>/.claude/skills/` for one:

```bash
git clone https://github.com/vilaphongdouangmala/vilaphong-skills.git
cp -R vilaphong-skills/skills/workflow/upward-comms ~/.claude/skills/
```

Start a new Claude Code session and the skill is available.

---

## Orchestrator kit

[`orchestrator-kit/`](./orchestrator-kit) runs a request as one planning session (`/orchestrate`) that delegates to worker, advisor and scribe subagents, with state kept in a local markdown wiki so it survives compaction. Hooks check the hand-offs and limit how many test suites run at once. Setup and usage are in its [README](./orchestrator-kit/README.md).
