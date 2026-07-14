#!/bin/bash
# Post-installation script for PyGitMerge
# All Python dependencies are pulled in via apt Depends, so this script
# only needs to refresh icon and desktop caches.
set -e

case "$1" in
    configure|upgrade)
        # Drop a stale venv left over from older PyGitMerge versions
        # that pip-installed QScintilla into /opt/pygitmerge/venv/.
        # Such venvs break across Python minor-version upgrades.
        if [ -d /opt/pygitmerge/venv ]; then
            rm -rf /opt/pygitmerge/venv
        fi

        if command -v gtk-update-icon-cache >/dev/null 2>&1; then
            gtk-update-icon-cache -f -t /usr/share/icons/hicolor/ 2>/dev/null || true
        fi

        if command -v update-desktop-database >/dev/null 2>&1; then
            update-desktop-database /usr/share/applications/ 2>/dev/null || true
        fi

        echo "PyGitMerge: Installation complete. Run 'pygitmerge' to start."
        ;;
esac

exit 0
