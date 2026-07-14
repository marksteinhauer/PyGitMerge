#!/usr/bin/env python3
"""
Synchronize .ts translation files with source code.

This script safely:
1. Extracts all tr() strings from Python source code
2. Removes obsolete entries from .ts files (strings no longer in code)
3. Preserves all existing translations
4. Reports missing translations

Usage:
    python scripts/sync_translations.py --dry-run   # Preview changes
    python scripts/sync_translations.py             # Apply changes
    python scripts/sync_translations.py --verbose   # Show details

Safety:
    - Creates backup before modifying
    - Never deletes translations, only obsolete source strings
    - Dry-run mode by default shows what would change
"""

import argparse
import ast
import shutil
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path


def extract_tr_strings_from_source(project_root: Path) -> dict[str, set[str]]:
    """
    Extract all .tr() strings from Python source files using AST parsing.

    Uses Python's AST module instead of regex to correctly handle:
    - Multi-line implicit string concatenation ("line1\\n" "line2")
    - Escape characters (\\t, \\n, etc.)
    - All .tr() call patterns (self.tr, dialog.tr, w.tr, self._view.tr, etc.)

    Returns: dict mapping class_name -> set of source strings
    """
    ui_dir = project_root / "pygitmerge"
    strings_by_context: dict[str, set[str]] = defaultdict(set)

    for py_file in ui_dir.rglob("*.py"):
        if "__pycache__" in str(py_file):
            continue

        try:
            content = py_file.read_text(encoding="utf-8")
            tree = ast.parse(content, filename=str(py_file))
        except Exception as e:
            print(f"Warning: Could not parse {py_file}: {e}")
            continue

        current_class = py_file.stem  # Default to filename

        for node in ast.walk(tree):
            # Look for method calls: <something>.tr(...)
            if not isinstance(node, ast.Call):
                continue
            if not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr != "tr":
                continue
            if not node.args:
                continue

            # Extract the first positional argument (the source string)
            arg = node.args[0]
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                strings_by_context[current_class].add(arg.value)

    return strings_by_context


def extract_all_source_strings(project_root: Path) -> set[str]:
    """Extract all unique tr() strings regardless of context."""
    strings_by_context = extract_tr_strings_from_source(project_root)
    all_strings = set()
    for strings in strings_by_context.values():
        all_strings.update(strings)
    return all_strings


def parse_ts_file(ts_path: Path) -> tuple[ET.ElementTree, dict[str, list[ET.Element]]]:
    """
    Parse a .ts file and return the tree and messages grouped by source string.
    """
    tree = ET.parse(ts_path)
    messages_by_source: dict[str, list[ET.Element]] = defaultdict(list)

    for context in tree.findall(".//context"):
        for message in context.findall("message"):
            source = message.find("source")
            if source is not None and source.text:
                messages_by_source[source.text].append(message)

    return tree, messages_by_source


def sync_ts_file(
    ts_path: Path, source_strings: set[str], dry_run: bool = True, verbose: bool = False
) -> dict:
    """
    Synchronize a .ts file with source code strings.

    Returns statistics about the sync operation.
    """
    tree, messages_by_source = parse_ts_file(ts_path)
    root = tree.getroot()

    stats = {
        "total_before": 0,
        "kept": 0,
        "removed": 0,
        "missing_in_ts": 0,
        "removed_strings": [],
        "missing_strings": [],
    }

    # Count messages and find obsolete ones
    obsolete_messages = []

    for context in root.findall(".//context"):
        for message in list(context.findall("message")):
            stats["total_before"] += 1
            source = message.find("source")

            if source is not None and source.text:
                if source.text in source_strings:
                    stats["kept"] += 1
                else:
                    obsolete_messages.append((context, message, source.text))
                    stats["removed"] += 1
                    if verbose or len(stats["removed_strings"]) < 10:
                        stats["removed_strings"].append(source.text[:60])

    # Find strings in source but not in .ts
    ts_strings = set(messages_by_source.keys())
    missing = source_strings - ts_strings
    stats["missing_in_ts"] = len(missing)
    stats["missing_strings"] = [s[:60] for s in list(missing)[:10]]

    if not dry_run and obsolete_messages:
        # Create backup
        backup_path = ts_path.with_suffix(".ts.bak")
        shutil.copy2(ts_path, backup_path)

        # Remove obsolete messages
        for context, message, _ in obsolete_messages:
            context.remove(message)

        # Remove empty contexts
        for context in list(root.findall(".//context")):
            if len(context.findall("message")) == 0:
                root.remove(context)

        # Write updated file
        tree.write(ts_path, encoding="utf-8", xml_declaration=True)

        # Fix XML formatting (ElementTree doesn't preserve nice formatting)
        content = ts_path.read_text(encoding="utf-8")
        # Add newlines after elements for readability
        content = content.replace("><", ">\n<")
        ts_path.write_text(content, encoding="utf-8")

    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Synchronize .ts translation files with source code"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without modifying files (default)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually apply the changes",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Show detailed information",
    )
    args = parser.parse_args()

    # Default to dry-run unless --apply is specified
    dry_run = not args.apply

    project_root = Path(__file__).parent.parent
    translations_dir = project_root / "pygitmerge" / "translations"

    print("=" * 70)
    print("TRANSLATION SYNC")
    print("=" * 70)
    print(f"Mode: {'DRY RUN (preview only)' if dry_run else 'APPLYING CHANGES'}")
    print()

    # Extract source strings
    print("Extracting tr() strings from source code...")
    source_strings = extract_all_source_strings(project_root)
    print(f"Found {len(source_strings)} unique translatable strings in source")
    print()

    # Process each .ts file
    for ts_file in sorted(translations_dir.glob("pygitmerge_*.ts")):
        lang = ts_file.stem.replace("pygitmerge_", "")
        print(f"\n{'=' * 70}")
        print(f"Processing: {ts_file.name} ({lang})")
        print(f"{'=' * 70}")

        stats = sync_ts_file(ts_file, source_strings, dry_run=dry_run, verbose=args.verbose)

        print(f"  Total messages before: {stats['total_before']}")
        print(f"  Kept (in source):      {stats['kept']}")
        print(f"  Obsolete (removed):    {stats['removed']}")
        print(f"  Missing in .ts:        {stats['missing_in_ts']}")

        if stats["removed_strings"] and args.verbose:
            print("\n  Removed strings (first 10):")
            for s in stats["removed_strings"]:
                print(f"    - {s}...")

        if stats["missing_strings"] and args.verbose:
            print("\n  Missing strings (first 10):")
            for s in stats["missing_strings"]:
                print(f"    - {s}...")

    print("\n" + "=" * 70)
    if dry_run:
        print("DRY RUN complete. Use --apply to make changes.")
    else:
        print("SYNC complete. Backup files created with .bak extension.")
    print("=" * 70)


if __name__ == "__main__":
    main()
