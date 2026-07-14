#!/bin/bash
#
# Release script for PyGitMerge
# Creates a new version tag, generates delta package, commits and pushes
#
# Usage: ./scripts/release.sh <new-version>
# Example: ./scripts/release.sh 1.4.11 or ./scripts/release.sh v1.4.11
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check arguments
if [ -z "$1" ]; then
    echo -e "${RED}Error: No version specified${NC}"
    echo "Usage: $0 <new-version>"
    echo "Example: $0 1.4.11 or $0 v1.4.11"
    exit 1
fi

# Strip 'v' prefix if provided, then always add it back
NEW_VERSION="${1#v}"
NEW_TAG="v$NEW_VERSION"

# Validate version format (x.y.z)
if ! [[ "$NEW_VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo -e "${RED}Error: Invalid version format '$1'${NC}"
    echo "Expected format: x.y.z or vx.y.z (e.g., 1.4.11 or v1.4.11)"
    exit 1
fi

# Change to git repo root (allows running from any subdirectory)
REPO_ROOT=$(git rev-parse --show-toplevel 2>/dev/null)
if [ -z "$REPO_ROOT" ]; then
    echo -e "${RED}Error: Not in a git repository${NC}"
    exit 1
fi
cd "$REPO_ROOT"
echo "Working in: $REPO_ROOT"

# Check for uncommitted changes
if ! git diff-index --quiet HEAD --; then
    echo -e "${RED}Error: You have uncommitted changes${NC}"
    echo "Please commit or stash your changes before creating a release."
    exit 1
fi

# Check if tag already exists
if git rev-parse "$NEW_TAG" >/dev/null 2>&1; then
    echo -e "${RED}Error: Tag $NEW_TAG already exists${NC}"
    exit 1
fi

# Find previous version tag
PREV_TAG=$(git describe --tags --abbrev=0 2>/dev/null || echo "")
if [ -z "$PREV_TAG" ]; then
    echo -e "${RED}Error: No previous tag found${NC}"
    exit 1
fi

PREV_VERSION="${PREV_TAG#v}"

echo -e "${GREEN}=== PyGitMerge Release Script ===${NC}"
echo ""
echo "Previous version: $PREV_TAG"
echo "New version:      $NEW_TAG"
echo ""

# Confirm
read -p "Continue? [y/N] " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Aborted."
    exit 0
fi

# Step 1: Create tag
echo ""
echo -e "${YELLOW}[1/6] Creating tag $NEW_TAG...${NC}"
git tag "$NEW_TAG"
echo -e "${GREEN}✓ Tag created${NC}"

# Step 2: Create temp directory and extract versions
echo ""
echo -e "${YELLOW}[2/6] Extracting version archives...${NC}"
WORK_DIR=$(mktemp -d)
trap "rm -rf $WORK_DIR" EXIT

git archive --format=zip --prefix="$PREV_TAG/" "$PREV_TAG" -o "$WORK_DIR/$PREV_TAG.zip"
git archive --format=zip --prefix="$NEW_TAG/" "$NEW_TAG" -o "$WORK_DIR/$NEW_TAG.zip"

cd "$WORK_DIR"
unzip -q "$PREV_TAG.zip"
unzip -q "$NEW_TAG.zip"
cd - > /dev/null

echo -e "${GREEN}✓ Archives extracted${NC}"

# Step 3: Create delta
echo ""
echo -e "${YELLOW}[3/6] Creating delta package...${NC}"
mkdir -p deltas

DELTA_FILE="deltas/PyGitMerge-delta-$PREV_VERSION-to-$NEW_VERSION.zip"

python3 scripts/create_delta.py \
    "$WORK_DIR/$PREV_TAG" \
    "$WORK_DIR/$NEW_TAG" \
    "$DELTA_FILE" \
    --from-version "$PREV_VERSION" \
    --to-version "$NEW_VERSION"

if [ -f "$DELTA_FILE" ]; then
    echo -e "${GREEN}✓ Delta package created: $DELTA_FILE${NC}"
else
    echo -e "${YELLOW}⚠ No delta package created (no Windows build changes between versions)${NC}"
    DELTA_FILE=""
fi

# Step 4: Commit delta (skip if no delta was created)
echo ""
echo -e "${YELLOW}[4/6] Committing delta package...${NC}"
if [ -n "$DELTA_FILE" ]; then
    git add "$DELTA_FILE"
    git commit -m "Add delta package $PREV_TAG → $NEW_TAG"
    echo -e "${GREEN}✓ Delta committed${NC}"
else
    echo -e "${YELLOW}⚠ Skipped (no delta to commit)${NC}"
fi

# Step 5: Push
echo ""
echo -e "${YELLOW}[5/6] Pushing to remote...${NC}"
git push origin main --tags

echo -e "${GREEN}✓ Pushed to remote${NC}"

# Step 6: Upload delta to GitHub release
echo ""
echo -e "${YELLOW}[6/6] Uploading delta to GitHub release...${NC}"

if [ -z "$DELTA_FILE" ]; then
    echo -e "${YELLOW}⚠ Skipped (no delta to upload)${NC}"
else
    # Wait for GitHub Actions to create the release
    echo "Waiting for GitHub Actions to create release..."
    MAX_WAIT=120
    WAITED=0
    while [ $WAITED -lt $MAX_WAIT ]; do
        if gh release view "$NEW_TAG" >/dev/null 2>&1; then
            echo -e "${GREEN}✓ Release found${NC}"
            break
        fi
        sleep 5
        WAITED=$((WAITED + 5))
        echo "  Still waiting... (${WAITED}s)"
    done

    if [ $WAITED -ge $MAX_WAIT ]; then
        echo -e "${YELLOW}Warning: Release not found after ${MAX_WAIT}s${NC}"
        echo "You can manually upload the delta with:"
        echo "  gh release upload $NEW_TAG $DELTA_FILE"
    else
        # Upload delta as release asset
        gh release upload "$NEW_TAG" "$DELTA_FILE" --clobber
        echo -e "${GREEN}✓ Delta uploaded to release${NC}"
    fi
fi

# Done
echo ""
echo -e "${GREEN}=== Release $NEW_TAG complete! ===${NC}"
echo ""
if [ -n "$DELTA_FILE" ]; then
    echo "Delta package: $DELTA_FILE"
fi
echo "GitHub: https://github.com/andreasfreyer/GITclient/releases/tag/$NEW_TAG"
