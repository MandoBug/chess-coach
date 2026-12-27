#!/usr/bin/env bash
# Works out if this pull request needs a new image, and which number it gets.
set -euo pipefail

version() { grep newTag | cut -d '"' -f 2; }

old=$(git show origin/main:kustomization.yaml 2>/dev/null | version || true)
new=$(version < kustomization.yaml)

if [ "$new" != "$old" ]; then
  echo "number=$new"
elif ! git diff --quiet origin/main -- ':(glob)*.py' pyproject.toml uv.lock Dockerfile web; then
  echo "The code changed, so raise newTag in kustomization.yaml." >&2
  exit 1
fi
