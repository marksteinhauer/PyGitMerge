# Merge Conflict Test Example

This directory contains test files for testing the Merge Editor Dialog.

## Files

- `code_with_conflicts.py` - The file with merge conflict markers (as it appears during a merge conflict)
- `test_code_HEAD.py` - The "current" version (HEAD/main branch with async support)
- `test_code_feature_logging.py` - The "incoming" version (feature/logging-changes branch with logging)

## Recreating the Conflict

To recreate this merge conflict scenario:

```bash
# Create a test directory
mkdir /tmp/merge-test && cd /tmp/merge-test
git init

# Create initial file and commit
cp /path/to/test_code_HEAD.py test_code.py
git add test_code.py
git commit -m "Initial: async support version"

# Create feature branch with logging version
git checkout -b feature/logging-changes
cp /path/to/test_code_feature_logging.py test_code.py
git add test_code.py
git commit -m "Add logging support"

# Go back to main and modify (to create conflict)
git checkout main
# Make some changes to test_code.py that conflict with logging version
git add test_code.py
git commit -m "Update async version"

# Now merge to create conflict
git merge feature/logging-changes
# This will create the conflict in test_code.py
```

## Conflict Regions

The conflict file contains these conflict regions:

1. **Docstring** (lines ~5-9): Async support vs Logging version description
2. **Imports** (lines ~12-16): `asyncio` vs `logging`
3. **Constants** (lines ~20-30): Different config values + logging setup
4. **`calculate_checksum_async`** (lines ~125-130): Async function only in HEAD
5. **`format_output`** signature (lines ~133-140): Different function signatures
6. **`main` function** (lines ~155-170): Async vs logging implementations

## Using with MergeEditorDialog

```python
from pygitmerge.ui.merge_editor import MergeEditorDialog

# Read the conflict file
with open('code_with_conflicts.py') as f:
    content = f.read()

# Open the merge editor
dialog = MergeEditorDialog()
dialog.load_conflict_file(content, incoming_name="feature/logging-changes")
dialog.exec()

# Get the merged result
result = dialog.get_result_text()
```
