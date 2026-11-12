---
name: mr-visual-review
description: Build a cat-themed visual review page (Artifact) of a large MR before merge, with before/after file trees, plain-language changes, a docs line diff and merge notes.
disable-model-invocation: true
---

# MR visual review

One page an engineer skims before approving a big MR: where files moved, what each part changed and why, how much the docs shrank, and what to know before merging. Every number on the page comes from `collect.sh`; every claim about behaviour was read in the code. Worked example: [example-backend-litter-reorg.html](example-backend-litter-reorg.html) (umbrella MR !800): copy its cat, coat tokens and `COATS` script.

## Steps

1. **Pin the change.** Resolve the MR to its target and head (`glab mr view <iid> -F json` or `gh pr view`). `BASE=$(git merge-base origin/<target> <head>)`. For an umbrella or stack, list each child MR (number, title, what it owns). Done when you hold two SHAs and the child MR list.

2. **Collect.** `bash ~/.claude/skills/mr-visual-review/collect.sh $BASE <head> <app path...>` into the scratchpad. It prints counts, code lines, renames, adds, deletes, docs lines before and after, and per-folder file and subfolder counts. Done when the output is saved; the page shows no number that is missing from it.

3. **Read for meaning.** For each child MR (or each group of related changes in a single MR), read its diff and description and write 3 to 5 plain bullets: what moved, what was deleted or inlined and why, what new seam exists. Name real symbols and files. Trace every behaviour or side-effect claim to code before keeping it; soften or drop any you could not trace. Done when each bullet names a symbol or file you read.

4. **Dress the cat.** The page is cat-themed for the reader's comfort: the example's hero cat, footer paws and one warm sign-off line, all coloured by `--coat` / `--coat-soft`. The coat is random per page load from the example's `COATS` list (light and dark pairs, each at least 4.5:1 as text); a new coat joins that list only after passing the same check. Everything that carries information (headings, ledes, card titles, tiles, trees, merge notes) is written plain and precise. A theme the user names replaces the cat. Done when a reader who skips every cat element loses no fact.

5. **Build the page.** Call Artifact `quickstart` (intent `other`) first and follow its page contract. Sections, in order:
   - **Hero**: MR number, child MRs, one sentence on what changed and the behaviour promise (for example "no behaviour change" only if tests back it).
   - **Headcount**: tiles from `collect.sh` (moved, added, deleted, net doc lines, tests, behaviour changes).
   - **Before / after**: one tab per folder that changed shape. Compress repeated files (`tax-*.ts ×7`); red for the old place, green for the new. Tree counts match `collect.sh`.
   - **Changes**: one card per child MR, the bullets from step 3. Add a small diagram where a new ownership rule or flow is the point.
   - **Docs**: before/after bars per changed doc, all drawn to one scale (longest file = 100%); a deleted doc reads "deleted". Doc-only changes are shown this way, not explained.
   - **Agent docs**: if `CLAUDE.md` / `AGENTS.md` gained sections (conventions, gotchas), name them and show their rules.
   - **Before you merge**: side effects (ledger, fingerprints, migrations, env), revert history, and what was not tested.
   Done when every section is filled from steps 2 and 3.

6. **Publish and report.** Publish with a one-sentence `description`. Tell the user the link, that it is private until shared, and any claim you softened or left out.

## Gotchas

- **zsh mangles `$REV:apps/...`** (`:a` is a history modifier). Run git through bash, or write `"${REV}:path"`.
- **Path greps give prefix false positives**: `src/billing` matches `src/billing-export`. Bound the match (`(?![\w-])`) before calling a reference stale.
- **Umbrella after a revert**: when a branch re-applies reverted work, diff from the merge-base, and check that `git diff` between the branch and "target + children" (rebuilt with `git merge-tree --merge-base`) is empty before the page claims the umbrella is exactly its children.
