#!/bin/bash
#
# Build .rpm package for PyGitMerge
#
# Usage: ./packaging/build-rpm.sh <version>
# Example: ./packaging/build-rpm.sh 1.6.1
#
# Requires: rpm-build (dnf install rpm-build)
# Output: build/pygitmerge-<version>-1.<dist>.noarch.rpm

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

VERSION="${1#v}"
if ! [[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo -e "${RED}Error: Invalid version format '$1'. Expected x.y.z${NC}"
    exit 1
fi

# --- Paths ---
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
BUILD_DIR="$REPO_ROOT/build"
RPM_BUILD="$BUILD_DIR/rpmbuild"

echo -e "${GREEN}=== Building PyGitMerge .rpm package v${VERSION} ===${NC}"
echo ""

# Check for rpmbuild
if ! command -v rpmbuild >/dev/null 2>&1; then
    echo -e "${RED}Error: rpmbuild not found. Install with: dnf install rpm-build${NC}"
    exit 1
fi

# --- Clean and prepare ---
echo -e "${YELLOW}[1/4] Preparing build tree...${NC}"
rm -rf "$RPM_BUILD"
mkdir -p "$RPM_BUILD"/{BUILD,RPMS,SOURCES,SPECS,SRPMS,BUILDROOT}

# Create source tarball
TARBALL="$RPM_BUILD/SOURCES/pygitmerge-${VERSION}.tar.gz"
tar czf "$TARBALL" \
    --transform="s,^,pygitmerge-${VERSION}/," \
    --exclude='__pycache__' --exclude='*.pyc' --exclude='*.pyo' \
    --exclude='.venv' --exclude='build' --exclude='.git' \
    --exclude='tests' --exclude='htmlcov' \
    -C "$REPO_ROOT" \
    pygitmerge/ assets/ docs/user/ packaging/
echo -e "${GREEN}  Done${NC}"

# --- Build RPM ---
echo -e "${YELLOW}[2/4] Building RPM...${NC}"
rpmbuild -bb \
    --define "_topdir $RPM_BUILD" \
    --define "_version $VERSION" \
    --buildroot "$RPM_BUILD/BUILDROOT" \
    "$SCRIPT_DIR/pygitmerge.spec"
echo -e "${GREEN}  Done${NC}"

# --- Copy result ---
echo -e "${YELLOW}[3/4] Collecting output...${NC}"
RPM_FILE=$(find "$RPM_BUILD/RPMS" -name "*.rpm" -type f | head -1)
if [ -z "$RPM_FILE" ]; then
    echo -e "${RED}Error: No .rpm file found after build${NC}"
    exit 1
fi
cp "$RPM_FILE" "$BUILD_DIR/"
FINAL_RPM="$BUILD_DIR/$(basename "$RPM_FILE")"
echo -e "${GREEN}  Done${NC}"

# --- Summary ---
echo -e "${YELLOW}[4/4] Package info...${NC}"
RPM_SIZE=$(du -h "$FINAL_RPM" | cut -f1)
echo ""
echo -e "${GREEN}=== Build complete ===${NC}"
echo "  Package: $FINAL_RPM"
echo "  Size:    $RPM_SIZE"
echo ""
echo "Install with:"
echo "  sudo dnf install $FINAL_RPM"
