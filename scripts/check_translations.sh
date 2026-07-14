#!/bin/bash
# =============================================================================
# Translation Checks - Compile, Validate, and Sync
# =============================================================================
#
# Runs all translation-related checks:
#   1. Compiles .ts files to .qm (Qt translations)
#   2. Checks for obsolete/missing strings (sync check)
#   3. Validates i18n completeness
#
# Usage:
#   ./scripts/check_translations.sh           # Full check (with sync prompt)
#   ./scripts/check_translations.sh --quick   # Quick validation only
#   ./scripts/check_translations.sh --compile # Compile only
#   ./scripts/check_translations.sh --sync    # Run sync check only
#
# =============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Find lrelease
find_lrelease() {
    if command -v lrelease &> /dev/null; then
        echo "lrelease"
    elif command -v lrelease-qt6 &> /dev/null; then
        echo "lrelease-qt6"
    elif [ -x /usr/lib/qt6/bin/lrelease ]; then
        echo "/usr/lib/qt6/bin/lrelease"
    else
        echo ""
    fi
}

# Compile translations
compile_translations() {
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Compiling Qt Translations (.ts → .qm)${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

    LRELEASE=$(find_lrelease)

    if [ -z "$LRELEASE" ]; then
        echo -e "${RED}Error: lrelease not found${NC}"
        echo "Install Qt6 linguist tools:"
        echo "  sudo apt install qt6-l10n-tools"
        return 1
    fi

    echo -e "Using: ${GREEN}$LRELEASE${NC}"
    echo ""

    for ts_file in pygitmerge/translations/*.ts; do
        if [ -f "$ts_file" ]; then
            echo -n "  Compiling $(basename "$ts_file")... "
            "$LRELEASE" "$ts_file" 2>&1 | grep -E "(Generated|Updating)" || true
        fi
    done

    echo ""
    echo -e "${GREEN}✓ Compilation complete${NC}"
}

# Check for obsolete/missing strings and offer to sync
check_and_sync() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Checking for Obsolete/Missing Strings${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    if [ ! -f "scripts/sync_translations.py" ]; then
        echo -e "${YELLOW}Warning: sync_translations.py not found${NC}"
        return 0
    fi

    # Capture sync output
    sync_output=$(python3 scripts/sync_translations.py --dry-run 2>&1)

    # Extract totals
    total_obsolete=0
    total_missing=0

    while IFS= read -r line; do
        if [[ "$line" =~ Obsolete\ \(removed\):\ +([0-9]+) ]]; then
            total_obsolete=$((total_obsolete + BASH_REMATCH[1]))
        fi
        if [[ "$line" =~ Missing\ in\ \.ts:\ +([0-9]+) ]]; then
            total_missing=$((total_missing + BASH_REMATCH[1]))
        fi
    done <<< "$sync_output"

    # Case 1: Everything in sync
    if [ "$total_obsolete" -eq 0 ] && [ "$total_missing" -eq 0 ]; then
        echo -e "${GREEN}✓ All .ts files are in sync with source code${NC}"
        return 0
    fi

    # Case 2: Only missing entries (nothing to clean up)
    if [ "$total_obsolete" -eq 0 ] && [ "$total_missing" -gt 0 ]; then
        echo -e "${GREEN}✓ No obsolete entries found${NC}"
        echo ""
        echo -e "${BLUE}ℹ $total_missing strings in source code are not yet in .ts files${NC}"
        echo "  These need to be added manually to the .ts files and translated."
        echo "  Run: python3 scripts/sync_translations.py --verbose"
        echo "  to see which strings are missing."
        return 0
    fi

    # Case 3: Obsolete entries exist (cleanup needed)
    echo -e "${YELLOW}Issues found:${NC}"
    echo -e "  ${YELLOW}⚠ $total_obsolete obsolete entries${NC} (strings no longer in source code)"
    if [ "$total_missing" -gt 0 ]; then
        echo -e "  ${BLUE}ℹ $total_missing missing entries${NC} (strings in source but not in .ts files)"
    fi
    echo ""

    # Ask user if they want to clean up obsolete entries
    echo -e "${YELLOW}Do you want to remove the $total_obsolete obsolete entries?${NC}"
    echo ""
    read -p "Remove obsolete entries? [y/N] " -n 1 -r
    echo ""

    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo ""
        echo -e "${BLUE}Running sync...${NC}"
        python3 scripts/sync_translations.py --apply

        # Remove backup files
        rm -f pygitmerge/translations/*.bak

        echo ""
        echo -e "${GREEN}✓ Removed $total_obsolete obsolete entries${NC}"

        # Recompile after sync
        echo ""
        compile_translations
    else
        echo ""
        echo -e "${YELLOW}Skipped. Run './scripts/check_translations.sh --sync' later to clean up.${NC}"
    fi
}

# Validate translations
validate_translations() {
    local quick_flag="$1"

    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Validating i18n Completeness${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    if [ -f "scripts/validate_i18n.py" ]; then
        if [ "$quick_flag" = "--quick" ]; then
            python3 scripts/validate_i18n.py --quick
        else
            python3 scripts/validate_i18n.py
        fi
    else
        echo -e "${YELLOW}Warning: validate_i18n.py not found${NC}"
        return 1
    fi
}

# Show translation statistics
show_stats() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Translation Statistics${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    # Source code statistics
    tr_calls=$(grep -rh -E "\.tr\(" pygitmerge/ --include="*.py" 2>/dev/null | grep -v "def tr\b" | grep -v "__pycache__" | wc -l)
    unique_strings=$(python3 -c "
import ast
from pathlib import Path
strings = set()
for f in Path('pygitmerge').rglob('*.py'):
    if '__pycache__' in str(f): continue
    try:
        tree = ast.parse(f.read_text(), filename=str(f))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call): continue
            if not isinstance(node.func, ast.Attribute): continue
            if node.func.attr != 'tr' or not node.args: continue
            arg = node.args[0]
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                strings.add(arg.value)
    except: pass
print(len(strings))
" 2>/dev/null) || unique_strings="?"

    echo -e "  ${GREEN}Source Code (English):${NC}"
    printf "    tr() calls:      %5d  (how often tr() appears)\n" "$tr_calls"
    printf "    Unique strings:  %5s  (distinct English texts)\n" "$unique_strings"
    echo ""

    echo -e "  ${GREEN}Translation Files:${NC}"
    for ts_file in pygitmerge/translations/*.ts; do
        if [ -f "$ts_file" ]; then
            lang=$(basename "$ts_file" .ts | sed 's/pygitmerge_//')
            total=$(grep -c '<message>' "$ts_file" 2>/dev/null) || total=0
            finished=$(grep -c '<translation>' "$ts_file" 2>/dev/null) || finished=0
            unfinished=$(grep -c 'type="unfinished"' "$ts_file" 2>/dev/null) || unfinished=0

            printf "    %-3s: %4d entries, %4d translated, %4d unfinished\n" \
                "$lang" "$total" "$((finished - unfinished))" "$unfinished"
        fi
    done
    echo ""
    echo -e "  ${BLUE}Note:${NC} .ts entries > unique strings because same text can appear"
    echo "        in multiple classes (each class = separate context)"
    echo ""
}

# Main
main() {
    echo ""
    echo -e "${GREEN}╔══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║         PyGitMerge Translation Checker                   ║${NC}"
    echo -e "${GREEN}╚══════════════════════════════════════════════════════════╝${NC}"
    echo ""

    case "$1" in
        --quick)
            validate_translations --quick
            ;;
        --compile)
            compile_translations
            show_stats
            ;;
        --stats)
            show_stats
            ;;
        --sync)
            check_and_sync
            ;;
        --help|-h)
            echo "Usage: $0 [OPTION]"
            echo ""
            echo "Options:"
            echo "  (none)      Run full check (compile + sync check + validate)"
            echo "  --quick     Quick validation only (no detailed report)"
            echo "  --compile   Compile .ts to .qm only"
            echo "  --sync      Check and sync obsolete/missing strings"
            echo "  --stats     Show translation statistics only"
            echo "  --help      Show this help"
            echo ""
            ;;
        *)
            compile_translations
            show_stats
            check_and_sync
            validate_translations
            ;;
    esac
}

main "$@"
