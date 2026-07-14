#!/bin/bash
# Post-removal script for PyGitMerge
# Cleans up remaining files on purge and refreshes caches.
set -e

case "$1" in
    purge)
        # Remove installation directory completely
        if [ -d /opt/pygitmerge ]; then
            rm -rf /opt/pygitmerge
        fi
        ;;
esac

# Update caches after removal
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t /usr/share/icons/hicolor/ 2>/dev/null || true
fi

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database /usr/share/applications/ 2>/dev/null || true
fi

exit 0
