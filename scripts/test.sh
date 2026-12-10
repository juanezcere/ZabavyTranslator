#!/usr/bin/env bash
set -euo pipefail

CURRENT_BRANCH="$(git branch --show-current)"
ENVIRONMENT="${ENVIRONMENT:-dev}"

if [[ $# -gt 0 && "$1" != -* ]]; then
  BRANCH="$1"
  shift
else
  BRANCH="${BRANCH:-$CURRENT_BRANCH}"
fi

if [[ -z "$BRANCH" ]]; then
  echo "Error: The current status is 'detached HEAD'. Specify a branch manually."
  exit 1
fi

echo "Testing project in branch '$BRANCH'."

if [[ "$BRANCH" != "$CURRENT_BRANCH" ]]; then
  git fetch origin "$BRANCH"
  git checkout "$BRANCH"
fi

if git ls-remote --exit-code --heads origin "$BRANCH" >/dev/null 2>&1; then
  git pull --ff-only origin "$BRANCH"
else
  echo "Local branch '$BRANCH' not found on origin yet; skipping pull."
fi

echo "Syncing dependencies in environment '$ENVIRONMENT'."

case "$ENVIRONMENT" in
  base)
    uv sync --no-dev
    ;;
  api)
    uv sync --extra api --no-dev
    ;;
  gui)
    uv sync --extra gui --no-dev
    ;;
  dev)
    uv sync --extra api --extra gui --group dev
    ;;
  *)
    echo "Error: Unsupported environment '$ENVIRONMENT'. Use 'base', 'api', 'gui', or 'dev'." >&2
    exit 2
    ;;
esac

echo "Testing on '$BRANCH'..."

uv run --with pip-audit pip-audit --local
uv run ruff format .
uv run ruff check . --fix
uv run mypy src
uv run pytest tests --cov -q
