# Delta Updates for Windows Builds

## Overview

Delta updates contain only changed files between consecutive versions, reducing download size by 95-99%.

## Creating Delta Packages

Use the `scripts/create_delta.py` script with git tags (recommended):

```bash
# 1. Extract source code from git tags
mkdir /tmp/delta-work
cd /path/to/repo
git archive --format=zip --prefix=v1.0.24/ v1.0.24 -o /tmp/delta-work/v1.0.24.zip
git archive --format=zip --prefix=v1.0.26/ v1.0.26 -o /tmp/delta-work/v1.0.26.zip

cd /tmp/delta-work
unzip v1.0.24.zip
unzip v1.0.26.zip

# 2. Create delta package with automatic Windows build filtering
cd /path/to/repo
python scripts/create_delta.py \
    /tmp/delta-work/v1.0.24 \
    /tmp/delta-work/v1.0.26 \
    deltas/PyGitMerge-delta-1.0.24-to-1.0.26.zip \
    --from-version 1.0.24 \
    --to-version 1.0.26
```

The script automatically filters to include only files that go into Windows builds:
- `pygitmerge/` - Application code
- `assets/` - Icons and images
- `docs/user/` - User documentation
- `scripts/update_tool.py` - Update tool
- `scripts/PyGitMerge-UpdateTool.cmd` - Launcher

Files excluded from deltas (developer-only):
- `tests/`, `docs/briefings/`, `.github/`, `venv/`, etc.

**Note**: Deltas created from git tags do NOT include embedded Python or dependencies
(`python/`, `Lib/`), as these don't change between versions and are already present
in the user's existing Windows installation.

## Delta Package Contents

Each delta ZIP contains:

- `manifest.json` - Metadata and file list
- `UPDATE_INSTRUCTIONS.txt` - Step-by-step update guide
- Changed/added files with preserved directory structure

## Size Comparison

- **Full Windows build**: ~130 MB
- **Typical delta**: 0.5 - 5 MB
- **v1.0.24 → v1.0.26 delta**: 89 KB (9 files)

## Distribution

1. Create delta package after each release
2. Commit delta ZIP to git (`deltas/` directory)
3. Attach to GitHub release
4. Users download and apply manually

## User Instructions

### Recommended: Automatic Update Tool

PyGitMerge Windows builds include an automatic update tool:

1. Close PyGitMerge
2. Run `PyGitMerge-UpdateTool.cmd` (or `python scripts/update_tool.py`)
3. Select the directory containing delta packages
4. The tool automatically:
   - Detects current version
   - Applies all pending updates in sequence
   - Cleans `__pycache__` directories
   - Copies updated files
   - Asks to delete installed packages on exit
5. Restart PyGitMerge

### Alternative: Manual Update

Users can also apply delta updates manually:

1. Download the delta ZIP for their current version
2. Extract it
3. Follow `UPDATE_INSTRUCTIONS.txt`
4. Delete `__pycache__` directories
5. Copy updated files over existing installation

## Naming Convention

```
PyGitMerge-delta-{FROM}-to-{TO}.zip
```

Examples:
- `PyGitMerge-delta-1.0.24-to-1.0.26.zip`
- `PyGitMerge-delta-1.0.26-to-1.0.27.zip`

Always create deltas between consecutive versions.

## Future Enhancements

- GitHub Action to auto-create deltas on release
- In-app update checker
- Auto-apply delta updates

## See Also

- [deltas/README.md](../deltas/README.md) - Detailed delta system documentation
- [scripts/create_delta.py](../scripts/create_delta.py) - Delta creation script
