#!/usr/bin/env python3
"""
Create a large test repository for performance testing.

This script creates a Git repository that simulates the conditions of
a large enterprise repository like moduna-geos-config:
- ~31000 files (4x of 7729 for simulating slower machine)
- ~3400 tags (4x of 849)
- ~5000 directories with realistic hierarchy
- Multiple branches

Usage:
    python tests/performance/create_test_repo.py [target_path]
    python tests/performance/create_test_repo.py --files 7729 --tags 849  # Original size

Default target: /tmp/perf-test-repo
"""

import argparse
import random
import shutil
import subprocess
import time
from pathlib import Path

# Configuration (4x of moduna-geos-config for slower machine simulation)
NUM_FILES = 31000
NUM_TAGS = 3400
NUM_BRANCHES = 40
NUM_COMMITS = 400
NUM_DIRECTORIES = 5000

# File types to create
FILE_TYPES = [".py", ".json", ".xml", ".yaml", ".md", ".txt", ".cfg", ".ini"]


def run_git(repo_path: Path, *args, check: bool = True) -> subprocess.CompletedProcess:
    """Run a git command in the repository."""
    result = subprocess.run(
        ["git", *args],
        cwd=repo_path,
        capture_output=True,
        text=True,
        check=False,
    )
    if check and result.returncode != 0:
        print(f"Git error: {result.stderr}")
        raise subprocess.CalledProcessError(result.returncode, args, result.stdout, result.stderr)
    return result


def generate_directory_tree(num_dirs: int) -> list[str]:
    """
    Generate a realistic directory tree with increasing depth.

    Structure:
    - Level 1: ~10 directories (src, lib, config, tests, docs, tools, scripts, data, assets, vendor)
    - Level 2: ~50 directories
    - Level 3: ~200 directories
    - Level 4: ~1000 directories
    - Level 5+: remaining directories
    """
    directories = []

    # Level 1 base directories
    level1 = [
        "src",
        "lib",
        "config",
        "tests",
        "docs",
        "tools",
        "scripts",
        "data",
        "assets",
        "vendor",
    ]
    directories.extend(level1)

    # Level 2 subdirectories
    level2_names = [
        "core",
        "utils",
        "models",
        "services",
        "api",
        "ui",
        "common",
        "shared",
        "internal",
        "external",
        "base",
        "main",
        "app",
        "framework",
        "platform",
        "system",
        "engine",
        "runtime",
        "backend",
        "frontend",
    ]

    for base in level1:
        for sub in random.sample(level2_names, min(5, len(level2_names))):
            directories.append(f"{base}/{sub}")

    # Level 3+ - generate paths with increasing depth
    component_names = [
        "module",
        "component",
        "handler",
        "manager",
        "provider",
        "factory",
        "builder",
        "adapter",
        "controller",
        "service",
        "repository",
        "entity",
        "model",
        "view",
        "helper",
        "util",
        "parser",
        "formatter",
        "validator",
        "converter",
        "processor",
        "generator",
        "loader",
        "cache",
        "queue",
        "worker",
        "task",
        "job",
        "event",
        "listener",
        "observer",
        "subscriber",
        "auth",
        "user",
        "account",
        "session",
        "token",
        "permission",
        "role",
        "policy",
        "config",
        "settings",
        "options",
        "params",
        "constants",
        "defaults",
        "env",
        "log",
        "trace",
        "debug",
        "monitor",
        "metric",
        "health",
        "status",
        "info",
        "file",
        "stream",
        "buffer",
        "io",
        "net",
        "http",
        "tcp",
        "udp",
        "socket",
        "db",
        "sql",
        "query",
        "table",
        "schema",
        "migration",
        "seed",
        "fixture",
        "test",
        "spec",
        "mock",
        "stub",
        "fake",
        "spy",
        "fixture",
        "helper",
        "v1",
        "v2",
        "v3",
        "alpha",
        "beta",
        "stable",
        "legacy",
        "deprecated",
    ]

    # Build up to target number of directories
    while len(directories) < num_dirs:
        # Pick a random existing directory and add a subdirectory
        if directories:
            parent = random.choice(directories)
            depth = parent.count("/") + 1

            # Limit depth to ~6 levels
            if depth < 6:
                new_name = random.choice(component_names)
                # Add some numeric suffixes for variety
                if random.random() < 0.3:
                    new_name = f"{new_name}_{random.randint(1, 99):02d}"

                new_path = f"{parent}/{new_name}"
                if new_path not in directories:
                    directories.append(new_path)

    return directories[:num_dirs]


def generate_file_content(file_type: str) -> str:
    """Generate minimal file content based on type."""
    content_map = {
        ".py": '"""Auto-generated module."""\n\nclass Handler:\n    pass\n',
        ".json": '{"name": "test", "version": "1.0.0"}\n',
        ".xml": '<?xml version="1.0"?>\n<root><item>test</item></root>\n',
        ".yaml": "name: test\nversion: 1.0.0\n",
        ".md": "# Module\n\nDocumentation.\n",
    }
    return content_map.get(file_type, "Configuration file content.\n")


def create_repo(
    target_path: Path, num_files: int, num_tags: int, num_dirs: int, verbose: bool = True
):
    """Create the test repository."""
    start_time = time.time()

    if target_path.exists():
        if verbose:
            print(f"Removing existing directory: {target_path}")
        shutil.rmtree(target_path)

    target_path.mkdir(parents=True)

    if verbose:
        print(f"Creating test repository at: {target_path}")
        print(f"  Target files: {num_files}")
        print(f"  Target directories: {num_dirs}")
        print(f"  Target tags: {num_tags}")
        print(f"  Target branches: {NUM_BRANCHES}")
        print()

    # Initialize git repo
    run_git(target_path, "init")
    run_git(target_path, "config", "user.email", "test@example.com")
    run_git(target_path, "config", "user.name", "Test User")

    # Generate directory structure
    if verbose:
        print(f"Generating {num_dirs} directories...")
    directories = generate_directory_tree(num_dirs)

    if verbose:
        print(f"  Generated {len(directories)} directory paths")
        # Show some stats
        depths = [d.count("/") + 1 for d in directories]
        for level in range(1, 7):
            count = sum(1 for d in depths if d == level)
            if count > 0:
                print(f"  Level {level}: {count} directories")

    # Create all directories
    if verbose:
        print("Creating directories on disk...")
    for dir_path in directories:
        (target_path / dir_path).mkdir(parents=True, exist_ok=True)

    # Create files distributed across directories
    if verbose:
        print(f"Creating {num_files} files...")

    files_created = 0
    all_files = []  # Track all created files for later commits

    for i in range(num_files):
        # Choose random directory
        dir_path = random.choice(directories)

        # Choose file type
        file_type = random.choice(FILE_TYPES)

        # Generate filename
        filename = f"file_{i:06d}{file_type}"
        file_path = target_path / dir_path / filename
        rel_path = f"{dir_path}/{filename}"

        # Write content
        content = generate_file_content(file_type)
        file_path.write_text(content)
        all_files.append(rel_path)

        files_created += 1

        if verbose and files_created % 5000 == 0:
            print(f"  Created {files_created}/{num_files} files...")

    if verbose:
        print(f"  Created {files_created} files total")
        print()

    # Single initial commit with all files
    if verbose:
        print("Creating initial commit...")
    run_git(target_path, "add", ".")
    run_git(target_path, "commit", "-m", "Initial commit with all files")

    # Create additional commits for tag distribution
    if verbose:
        print(f"Creating {NUM_COMMITS} additional commits...")

    for i in range(NUM_COMMITS):
        # Modify a random existing file
        if all_files:
            file_to_modify = random.choice(all_files)
            full_path = target_path / file_to_modify
            if full_path.exists():
                full_path.write_text(f"# Modified in commit {i}\n")
                run_git(target_path, "add", file_to_modify)
                run_git(target_path, "commit", "-m", f"Update {i}")

        if verbose and (i + 1) % 100 == 0:
            print(f"  Created {i + 1}/{NUM_COMMITS} commits...")

    if verbose:
        print()

    # Create tags
    if verbose:
        print(f"Creating {num_tags} tags...")

    # Get all commits
    result = run_git(target_path, "rev-list", "HEAD")
    commits = result.stdout.strip().split("\n")

    for i in range(num_tags):
        # Create version-like tag names with unique suffix
        major = i // 100
        minor = (i % 100) // 10
        patch = i % 10
        suffix = i // 1000
        if suffix > 0:
            tag_name = f"v{major}.{minor}.{patch}-{suffix}"
        else:
            tag_name = f"v{major}.{minor}.{patch}"

        # Point to commits distributed across history
        commit_idx = i % len(commits)
        commit = commits[commit_idx]

        run_git(target_path, "tag", tag_name, commit, check=False)

        if verbose and (i + 1) % 500 == 0:
            print(f"  Created {i + 1}/{num_tags} tags...")

    if verbose:
        print()

    # Create branches
    if verbose:
        print(f"Creating {NUM_BRANCHES} branches...")

    for i in range(NUM_BRANCHES):
        branch_name = f"feature/branch-{i:03d}"
        run_git(target_path, "branch", branch_name, check=False)

    # Switch back to master
    run_git(target_path, "checkout", "master", check=False)

    elapsed = time.time() - start_time

    # Verify
    actual_files = sum(1 for _ in target_path.rglob("*") if _.is_file() and ".git" not in str(_))
    actual_dirs = sum(1 for _ in target_path.rglob("*") if _.is_dir() and ".git" not in str(_))

    if verbose:
        print()
        print("=" * 60)
        print("Test repository created successfully!")
        print("=" * 60)
        print(f"  Location: {target_path}")
        print(f"  Files: {actual_files}")
        print(f"  Directories: {actual_dirs}")
        print(f"  Tags: {num_tags}")
        print(f"  Branches: {NUM_BRANCHES}")
        print(f"  Time: {elapsed:.1f}s")
        print()
        print("To run performance tests:")
        print(f"  PERF_TEST_REPO={target_path} python -m pytest tests/performance/ -v -s")
        print()
        print("To open in PyGitMerge:")
        print(f"  python -m pygitmerge {target_path}")
        print()


def main():
    parser = argparse.ArgumentParser(
        description="Create a large test repository for performance testing."
    )
    parser.add_argument(
        "target_path",
        nargs="?",
        default="/tmp/perf-test-repo",
        help="Path where the test repository will be created (default: /tmp/perf-test-repo)",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Suppress progress output",
    )
    parser.add_argument(
        "--files",
        type=int,
        default=NUM_FILES,
        help=f"Number of files to create (default: {NUM_FILES})",
    )
    parser.add_argument(
        "--tags",
        type=int,
        default=NUM_TAGS,
        help=f"Number of tags to create (default: {NUM_TAGS})",
    )
    parser.add_argument(
        "--dirs",
        type=int,
        default=NUM_DIRECTORIES,
        help=f"Number of directories to create (default: {NUM_DIRECTORIES})",
    )

    args = parser.parse_args()
    target_path = Path(args.target_path).resolve()

    create_repo(
        target_path,
        num_files=args.files,
        num_tags=args.tags,
        num_dirs=args.dirs,
        verbose=not args.quiet,
    )


if __name__ == "__main__":
    main()
