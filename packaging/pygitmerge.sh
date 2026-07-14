#!/bin/bash
# PyGitMerge Launcher Script (installed to /opt/pygitmerge/)
# Symlinked from /usr/bin/pygitmerge

INSTALL_DIR="/opt/pygitmerge"

# Add install dir to Python path so "python -m pygitmerge" finds the module
export PYTHONPATH="$INSTALL_DIR${PYTHONPATH:+:$PYTHONPATH}"

# Use the system Python explicitly. Calling bare "python3" would pick up
# whatever venv the user has active, which usually lacks the system PyQt6
# and other apt-installed dependencies PyGitMerge relies on.
exec /usr/bin/python3 -m pygitmerge "$@"
