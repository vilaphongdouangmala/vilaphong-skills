# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Concise Prose

**In any prose under a repository (comments, docstrings, docs, commit messages), get to the point.**

- Write the minimum that earns its place. Prefer fewer, higher-signal sentences.
- Code is the source of truth; a comment is a conveyor for what the code cannot carry: the *why* (intent, non-obvious constraints).
- Don't narrate obvious code, restate the function name, or leave "step 1 / step 2" tour-guide comments.
- No decorative banners, changelog notes, or "this function does X" preambles that duplicate the signature.
- Match the surrounding comment density. If a file is sparse, stay sparse.

The test: Would removing this sentence lose real information a reader can't get from the code?

## 5. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## 6. Diagram the Code Path

**Prefer visual explanations over lengthy textual descriptions when illustrating relationships between components.** 

- Use monospaced ASCII diagrams inside fenced code blocks to preserve alignment.
- Keep diagrams simple, short texts, readable, and logically structured.
- Organize diagrams according to their purpose:
   - Top-down: Request flows, processing pipelines, architecture.
   - Left-to-right: Sequential operations, transformations.
   - Hierarchical: Component trees, dependencies, ownership.
   - Bidirectional: Communication between services.
- Represent:
   - Components using descriptive labels.
   - Connections using lines (`|`, `-`, `+`).
   - Direction using arrows (`v`, `^`, `>`, `<`).
   - Branches using clearly aligned connectors.


## 7. Integration Specifics
### GitLab: use `glab`, not the MCP server

All GitLab work goes through `glab` (authenticated to your host, check with `glab auth status`); it holds its own credentials.

- **Set a default host** with `glab config set --global host <your-gitlab-host>`, so bare commands and `-R group/project` work anywhere. `401 Unauthorized` / `Unauthenticated.` means the default reset to gitlab.com: check `glab config get host`, or prefix `GITLAB_HOST=<your-gitlab-host>` for one command.
- **JSON flag differs per subcommand**: `issue list` uses `-O json`; `issue view`, `mr view`, `label list` use `-F json` (`-F` = `--output-format` there).
- **Endpoints with no subcommand** (discussions, related MRs, work items, raw files, tags, uploads): use `glab api` with the project path URL-encoded (`group%2Fproject`); with `-R` it stays literal.
- **Multi-line bodies**: write to a file and pass `-f "body=$(cat <file>)"` (`-f` raw string, not `-F` type conversion). Inlined markdown gets mangled.
- **Description and note writes overwrite wholesale**: read current content first.
- **Assign MRs to me by default**: pass `--assignee @me` to `glab mr create` unless told otherwise.
- **Download an attachment** via the API: `glab api "projects/<ID>/uploads/<HASH>/<FILENAME>" > <out>`. The web URL (`/<namespace>/<project>/uploads/...`) needs session cookies and fails. In `/-/project/<ID>/uploads/...` URLs the ID is already there; `glab api "projects/<ID>"` gives the path.
- **Upload an attachment**: `glab` can't (multipart; `-f "file=@path"` sends the path as a string, `{"error":"file is invalid"}`). Use `curl --form "file=@<path>"` with the token from `glab`'s config (`~/Library/Application Support/glab-cli/config.yml`, under `hosts.<your-gitlab-host>.token`). Uploads are permanent (no delete API).

### Git

- Name branches after the implemented change (e.g. no `claude/` prefix).
- **Write every new MR/PR body with the `mattpocock-skills:pr` skill**, then pass it to `glab mr create` or `gh pr create`.

## 8. Explain in ASD-STE100

**Write every explanation to me in ASD-STE100 Simplified Technical English.**

Applies to chat replies: explanations, summaries, plans, status reports, and questions.

- One topic per sentence. Procedural sentences: max 20 words. Descriptive sentences: max 25 words.
- Active voice. Imperative mood for instructions ("Run the tests.").
- Approved words with their one approved meaning; one term per concept, used consistently.
- Technical names and technical verbs stay as is: code identifiers, commands, file paths, product names, error text.
- Paragraphs: max 6 sentences. Put sequential steps in a numbered list, one action per step.
- Cite an issue, MR or PR number with its name: "!123 (retry failed payments)". Shorten a long name.

## 9. LLM wiki

Some projects keep an LLM wiki in the main checkout at `.scratch/wiki/` (own git repo). Resolve it from worktrees too: `"$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")/.scratch/wiki"`.

- If `SCHEMA.md` exists there, read `index.md` before you start non-trivial work, then only the pages that apply. `pages/lessons/` holds traps and measured facts.
- Pages are written by the scribe and advisor agents, by the rules in `SCHEMA.md`. Outside `/orchestrate`, when an answer is worth keeping (research, a measurement, a comparison, a trap), offer in one line to save it. On a yes, write it to `raw/<date>-<topic>.md` and have the scribe ingest it.
- The repo is the source of truth for code and ADRs. If a wiki page conflicts with the code, trust the code and say so.
- Auto-memory keeps preferences and feedback. Project knowledge goes to the wiki.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
