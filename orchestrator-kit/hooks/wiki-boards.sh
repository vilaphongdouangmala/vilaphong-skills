#!/bin/sh
# SessionStart (compact|resume): point an orchestrating session back at its board.
# Lists boards rather than injecting one, since parallel sessions each own a board.
common=$(git -C "$CLAUDE_PROJECT_DIR" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
dir="$(dirname "$common")/.scratch/wiki"
[ -d "$dir/now" ] || exit 0
open=$(grep -l '^status: \(active\|blocked\)' "$dir"/now/*.md 2>/dev/null)
[ -n "$open" ] || exit 0
echo "LLM wiki has open boards. If you were orchestrating, re-read your board and $dir/index.md before continuing:"
for f in $open; do
  printf -- '- %s: %s\n' "$f" "$(sed -n 's/^title: //p' "$f" | head -1)"
done
