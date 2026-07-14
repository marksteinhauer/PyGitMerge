#!/bin/bash
#
# Build .deb package for PyGitMerge
#
# Usage: ./packaging/build-deb.sh <version>
# Example: ./packaging/build-deb.sh 1.6.1
#
# Can be run locally or in GitHub Actions.
# Output: build/pygitmerge_<version>-1_all.deb

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# --- Arguments ---
if [ -z "$1" ]; then
    echo -e "${RED}Error: No version specified${NC}"
    echo "Usage: $0 <version>"
    echo "Example: $0 1.6.1"
    exit 1
fi

VERSION="${1#v}"  # Strip 'v' prefix if present
if ! [[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo -e "${RED}Error: Invalid version format '$1'. Expected x.y.z${NC}"
    exit 1
fi

# --- Paths ---
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
BUILD_DIR="$REPO_ROOT/build"
PKG_NAME="pygitmerge"
PKG_DIR="$BUILD_DIR/${PKG_NAME}_${VERSION}-1_all"
DEB_FILE="$BUILD_DIR/${PKG_NAME}_${VERSION}-1_all.deb"

echo -e "${GREEN}=== Building PyGitMerge .deb package v${VERSION} ===${NC}"
echo ""

# --- Clean previous build ---
rm -rf "$PKG_DIR" "$DEB_FILE"
mkdir -p "$PKG_DIR"

# --- DEBIAN control files ---
echo -e "${YELLOW}[1/6] Creating DEBIAN control files...${NC}"
mkdir -p "$PKG_DIR/DEBIAN"

INSTALLED_SIZE=$(du -sk "$REPO_ROOT/pygitmerge" | cut -f1)

cat > "$PKG_DIR/DEBIAN/control" << EOF
Package: pygitmerge
Version: ${VERSION}-1
Section: vcs
Priority: optional
Architecture: all
Installed-Size: ${INSTALLED_SIZE}
Maintainer: Andreas Freyer <andreasfreyer@users.noreply.github.com>
Homepage: https://github.com/andreasfreyer/GITclient
Depends: python3 (>= 3.10), python3-pygit2, python3-pyqt6, python3-pyqt6.qsci, python3-pyqtgraph, python3-diff-match-patch, python3-yaml, python3-pydantic, python3-dateutil, python3-click, python3-markdown, python3-pygments, python3-keyring, git
Description: Professional Git client with advanced 3-way merge editor
 PyGitMerge is a professional Git client built with PyQt6, featuring
 a powerful 3-way merge editor with WinMerge-style synchronized line
 numbers using phantom lines.
 .
 Key features:
  - Visual 3-way merge editor with synchronized phantom lines
  - Interactive visual rebase with drag-and-drop commit reordering
  - Branch management with checkout, merge, and rebase operations
  - File-level stash operations for selective changes
  - Conflict resolution with inline editing
  - Five themes: System, Light, Warm Light, Dark, Midnight
  - Syntax highlighting for 100+ languages
  - Built-in help system for Git beginners
EOF

# Copy maintainer scripts
cp "$SCRIPT_DIR/scripts/postinst.sh" "$PKG_DIR/DEBIAN/postinst"
cp "$SCRIPT_DIR/scripts/prerm.sh" "$PKG_DIR/DEBIAN/prerm"
cp "$SCRIPT_DIR/scripts/postrm.sh" "$PKG_DIR/DEBIAN/postrm"
chmod 755 "$PKG_DIR/DEBIAN/postinst" "$PKG_DIR/DEBIAN/prerm" "$PKG_DIR/DEBIAN/postrm"

echo -e "${GREEN}  Done${NC}"

# --- Application files → /opt/pygitmerge/ ---
echo -e "${YELLOW}[2/6] Copying application files...${NC}"
OPT_DIR="$PKG_DIR/opt/pygitmerge"
mkdir -p "$OPT_DIR"

# App code (exclude __pycache__, .pyc)
rsync -a --exclude='__pycache__' --exclude='*.pyc' --exclude='*.pyo' \
    "$REPO_ROOT/pygitmerge/" "$OPT_DIR/pygitmerge/"

# Create version file
echo "$VERSION" > "$OPT_DIR/pygitmerge/_version.txt"

# Assets
rsync -a "$REPO_ROOT/assets/" "$OPT_DIR/assets/"

# User documentation
mkdir -p "$OPT_DIR/docs"
if [ -d "$REPO_ROOT/docs/user" ]; then
    rsync -a "$REPO_ROOT/docs/user/" "$OPT_DIR/docs/user/"
fi

# Launcher script
cp "$SCRIPT_DIR/pygitmerge.sh" "$OPT_DIR/pygitmerge.sh"
chmod 755 "$OPT_DIR/pygitmerge.sh"

echo -e "${GREEN}  Done${NC}"

# --- Symlink /usr/bin/pygitmerge ---
echo -e "${YELLOW}[3/6] Creating launcher symlink...${NC}"
mkdir -p "$PKG_DIR/usr/bin"
ln -sf /opt/pygitmerge/pygitmerge.sh "$PKG_DIR/usr/bin/pygitmerge"
echo -e "${GREEN}  Done${NC}"

# --- Desktop entry ---
echo -e "${YELLOW}[4/6] Installing desktop entry and icons...${NC}"
mkdir -p "$PKG_DIR/usr/share/applications"
cp "$SCRIPT_DIR/pygitmerge.desktop" "$PKG_DIR/usr/share/applications/"

# Icons
ICON_DIR="$PKG_DIR/usr/share/icons/hicolor"
mkdir -p "$ICON_DIR/scalable/apps"
cp "$REPO_ROOT/assets/icon.svg" "$ICON_DIR/scalable/apps/pygitmerge.svg"

for size in 48 128 256; do
    mkdir -p "$ICON_DIR/${size}x${size}/apps"
    if [ -f "$REPO_ROOT/assets/icon_${size}.png" ]; then
        cp "$REPO_ROOT/assets/icon_${size}.png" "$ICON_DIR/${size}x${size}/apps/pygitmerge.png"
    fi
done

# AppStream metadata
mkdir -p "$PKG_DIR/usr/share/metainfo"
cp "$SCRIPT_DIR/io.github.andreasfreyer.pygitmerge.metainfo.xml" \
    "$PKG_DIR/usr/share/metainfo/"

echo -e "${GREEN}  Done${NC}"

# --- Build .deb ---
echo -e "${YELLOW}[5/6] Building .deb package...${NC}"
dpkg-deb --build --root-owner-group "$PKG_DIR" "$DEB_FILE"
echo -e "${GREEN}  Done${NC}"

# --- Summary ---
echo -e "${YELLOW}[6/6] Package info...${NC}"
DEB_SIZE=$(du -h "$DEB_FILE" | cut -f1)
echo ""
echo -e "${GREEN}=== Build complete ===${NC}"
echo "  Package: $DEB_FILE"
echo "  Size:    $DEB_SIZE"
echo ""
echo "Install with:"
echo "  sudo dpkg -i $DEB_FILE"
echo "  sudo apt install -f    # installs dependencies"
echo ""
echo "Or in one step:"
echo "  sudo apt install ./$DEB_FILE"
