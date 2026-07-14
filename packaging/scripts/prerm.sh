#!/bin/bash
# Pre-removal script for PyGitMerge
# Removes the virtual environment before package files are deleted.
set -e

case "$1" in
    remove|upgrade|deconfigure)
        # Remove virtual environment
        if [ -d /opt/pygitmerge/venv ]; then
            echo "PyGitMerge: Removing virtual environment..."
            rm -rf /opt/pygitmerge/venv
        fi
        ;;
esac

exit 0
