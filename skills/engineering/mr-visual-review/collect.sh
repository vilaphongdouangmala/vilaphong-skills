#!/usr/bin/env bash
# Every number the page shows comes from here, so the page never carries a guess.
# Usage: collect.sh <base-rev> <head-rev> [path-filter ...]
#   base-rev: the merge-base with the target branch (git merge-base origin/main <head>)
#   path-filter: limit to these paths (e.g. apps/backend); default is the whole repo
# Run with bash: zsh reads "$REV:apps/..." as the :a history modifier and mangles it.
set -euo pipefail
BASE=$1; HEAD=$2; shift 2
PATHS=("$@"); [ ${#PATHS[@]} -eq 0 ] && PATHS=(.)

echo "## counts (status letter, files)"
git diff --name-status -M "$BASE" "$HEAD" -- "${PATHS[@]}" | cut -c1 | sort | uniq -c

echo; echo "## code lines (.ts .js .py .go .java .kt .rb)"
git diff --numstat -M "$BASE" "$HEAD" -- "${PATHS[@]}" \
  | awk '$NF ~ /\.(ts|js|py|go|java|kt|rb)$/ {a+=$1; d+=$2; n++} END {printf "%d files, +%d -%d\n", n, a, d}'

echo; echo "## renames (old -> new)"
git diff --name-status -M "$BASE" "$HEAD" -- "${PATHS[@]}" | awk '$1 ~ /^R/ {print $2" -> "$3}'

echo; echo "## added"
git diff --name-status -M "$BASE" "$HEAD" -- "${PATHS[@]}" | awk '$1=="A" {print $2}'

echo; echo "## deleted"
git diff --name-status -M "$BASE" "$HEAD" -- "${PATHS[@]}" | awk '$1=="D" {print $2}'

echo; echo "## docs: lines before, after, path (.md, renames followed)"
git diff --name-status -M "$BASE" "$HEAD" -- "${PATHS[@]}" | awk '{print $NF" "$2}' | while read -r new old; do
  case "$new" in *.md) ;; *) continue ;; esac
  b=$( (git show "${BASE}:${old}" 2>/dev/null || true) | wc -l | tr -d ' ')
  a=$( (git show "${HEAD}:${new}" 2>/dev/null || true) | wc -l | tr -d ' ')
  echo "$b $a $new"
done
git diff --numstat -M "$BASE" "$HEAD" -- "${PATHS[@]}" \
  | awk '$NF ~ /\.md}?$/ {a+=$1; d+=$2} END {printf "docs total: +%d -%d (net %d)\n", a, d, a-d}'

echo; echo "## folders whose direct children changed: before / after (files, subdirs)"
git diff --name-status -M "$BASE" "$HEAD" -- "${PATHS[@]}" \
  | awk '{for (i=2;i<=NF;i++) print $i}' | xargs -n1 dirname | sort -u | while read -r dir; do
  for rev in "$BASE" "$HEAD"; do
    t=$(git ls-tree "${rev}:${dir}" 2>/dev/null || true)
    f=$(printf '%s\n' "$t" | awk '$2=="blob"' | grep -c . || true)
    s=$(printf '%s\n' "$t" | awk '$2=="tree"' | grep -c . || true)
    printf '%s=%sf/%sd ' "$([ "$rev" = "$BASE" ] && echo before || echo after)" "$f" "$s"
  done
  echo "$dir"
done
