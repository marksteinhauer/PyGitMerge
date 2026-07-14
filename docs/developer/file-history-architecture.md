# File History Explorer - Architecture & Implementation

**Component**: File History Explorer
**Status**: Production Ready ✅
**Version**: 1.1.8
**Last Updated**: 2026-02-06

---

## Overview

The File History Explorer allows users to view the complete Git history of a single file, compare versions, and restore previous versions. This document describes the technical architecture and implementation details for developers.

---

## Architecture

### System Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interface Layer                     │
│  - FileHistoryDialog (QDialog)                              │
│  - CommitTimelineItem (Custom Widget)                       │
│  - Filters, Timeline, Diff Preview                          │
├─────────────────────────────────────────────────────────────┤
│                    Business Logic Layer                     │
│  - FileHistoryManager                                       │
│    * load_history() with caching                            │
│    * filter_commits()                                       │
│    * restore_version()                                      │
├─────────────────────────────────────────────────────────────┤
│                    Git Operations Layer                     │
│  - GitWrapper Extensions                                    │
│    * get_file_history() with follow_renames                 │
│    * diff_file_between_commits()                            │
│    * restore_file_to_commit()                               │
│    * get_branches_containing_commit()                       │
├─────────────────────────────────────────────────────────────┤
│                    Git / pygit2 Layer                       │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

```
User Action: Right-click file → "View File History"
    ↓
FileHistoryDialog.__init__(file_path)
    ↓
FileHistoryManager.load_history(file_path, filters)
    ↓
GitWrapper.get_file_history(file_path, follow=True)
    ↓
pygit2: git log --follow -- <file_path>
    ↓
Returns: List[FileHistoryEntry]
    ↓
Dialog renders timeline with custom widgets
    ↓
User interacts: filter, pin, compare, restore
```

---

## Key Components

### 1. Data Models (`pygitmerge/models/file_history.py`)

#### CommitType Enum
Classifies commits based on message patterns:
- `FEATURE` - feat:, add, implement
- `BUGFIX` - fix:, bug, patch
- `REFACTOR` - refactor:, restructure
- `DOCS`, `STYLE`, `TEST`, `CHORE`, `MERGE`, `REVERT`, `INITIAL`, `OTHER`

Each type has an associated emoji icon (✨, 🐛, ♻️, etc.)

#### FileHistoryEntry
Immutable Pydantic model representing a single commit:
```python
@dataclass(frozen=True)
class FileHistoryEntry:
    sha: str                    # Full commit SHA
    short_sha: str              # First 7 chars
    message: str                # Full commit message
    message_short: str          # First line only
    author: str
    author_email: str
    date: datetime
    file_path: Path             # Current path
    old_file_path: Path | None  # If renamed
    lines_added: int
    lines_deleted: int
    commit_type: CommitType
    is_merge: bool
    is_pinned: bool             # User-set flag
    branches: list[str]         # Branches containing commit

    # Computed properties:
    @property
    def was_renamed(self) -> bool

    @property
    def lines_changed(self) -> int

    @property
    def date_formatted(self) -> str  # "2024-02-05 14:30"

    @property
    def relative_date(self) -> str   # "2 hours ago"

    @property
    def branches_display(self) -> str  # "main, develop, ... (+2)"
```

#### FileHistoryFilters
Filter parameters for queries:
- `since`, `until`: Date range
- `author`: Author name substring
- `message_filter`: Message substring
- `commit_types`: List of CommitType to include
- `follow_renames`: Track across renames (default: True)
- `limit`: Max commits to fetch (default: 100)

### 2. Business Logic (`pygitmerge/core/file_history_manager.py`)

#### FileHistoryManager
Manages file history data and operations:

**Key Methods:**
```python
def load_history(file_path: Path, filters: FileHistoryFilters) -> list[FileHistoryEntry]:
    """Load history for a file with optional filters."""

def get_diff_between_commits(entry_a: FileHistoryEntry, entry_b: FileHistoryEntry) -> str:
    """Get unified diff between two commits."""

def restore_file_to_commit(entry: FileHistoryEntry, stage: bool = True) -> bool:
    """Restore file to version from given commit."""
```

**Features:**
- Caching for performance
- Diff statistics calculation
- Error handling with detailed messages

### 3. Git Operations (`pygitmerge/core/git_wrapper.py`)

#### New Methods Added

```python
def get_file_history(
    file_path: Path,
    follow_renames: bool = True,
    since: datetime | None = None,
    until: datetime | None = None,
    author: str | None = None,
    limit: int = 100
) -> list[Commit]:
    """Get commit history for a file."""

def diff_file_between_commits(
    commit_sha_1: str,
    commit_sha_2: str,
    file_path: Path
) -> str:
    """Get diff for a file between two commits."""

def restore_file_to_commit(
    commit_sha: str,
    file_path: Path,
    stage: bool = True
) -> bool:
    """Restore file to version from commit."""

def get_branches_containing_commit(
    commit_sha: str,
    include_remote: bool = False
) -> list[str]:
    """Get all branches containing a commit."""
```

### 4. UI Components

#### FileHistoryDialog (`pygitmerge/ui/file_history_dialog.py`)
Main dialog window (~550 lines):

**Layout:**
```
┌─────────────────────────────────────────────────────────────┐
│ Toolbar: [Search] [Author▼] [Type▼] ☑Follow [Clear] [⬇]   │
├──────────────────────┬──────────────────────────────────────┤
│ Timeline (QListWidget│ Diff Preview (QTextEdit)             │
│ with custom items)   │ + Action buttons                     │
│                      │   - Side-by-Side Diff                │
│                      │   - Compare with Pinned              │
│                      │   - Restore This Version             │
├──────────────────────┴──────────────────────────────────────┤
│ Status: "42 commits | 2025-12-01 to 2026-02-05"            │
└─────────────────────────────────────────────────────────────┘
```

**Key Features:**
- Real-time filtering (search, author, type)
- Pin/Compare workflow with visual feedback
- Syntax-highlighted diff preview
- Button state management (enabled only when appropriate)
- Keyboard shortcuts (Ctrl+H to open, Esc to close)

#### CommitTimelineItem (`pygitmerge/ui/file_history_widgets.py`)
Custom widget for timeline entries (~220 lines):

**3-Row Layout:**
```
Row 1: [Icon] [SHA] [Message...........................] [📍] [Δ]
Row 2: [🌿 Branch names]              [📅 2024-02-05 14:30]
Row 3: [👤 Author]  [🕐 2h ago]                    [+25/-3]
```

**Features:**
- Theme-aware colors (light/dark mode)
- Visual states: normal, selected, pinned
- Pin button toggles between 📍 (unpinned) and 📌 (pinned)
- Compare button (Δ) enabled only when needed
- Auto-truncates long messages and branch lists
- Stats colored based on add/delete ratio

---

## Integration Points

### Context Menu Integration
File History can be opened from:
1. **Files Tab**: Right-click file → "📜 View File History..." (Ctrl+H)
2. **History Tab**: Right-click file in commit → "📜 View File History..."
3. **Changes Tab**: Right-click changed file → "📜 View File History..."

**Signal Chain:**
```
FileTreeWidget.view_file_history_requested (Path)
    ↓
FileTreeView.view_file_history_requested (forwarded)
    ↓
MainWindow._on_view_file_history(file_path: Path)
    ↓
FileHistoryDialog(self, git_wrapper, file_path)
```

**Note for newly added files:** History menu item is disabled for files with status "A" (added) in History and Changes tabs, since they have no history before the current commit.

---

## Performance Considerations

### Implemented Optimizations

1. **Caching:**
   - FileHistoryManager caches loaded history
   - Cache invalidated on filter changes
   - Reduces redundant git operations

2. **Lazy Loading:**
   - Diff preview loaded only when commit selected
   - Branch info fetched in background

3. **Limits:**
   - Default limit: 100 commits
   - Configurable via filters
   - Prevents memory issues with large histories

4. **Efficient Git Operations:**
   - Uses `--follow` for rename tracking
   - Single git log call with all filters
   - Subprocess optimization with proper kwargs

### Known Performance Characteristics

- **Small files (<100 commits):** Instant (<100ms)
- **Medium files (100-1000 commits):** Fast (<500ms)
- **Large files (>1000 commits):** Use filters to reduce load

---

## Testing

### Test Structure

**Total Coverage: 90%+**

| Component | File | Tests | Lines |
|-----------|------|-------|-------|
| Models | `tests/models/test_file_history.py` | 22 | ~330 |
| Manager | `tests/core/test_file_history_manager.py` | 13 | ~400 |
| Git Ops | `tests/core/test_git_wrapper_files.py` | 32 | ~400 |
| **Total** | | **67** | **~1130** |

### Test Categories

1. **Data Model Tests:**
   - CommitType classification
   - FileHistoryEntry properties
   - FileHistoryFilters validation
   - Branch display formatting

2. **Git Operations Tests:**
   - File history retrieval
   - Rename following
   - Date/author/message filtering
   - Diff generation
   - File restoration
   - Branch lookup

3. **Manager Tests:**
   - History loading
   - Caching behavior
   - Diff comparison
   - Error handling

### Running Tests

```bash
# All file history tests
pytest tests/models/test_file_history.py tests/core/test_file_history_manager.py tests/core/test_git_wrapper_files.py -v

# Specific component
pytest tests/models/test_file_history.py -v
```

---

## What's NOT Implemented (Future Ideas)

These features were considered but not implemented in v1.1.8:

### 1. Export Functionality
- Export timeline as PDF/HTML report
- Export diff between versions
- **Reason:** Unclear use case, can be added later

### 2. Advanced Keyboard Shortcuts
- Ctrl+F to focus search
- Arrow keys to navigate timeline
- **Reason:** Basic shortcuts (Ctrl+H, Esc) are sufficient for v1

### 3. Date Range Picker
- Visual calendar for since/until dates
- **Reason:** Text-based date filtering works, UI complexity not justified yet

### 4. Timeline Context Menu
- Right-click commit for quick actions
- **Reason:** Buttons in UI are sufficient, avoids UI clutter

### 5. Performance Enhancements
- Incremental loading (load 100 at a time)
- Virtual scrolling for 10,000+ commits
- **Reason:** Current limits (100 commits) work well, edge case not prioritized

### 6. Blame Integration
- Show who changed each line
- **Reason:** Different use case, would require separate dialog

---

## Code Organization

### File Structure
```
pygitmerge/
├── models/
│   └── file_history.py          # Data models (250 lines)
├── core/
│   ├── git_wrapper.py           # +400 lines (new methods)
│   └── file_history_manager.py  # Business logic (285 lines)
└── ui/
    ├── file_history_dialog.py   # Main dialog (550 lines)
    └── file_history_widgets.py  # Custom widgets (220 lines)

tests/
├── models/
│   └── test_file_history.py     # Model tests (330 lines)
└── core/
    ├── test_file_history_manager.py  # Manager tests (400 lines)
    └── test_git_wrapper_files.py     # Git tests (400 lines)
```

### Code Statistics
- **Production Code:** ~1,705 lines
- **Test Code:** ~1,130 lines
- **Test/Code Ratio:** 66%
- **Modified Files:** 6
- **New Files:** 6

---

## Design Patterns Used

### 1. Pydantic Models
- Immutable data models with `frozen=True`
- Type safety and validation
- Computed properties for derived data

### 2. Manager Pattern
- Encapsulates business logic
- Separates UI from Git operations
- Enables caching and optimization

### 3. Signal/Slot (PyQt6)
- Loose coupling between components
- Event-driven architecture
- Signal forwarding for integration

### 4. Custom Widgets
- Reusable UI components
- Encapsulated behavior
- Theme-aware rendering

### 5. Central Color System
- `get_diff_colors()` for theme detection
- Consistent colors across features
- Easy theme switching

---

## How to Extend

### Adding New Filters

1. **Add to FileHistoryFilters model:**
```python
class FileHistoryFilters(BaseModel):
    # ... existing fields ...
    new_filter: str | None = Field(None, description="...")
```

2. **Update is_active property:**
```python
@property
def is_active(self) -> bool:
    return (... or self.new_filter is not None)
```

3. **Add UI control in FileHistoryDialog:**
```python
self._new_combo = QComboBox()
# Connect to _on_filter_changed()
```

4. **Handle in GitWrapper.get_file_history():**
```python
if new_filter:
    cmd.extend(["--grep", new_filter])
```

### Adding New Commit Types

1. **Add to CommitType enum:**
```python
class CommitType(str, Enum):
    NEW_TYPE = "new_type"
```

2. **Add icon:**
```python
@property
def icon(self) -> str:
    icons = {
        # ...
        CommitType.NEW_TYPE: "🆕",
    }
```

3. **Add classification in from_message():**
```python
if first_line.startswith("new:"):
    return cls.NEW_TYPE
```

### Adding New Actions

1. **Add button in FileHistoryDialog:**
```python
action_button = QPushButton("New Action")
action_button.clicked.connect(self._on_new_action)
```

2. **Implement handler:**
```python
def _on_new_action(self) -> None:
    entry = self._get_selected_entry()
    if not entry:
        return
    # Perform action...
```

3. **Add to button state management:**
```python
def _update_header_buttons(self) -> None:
    # ... existing logic ...
    if self._action_button:
        self._action_button.setEnabled(condition)
```

---

## Related Features

- **File Compare** (`file-compare.md`) - Compare any two files
- **Directory Compare** (`directory-compare.md`) - Compare entire directories
- **History View** (`history.md`) - Repository commit history
- **Checkout Commit** (`checkout-commit.md`) - Checkout entire commit

---

## Known Issues & Limitations

1. **Binary Files:**
   - History shows commit info but no content preview
   - Diff shows "Binary files differ" message

2. **Very Large Files:**
   - Files with >10,000 commits may be slow
   - Use filters to reduce commit count

3. **Detached HEAD:**
   - Branch info may show "(no branch)" for detached HEAD commits
   - This is expected behavior

4. **Renamed Files:**
   - `--follow` tracks most renames correctly
   - Complex rename chains may have gaps

---

## Maintenance Notes

### Color System
All colors use the central color system (`pygitmerge/ui/merge_editor_components/colors.py`):
- `get_diff_colors()` returns theme-appropriate colors
- `LightDiffColors` for light theme
- `DarkDiffColors` for dark theme

**Colors used:**
- `ADDED_BG`, `DELETED_BG`, `HEADER_BG` - Diff highlighting
- `STATS_ADDED_FG`, `STATS_DELETED_FG` - Timeline stats
- `PIN_ACTIVE_BG`, `PIN_ACTIVE_BORDER` - Pin button
- `PINNED_ITEM_BG`, `PINNED_ITEM_BORDER` - Pinned timeline item

### Font System
Monospace fonts use `get_monospace_font()` from `pygitmerge/ui/font_utils.py`:
- Platform-specific: Consolas (Windows), Menlo (macOS), Monospace (Linux)
- Ensures consistent diff and SHA display

---

## References

- **User Documentation:** [docs/user/features/file-history.md](../user/features/file-history.md)
- **Git Documentation:** `git log --help`, `git show --help`
- **PyQt6 Documentation:** [Qt Documentation](https://doc.qt.io/qt-6/)
- **Pydantic Documentation:** [Pydantic v2](https://docs.pydantic.dev/)

---

*Last Updated: 2026-02-06*
*Architecture Document for v1.1.8*
