#!/usr/bin/env python3
"""
Delta Package Creator for PyGitMerge Windows Builds

Creates a minimal delta ZIP package containing only changed files between
two versions. Works from git tags (source code) with intelligent filtering
to include only files that go into Windows builds.

Usage:
    python scripts/create_delta.py OLD_DIR NEW_DIR OUTPUT_ZIP [--from-version X] [--to-version Y]

Recommended workflow (using git tags):
    # Extract source code from git tags
    mkdir /tmp/delta-work
    cd /path/to/repo
    git archive --format=zip --prefix=v1.0.24/ v1.0.24 -o /tmp/delta-work/v1.0.24.zip
    git archive --format=zip --prefix=v1.0.26/ v1.0.26 -o /tmp/delta-work/v1.0.26.zip

    cd /tmp/delta-work
    unzip v1.0.24.zip
    unzip v1.0.26.zip

    # Create delta package (automatically filters for Windows build files)
    cd /path/to/repo
    python scripts/create_delta.py \\
        /tmp/delta-work/v1.0.24 \\
        /tmp/delta-work/v1.0.26 \\
        deltas/PyGitMerge-delta-1.0.24-to-1.0.26.zip \\
        --from-version 1.0.24 \\
        --to-version 1.0.26

The delta package includes:
- Only changed files (compared by hash)
- Only files that are included in Windows builds (pygitmerge/, assets/, docs/user/, scripts/update_tool.py)
- manifest.json with file list and metadata
- UPDATE_INSTRUCTIONS.txt with manual update steps

Note: Deltas created from git tags do NOT include embedded Python or dependencies
(python/, Lib/), as these don't change between versions and are already in the
user's existing installation.
"""

import argparse
import hashlib
import json
import os
import zipfile
from datetime import datetime
from pathlib import Path


def hash_file(file_path: Path) -> str:
    """Calculate SHA256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()


def should_include_in_windows_build(rel_path: str) -> bool:
    """
    Determine if a file should be included in Windows build delta.
    Based on patterns from .github/workflows/build-windows.yml

    Windows builds include:
    - pygitmerge/ (application code)
    - assets/ (icons, images)
    - docs/user/ (user documentation)
    - scripts/update_tool.py (update tool)
    - scripts/PyGitMerge-UpdateTool.cmd (launcher)

    Windows builds exclude:
    - tests/ (developer tests)
    - docs/briefings/ (developer docs)
    - docs/standards/ (developer docs)
    - .github/ (CI configuration)
    - venv/, .venv/ (virtual environments)
    - __pycache__, *.pyc (bytecode)
    - .git, .gitignore, etc.
    """
    path_str = str(rel_path).replace("\\", "/")  # Normalize to forward slashes

    # Exclude patterns (not in Windows builds)
    exclude_patterns = [
        "tests/",
        "docs/briefings/",
        "docs/standards/",
        "docs/assistant-knowledge/",
        ".github/",
        "venv/",
        ".venv/",
        "__pycache__",
        ".git",
        ".pytest_cache/",
        ".mypy_cache/",
        ".ruff_cache/",
        "deltas/",  # Delta packages themselves
        "scripts/create_delta.py",  # Delta creation tool (developer only)
        "scripts/create-and-commit-delta.sh",  # Delta creation tool (developer only)
        "scripts/README_UPDATE_SYSTEM.md",  # Developer docs
    ]

    # Check excludes first
    for pattern in exclude_patterns:
        if path_str.startswith(pattern):
            return False

    # Include patterns (from Windows build workflow)
    include_patterns = [
        "pygitmerge/",
        "assets/",
        "docs/user/",
        "scripts/update_tool.py",
        "scripts/PyGitMerge-UpdateTool.cmd",
    ]

    # Check includes
    return any(path_str.startswith(pattern) for pattern in include_patterns)


def get_file_list(base_dir: Path, filter_for_windows: bool = True) -> dict[str, str]:
    """
    Get all files in directory with relative paths and hashes.

    Args:
        base_dir: Directory to scan
        filter_for_windows: If True, only include files that would be in Windows builds

    Returns:
        Dict mapping relative path -> hash
    """
    files = {}
    base_dir = base_dir.resolve()

    for root, dirs, filenames in os.walk(base_dir):
        # Skip __pycache__ directories
        dirs[:] = [d for d in dirs if d != "__pycache__"]

        for filename in filenames:
            # Skip .pyc files
            if filename.endswith(".pyc"):
                continue

            file_path = Path(root) / filename
            rel_path = file_path.relative_to(base_dir)

            # Apply Windows build filter if enabled
            if filter_for_windows and not should_include_in_windows_build(str(rel_path)):
                continue

            try:
                file_hash = hash_file(file_path)
                files[str(rel_path)] = file_hash
            except Exception as e:
                print(f"Warning: Could not hash {rel_path}: {e}")

    return files


def find_changed_files(old_dir: Path, new_dir: Path) -> tuple[list[str], list[str], list[str]]:
    """
    Compare two directories and find changed files.

    Returns:
        Tuple of (changed_files, added_files, removed_files)
    """
    old_files = get_file_list(old_dir)
    new_files = get_file_list(new_dir)

    changed = []
    added = []
    removed = []

    # Find changed and added files
    for rel_path, new_hash in new_files.items():
        if rel_path in old_files:
            if old_files[rel_path] != new_hash:
                changed.append(rel_path)
        else:
            added.append(rel_path)

    # Find removed files
    for rel_path in old_files:
        if rel_path not in new_files:
            removed.append(rel_path)

    return changed, added, removed


def create_manifest(
    from_version: str, to_version: str, changed: list[str], added: list[str], removed: list[str]
) -> dict:
    """Create manifest JSON structure."""
    return {
        "format_version": "1.0",
        "from_version": from_version,
        "to_version": to_version,
        "created": datetime.now().isoformat(),
        "changed_files": sorted(changed),
        "added_files": sorted(added),
        "removed_files": sorted(removed),
        "total_files": len(changed) + len(added),
    }


def create_instructions(manifest: dict) -> str:
    """Create update instructions text."""
    instructions = f"""PyGitMerge Delta Update Instructions
=====================================

Update: v{manifest["from_version"]} → v{manifest["to_version"]}
Created: {manifest["created"]}

RECOMMENDED: AUTOMATIC UPDATE (EASIEST)
---------------------------------------

Use the PyGitMerge Update Tool for safe, automatic updates:

1. CLOSE PYGITMERGE
   - Ensure PyGitMerge is completely closed
   - Check Task Manager if unsure

2. RUN UPDATE TOOL
   - Double-click: PyGitMerge-UpdateTool.cmd
   - Or run: python scripts\\update_tool.py

3. SELECT UPDATE DIRECTORY
   - Click "Select Update Package Directory..."
   - Choose the folder containing this delta package

4. APPLY UPDATES
   - The tool will detect applicable updates
   - Confirm to apply them automatically
   - __pycache__ cleanup and file copying is automatic

5. RESTART PYGITMERGE
   - Launch PyGitMerge normally
   - Check Help → About to verify the new version

ALTERNATIVE: MANUAL UPDATE
---------------------------

If the automatic tool is not available:

1. BACKUP YOUR INSTALLATION
   - Make a copy of your PyGitMerge folder before updating

2. CLOSE PYGITMERGE
   - Ensure PyGitMerge is completely closed

3. DELETE PYTHON BYTECODE CACHE
   - Delete these directories:
     * PyGitMerge\\pygitmerge\\core\\__pycache__
     * PyGitMerge\\pygitmerge\\ui\\__pycache__
     * PyGitMerge\\pygitmerge\\assistant\\__pycache__
   - Or: del /s /q PyGitMerge\\pygitmerge\\__pycache__

4. EXTRACT AND COPY FILES
   - Extract this ZIP file
   - Copy all files to your PyGitMerge installation
   - Overwrite existing files when prompted

5. RESTART PYGITMERGE
   - Launch PyGitMerge normally
   - Check Help → About to verify the new version

CHANGED FILES ({len(manifest["changed_files"])}):
"""

    for file in manifest["changed_files"]:
        instructions += f"  - {file}\n"

    if manifest["added_files"]:
        instructions += f"\nADDED FILES ({len(manifest['added_files'])}):\n"
        for file in manifest["added_files"]:
            instructions += f"  + {file}\n"

    if manifest["removed_files"]:
        instructions += f"\nREMOVED FILES ({len(manifest['removed_files'])}):\n"
        instructions += "  (These can be manually deleted from your installation)\n"
        for file in manifest["removed_files"]:
            instructions += f"  - {file}\n"

    instructions += """
TROUBLESHOOTING:
---------------

If PyGitMerge doesn't start or behaves incorrectly:
1. Restore your backup
2. Download the full Windows build instead
3. Report the issue on GitHub

Full builds available at:
https://github.com/andreasfreyer/GITclient/releases

---
Generated by scripts/create_delta.py
"""

    return instructions


def create_delta_package(
    old_dir: Path, new_dir: Path, output_zip: Path, from_version: str, to_version: str
) -> None:
    """Create a delta package ZIP file."""

    print(f"Analyzing changes between v{from_version} and v{to_version}...")
    print(f"  Old: {old_dir}")
    print(f"  New: {new_dir}")
    print()
    print("Filtering for Windows build files only...")
    print("  Including: pygitmerge/, assets/, docs/user/, scripts/update_tool.py")
    print("  Excluding: tests/, docs/briefings/, .github/, deltas/, etc.")
    print()

    # Find changed files
    changed, added, removed = find_changed_files(old_dir, new_dir)

    total_changes = len(changed) + len(added)

    if total_changes == 0:
        print("No changes detected between versions!")
        return

    print(f"Found {len(changed)} changed files")
    print(f"Found {len(added)} added files")
    print(f"Found {len(removed)} removed files")
    print()

    # Create manifest
    manifest = create_manifest(from_version, to_version, changed, added, removed)

    # Create instructions
    instructions = create_instructions(manifest)

    # Ensure output directory exists
    output_zip.parent.mkdir(parents=True, exist_ok=True)

    # Create delta ZIP
    print(f"Creating delta package: {output_zip}")

    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        # Add manifest
        zf.writestr("manifest.json", json.dumps(manifest, indent=2))
        print("  + manifest.json")

        # Add instructions
        zf.writestr("UPDATE_INSTRUCTIONS.txt", instructions)
        print("  + UPDATE_INSTRUCTIONS.txt")

        # Add changed and added files
        files_to_add = changed + added

        for rel_path in sorted(files_to_add):
            src_file = new_dir / rel_path
            if src_file.exists():
                zf.write(src_file, rel_path)
                print(f"  + {rel_path}")
            else:
                print(f"  ! Warning: File not found: {rel_path}")

    # Report size
    size_mb = output_zip.stat().st_size / (1024 * 1024)
    print()
    print("Delta package created successfully!")
    print(f"  Size: {size_mb:.2f} MB")
    print(f"  Files: {total_changes}")
    print(f"  Path: {output_zip}")


def main():
    parser = argparse.ArgumentParser(
        description="Create delta update package for PyGitMerge",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument("old_dir", type=Path, help="Path to old version directory")

    parser.add_argument("new_dir", type=Path, help="Path to new version directory")

    parser.add_argument("output_zip", type=Path, help="Output delta ZIP file path")

    parser.add_argument("--from-version", required=True, help="Old version number (e.g., 1.0.24)")

    parser.add_argument("--to-version", required=True, help="New version number (e.g., 1.0.26)")

    args = parser.parse_args()

    # Validate directories
    if not args.old_dir.exists():
        print(f"Error: Old directory not found: {args.old_dir}")
        return 1

    if not args.new_dir.exists():
        print(f"Error: New directory not found: {args.new_dir}")
        return 1

    # Create delta package
    try:
        create_delta_package(
            args.old_dir, args.new_dir, args.output_zip, args.from_version, args.to_version
        )
        return 0
    except Exception as e:
        print(f"Error creating delta package: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
