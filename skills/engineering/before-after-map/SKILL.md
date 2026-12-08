---
name: before-after-map
description: Build an Artifact that shows an MR's (or a planned change's) architecture, component wiring, call sequence or user journey before and after, overview only.
disable-model-invocation: true
argument-hint: "MR (!123 or URL), branch, or ADR/plan path"
---

One page a reader skims to see **what changed shape**: which components exist, how they connect, in what order they talk, and how a user moves through the product, before and after. The **delta** is the subject; detail (files, symbols, tests) is left for later passes. For a file-tree and docs review of a large MR, use `mr-visual-review` instead.

## Steps

1. **Pin the change.** An MR: `glab mr view <iid> -F json` (or `gh pr view`), then `BASE=$(git merge-base origin/<target> <head>)`. A branch: same merge-base against the default branch. A plan or ADR not yet coded: the document is the "after", today's code is the "before". Done when you hold a before reference and an after reference.

2. **Pick the lenses.** Read the diff stat and the MR or ADR description, then choose only the lenses where shape changed:
   - **Architecture**: deployables, modules, stores, external systems.
   - **Wiring**: who calls whom, over what (HTTP, import, queue, DB table, file).
   - **Sequence**: the order of messages between components in one flow the change adds or alters (call, reply, async, fire-and-forget). One sequence per flow.
   - **Journey**: the steps a user takes, screen to screen or request to response.
   A lens whose before and after are identical is left out. A flow that did not exist before is a **new flow**: it gets an After only. Done when each kept lens names the change it shows in one sentence.

3. **Extract two graphs per lens** (one for a new flow). List nodes and edges for before and for after, each edge with its direction and transport. Trace every node and edge to code at that ref (an import, a client call, a route, a table read) or to a sentence in the ADR; drop what you could not trace. For a Sequence, list each flow's messages in order instead: from, to, label, and whether the sender waits for the reply. Mark each node, edge and message **added**, **removed**, **changed** or **kept**. Done when every added, removed and changed item cites the file or ADR line it came from.

4. **Draw the pair.** Each lens is a **Before / After pair**, oriented by the diagram's shape:
   - **Tall** (a top-down chain, a narrow graph): Before | After side by side, stacking Before-first below 760px. Each column is a chain of node cards joined by labelled arrows (the transport or action). A node present on both sides sits on the same row in each column.
   - **Wide** (a left-to-right journey, a broad graph): Before above After, full width. A node present on both sides sits in the same column in each band.
   - **Sequence**: a mermaid `sequenceDiagram` in `<pre class="mermaid">` (the viewer renders it natively), Before above After, the same participants in the same order on both. Solid arrows for a call the sender waits on, open arrows (`-)`) for fire-and-forget, `-->>` for replies. Prefix each delta message's label with `[new]`, `[changed]` or, on the Before side, `[removed]`, and wrap added or changed runs in a `rect` block. A **new flow** draws the After alone, its heading tagged `new`, with no Before and no `[new]` prefixes.
   Either way the shared nodes line up, so the eye reads only the delta. **Palette**: neutral ink, muted grey and one accent, and the accent marks the delta alone. Mark nodes by delta: **removed** dashed and struck on the Before side, **added** tagged `new` in the accent on the After side, **changed** with an accent border, **kept** plain; the mark is also spelled in text so it reads in greyscale. Each card names its system (web, API, worker, store) in a small muted label. Sequence `rect` blocks use the accent at low opacity. When a lens needs a real graph (fan-out, cycles) rather than a chain, draw it as SVG in each column and gate it as the `html-diagram-layout` skill describes. Done when every added, removed and changed item from step 3 appears on its side and you have looked at a render at desktop and phone width.

5. **Build the page.** Call Artifact `quickstart` (intent `other`) and follow its contract. Worked example: [example-digest-settings.html](example-digest-settings.html) (fictional MR !412); take its structure and palette. Sections, in order:
   - **Hero**: the change reference, and one sentence on what changed shape.
   - **One section per lens** (Sequence sections follow the Wiring section, one per flow): the Before | After pair (After only for a new flow), a one-line note under a side where it helps (what the old path lacked, what the new one guards), then 3 to 5 plain bullets on what the delta means for the reader: what now owns what, what no longer talks to what, which step a user gains or loses.
   - **What moved where**: a Concern | Before | After table, one row per concern that changed (where it is authored, where it is stored, its key, its record of change).
   - **What this page leaves out**: the detail areas a later pass could add (per component, per edge, tests, rollout), as a short list.
   Give every node an `id="n-<slug>"` that is stable across views, so a later detail section can link to it. Done when every section is filled from steps 2 and 3 and every bullet points at a node, edge or message on the diagram.

6. **Publish and report.** Publish with a one-sentence `description`. Tell the user the link, the lenses you left out and why, any node, edge or message you dropped as untraceable, and the detail areas they can ask for next (added later by reading the artifact URL and republishing to it).
