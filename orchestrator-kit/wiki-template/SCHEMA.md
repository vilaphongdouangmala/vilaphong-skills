# Wiki schema

External memory for orchestrated work in this repo. Read `index.md` first, then only the pages you need.

## Layout

| Path | Holds | Written by |
|---|---|---|
| `index.md` | One line per page, by category | Scribe; the Boards lists only by `wiki-boards` |
| `log.md` | Append-only operation log | Everyone (append only) |
| `now/<slug>.md` | One board per feature: live state, not knowledge | The thread that owns it |
| `raw/` | Worker reports, issue/MR dumps, client material. Immutable. | Workers, Orchestrator |
| `pages/entities/` | Apps, tables, outputs, external systems | Scribe |
| `pages/decisions/` | Why something is the way it is, when no ADR covers it | Scribe |
| `pages/lessons/` | Traps, failed approaches, measured facts | Advisor, Scribe |

## Rules

- `raw/` is never edited after it is written.
- The repo is the source of truth for code, ADRs and `CLAUDE.md`. Link with a repo-relative path; never copy. The wiki holds what the repo cannot: why, traps, state, measurements.
- One fact lives on one page; other pages link to it.
- Links are relative markdown: `[Payment retry policy](../entities/payment-retry-policy.md)`.
- Dates are absolute (`2026-11-23`). No em-dashes.
- A page stays under ~150 lines; split it when it grows past that.
- Contradiction with an existing page: do not overwrite silently. Record both under `## Conflicts` with sources and flag it in the log.

## Page format

```markdown
---
title: Payment retry policy
type: entity | decision | lesson
updated: 2026-11-23
sources: [raw/2026-11-23-payment-retry-fix-1.md, docs/adr/0012-....md]
---

One-sentence summary.

## Facts
## Open questions
## Conflicts        (only when present)
## Related          (links)
```

## index.md format

```markdown
## Boards (open)
- [Payment retry fix](now/payment-retry-fix.md): active, backfill pending

## Entities
- [Payment retry policy](pages/entities/payment-retry-policy.md): retries are capped at 3, backoff doubles

## Decisions
## Lessons
```

One line per page, at most ~120 characters.

## log.md format

```markdown
## [2026-11-23] ingest | Payment retry fix report 1
- updated pages/entities/payment-retry-policy.md; new lesson pages/lessons/retry-header-is-seconds.md
```

Ops: `board`, `report`, `ingest`, `query`, `lint`, `promote`. Recent activity: `grep "^## \[" log.md | tail -10`.

## Board format (`now/<slug>.md`)

```markdown
---
title: Payment retry fix
status: active | blocked | done
thread: <owner's thread or session id, set by wiki-boards>
issue: <umbrella issue iid, when there is one>
updated: 2026-11-23
---

## Goal
## In flight     (worker, brief one-liner; "none" when empty)
## Next          (the first line is the next action)
## Done          (one line per ticket, with its raw/ report)
## Decisions     (each choice, its reason, and who made it: user, advisor or orchestrator)
```

- After each edit run `~/.claude/bin/wiki-boards save <slug>`. It stamps owner and date, rebuilds the Boards lists in `index.md`, commits, and warns about a board that is no longer true.
- In flight and Next are replaced, never appended to: after a compaction the owner acts on them.
- Only the owner changes a board. `--force` takes over a board that the user gave you.
- A board stays under 15 KB. Lasting facts belong in `pages/`: ask the scribe to shrink it.

## Operations

- **Report** (worker): write the full report to `raw/<date>-<board-slug>-<n>.md`; return a short summary plus the path.
- **Ingest** (scribe): read the raw file, update or create pages, update `index.md`, append to `log.md`. Touch only what the source supports.
- **Close** (scribe): when a board is done, ingest it with all its raw reports, then lint the pages touched.
- **Query** (anyone): read `index.md`, then pages; cite the page paths in the answer. An answer worth keeping goes back in: with the user's yes, write it to `raw/`, then the scribe ingests it. Log `query | <question>`.
- **Lint** (scribe, the touched pages at each close and the whole wiki every 30 days, logged as `lint | full`): contradictions, stale claims superseded by the repo or newer raw files, orphan pages, index lines with no page, facts that duplicate an ADR (replace with a link), oversized pages.
- **Promote** (user approves): move a page's content into `docs/` (ADR, glossary), leave a stub page that links to it.
