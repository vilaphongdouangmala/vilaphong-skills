---
name: html-diagram-layout
description: Build a boxes-and-arrows system diagram as an HTML artifact with verified, non-overlapping connections.
disable-model-invocation: true
---

A hand-placed diagram is a guess. Overlapping wires and overflowing labels are not styling problems — they are the absence of a **gate**: an executable check that fails on bad geometry before a human ever looks at the page.

So coordinates come from code. Write a **generator** that emits the SVG from a node and edge list, and a **gate** that rejects bad output. Every fix edits the generator; the SVG is build output.

## 1. Extract the graph

Before any layout, write down the node list and the edge list (endpoints plus direction). Derive each node's **degree** from that list.

Report any node with **degree zero** to the user rather than inventing a connection for it. A component in the picture with nothing attached is usually a real finding about the system, not a mistake in the diagram.

Completion criterion: every edge in the source appears exactly once in the edge list, and degrees are counted.

## 2. Place by adjacency, not by category

Grouping nodes by what they *are* (tiers, layers) sets the rows. Ordering within a row is decided by what they *touch*: connected nodes go adjacent, because an edge between neighbours needs no channel and cannot collide.

When a row's ordering is contested, **brute-force it**. Six nodes is 720 permutations — score each by how many same-row edges land adjacent and pick the best:

```js
const perms = a => a.length <= 1 ? [a] :
  a.flatMap((x,i) => perms([...a.slice(0,i),...a.slice(i+1)]).map(p => [x,...p]));
// score = count of same-row edges whose endpoints are adjacent columns
```

Report the optimum honestly. If the best ordering still leaves edges non-adjacent, say so and route those few through channels; do not present a compromise as a clean result.

Completion criterion: the ordering is the scored optimum, and every non-adjacent edge is named.

## 3. Reserve channels

Give each row gap a set of named parallel lanes (`s1, s2, s3…`) and each column gutter a named vertical lane. A detouring edge claims one lane. **Two edges never share a lane** — that is what makes overlap impossible by construction rather than by inspection.

If lanes run out, add one.

Completion criterion: every detouring edge names its lane, and no lane name appears twice.

## 4. Leave every anchor along its normal

An edge anchored on a box's side must travel outward along that side's **normal** for a fixed stub before it may turn. Skip this and a left-anchored wire heading for a horizontal lane turns immediately and runs straight through its own box.

```js
const NORMAL = {T:{x:0,y:-1}, B:{x:0,y:1}, L:{x:-1,y:0}, R:{x:1,y:0}};
const stub = {x: anchor.x + NORMAL[side].x*26, y: anchor.y + NORMAL[side].y*26};
```

Approach the far anchor along *its* normal too, so the final segment is perpendicular to the border it lands on. This is also what makes arrowheads correct: derive each head's angle from the path's real last segment, never from a hand-written polygon.

Then drop waypoints collinear with their neighbours, or a stub landing exactly on its lane leaves a zero-length turn that renders as a kink.

Completion criterion: every arrowhead angle is computed from path data, and no polygon coordinate is typed by hand.

## 5. Gate it

Parse the emitted SVG and assert. The gate is the deliverable as much as the page is:

| Check | Assertion |
|---|---|
| Orthogonality | every straight run is axis-aligned |
| Box penetration | no run crosses any box interior, **including its own endpoints'** |
| Wire overlap | no two runs from different edges are collinear and overlapping |
| Arrow attachment | every arrowhead tip coincides with a path endpoint |
| Label width | measured text width fits the box's inner width |
| Label height | no text block collides with a sibling block or the icon |
| Degenerate runs | no straight run shorter than the corner radius |
| Bounds | all geometry inside the `viewBox` |

Inset box tests by a few px so a wire legitimately *ending* on a border passes while one crossing the interior fails.

Measure text; do not estimate it. Sum per-character advance widths at the target font size against the box's inner width, and check the vertical stack too — a width-only check passes a two-line name sitting on top of its own subtitle.

Completion criterion: the gate prints zero problems.

## 6. Render before claiming done

A green gate proves only what it checks. **Render the page to an image and look at it** — the bugs that survive are precisely the ones outside the gate's reach.

```bash
"/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" --headless \
  --disable-gpu --hide-scrollbars --window-size=1540,1260 \
  --screenshot=render.png preview.html
```

Crop with `sips --cropOffset <y> <x> --cropToHeightWidth <h> <w>` — note the y-then-x argument order — to inspect a corner closely.

When the render shows a defect the gate missed, **add the missing check, then fix the generator.** Fixing only the drawing leaves the blind spot open for the next edit. This is the loop that produces a structured diagram; skipping the check-first half is how the same bug returns.

Completion criterion: the rendered image is inspected, and every defect it revealed has both a new gate check and a generator fix.

## Publishing

Load `artifact-design` for page-level design, and `artifact-diagramming` for the inline-SVG mechanics (`viewBox` sizing, `currentColor` theming, `<figure>`/`<figcaption>`, self-containment).

Keep the diagram **static SVG**. A runtime router that measures live DOM geometry cannot be gated before publish, which is the failure this skill exists to prevent.

Match the page's existing theme handling. Adding dark-mode support to a light-only page is a separate change — offer it, don't fold it in.
