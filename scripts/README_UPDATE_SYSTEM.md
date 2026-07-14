# PyGitMerge Update System

This directory contains the delta update system for PyGitMerge.

## Files

### For Developers

- **`create_delta.py`** - Creates delta packages between two versions
  - Compares file hashes to find changed files
  - Creates ZIP with manifest and instructions
  - 356 lines

- **`create-and-commit-delta.sh`** - Automated delta release workflow
  - Interactive prompts for versions
  - Downloads Windows builds from GitHub
  - Creates delta, commits, and pushes
  - Complete automation for delta releases
  - ~250 lines

### For End Users (bundled with Windows builds)

- **`update_tool.py`** - Automatic update tool with GUI
  - PyQt6-based GUI application
  - Automatically applies delta updates
  - Cleans `__pycache__` directories
  - Remembers last update directory
  - Asks to delete installed packages
  - 400 lines

- **`PyGitMerge-UpdateTool.cmd`** - Windows launcher for update tool
  - Finds bundled or system Python
  - Launches update_tool.py
  - 28 lines

## Usage

### Creating Delta Packages (Developer)

#### Automated (Recommended)

Use the interactive script for complete automation:

```bash
./scripts/create-and-commit-delta.sh
```

The script will:
1. Prompt for from/to versions
2. Extract source code from git tags
3. Create delta package with automatic Windows build filtering
4. Add, commit, and push (with confirmation)

#### Manual

For fine-grained control:

```bash
# Extract source code from git tags
mkdir /tmp/delta-work
git archive --format=zip --prefix=v1.0.24/ v1.0.24 -o /tmp/delta-work/v1.0.24.zip
git archive --format=zip --prefix=v1.0.26/ v1.0.26 -o /tmp/delta-work/v1.0.26.zip

cd /tmp/delta-work
unzip v1.0.24.zip
unzip v1.0.26.zip

# Create delta package with automatic Windows build filtering
cd /path/to/repo
python scripts/create_delta.py \
    /tmp/delta-work/v1.0.24 \
    /tmp/delta-work/v1.0.26 \
    deltas/PyGitMerge-delta-1.0.24-to-1.0.26.zip \
    --from-version 1.0.24 \
    --to-version 1.0.26

# Commit delta package to git
git add deltas/PyGitMerge-delta-1.0.24-to-1.0.26.zip
git commit -m "Add delta package for v1.0.24 to v1.0.26"
```

The script automatically filters to include only files that go into Windows builds:
- `pygitmerge/`, `assets/`, `docs/user/`, `scripts/update_tool.py`
- Excludes: `tests/`, `docs/briefings/`, `.github/`, etc.

**Note**: Deltas created from git tags do NOT include embedded Python or dependencies
(`python/`, `Lib/`), as these don't change between versions and are already in the
user's existing Windows installation.

### Applying Updates (End User - Windows)

**Automatic (recommended):**

1. Close PyGitMerge
2. Double-click `PyGitMerge-UpdateTool.cmd`
3. Select directory containing delta packages
4. Confirm update
5. Restart PyGitMerge

**Manual:**

1. Extract delta ZIP
2. Read `UPDATE_INSTRUCTIONS.txt`
3. Follow manual steps

## Integration

The update system is integrated into the Windows build workflow:

- `.github/workflows/build-windows.yml` copies:
  - `scripts/update_tool.py` → `dist/PyGitMerge/scripts/update_tool.py`
  - `scripts/PyGitMerge-UpdateTool.cmd` → `dist/PyGitMerge/PyGitMerge-UpdateTool.cmd`

This ensures every Windows build includes the update tool.

## Config File

The update tool stores its config in:

```
%USERPROFILE%\.pygitmerge_updater.json
```

Contains:
- Last selected update directory
- List of installed update packages

## Delta Package Format

Each delta ZIP contains:

- `manifest.json` - Metadata (from/to version, file lists)
- `UPDATE_INSTRUCTIONS.txt` - User instructions
- Changed/added files with preserved directory structure

## Future Enhancements

- GitHub Action to auto-create deltas on release
- In-app update checker
- Auto-download and apply updates
- Rollback functionality
