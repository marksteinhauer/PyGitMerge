#!/bin/bash
# PyGitMerge Starter Script
# Funktioniert mit oder ohne "source setEnv.sh"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Nutze immer venv-Python (funktioniert auch wenn venv aktiviert ist)
exec .venv/bin/python -m pygitmerge "$@"
