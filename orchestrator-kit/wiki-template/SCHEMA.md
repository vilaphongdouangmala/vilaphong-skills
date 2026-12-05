# Wiki schema

External memory for orchestrated work in this repo. Read `index.md` first, then only the pages you need.

## Layout

| Path | Holds | Written by |
|---|---|---|
| `index.md` | One line per page, by category | Scribe |
| `log.md` | Append-only operation log | Everyone (append only) |
| `now/<slug>.md` | One board per orchestrated task: live state | Orchestrator |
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
updated: 2026-11-23
---

## Goal
## Done          (each line links its raw/ report)
## In flight     (worker, brief one-liner)
## Next
## Decisions     (made during this task, with reason)
```

## Operations

- **Report** (worker): write the full report to `raw/<date>-<board-slug>-<n>.md`; return a short summary plus the path.
- **Ingest** (scribe): read the raw file or a closed board, update or create pages, update `index.md`, append to `log.md`. Touch only what the source supports.
- **Query** (anyone): read `index.md`, then pages; cite the page paths in the answer. An answer worth keeping goes back in as a page via the scribe.
- **Lint** (advisor, on request or weekly): contradictions, stale claims superseded by the repo or newer raw files, orphan pages, index lines with no page, facts that duplicate an ADR (replace with a link), oversized pages.
- **Promote** (user approves): move a page's content into `docs/` (ADR, glossary), leave a stub page that links to it.
