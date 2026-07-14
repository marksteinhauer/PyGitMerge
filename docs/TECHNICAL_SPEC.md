# Technical Specification

## Table of Contents
1. [Core Modules API](#core-modules-api)
2. [Data Models Specification](#data-models-specification)
3. [UI Components Specification](#ui-components-specification)
4. [Merge Algorithm Details](#merge-algorithm-details)
5. [Configuration System](#configuration-system)
6. [Error Handling Strategy](#error-handling-strategy)

---

## Core Modules API

### GitWrapper (`pygitmerge/core/git_wrapper.py`)

The central interface to all Git operations using pygit2.

```python
from pathlib import Path
from typing import Optional, List, Dict
import pygit2
from pygitmerge.models import Repository, Branch, Commit, Remote

class GitWrapper:
    """
    High-level wrapper around pygit2 for Git operations.

    All methods raise GitOperationError on failure.
    """

    def __init__(self, repo_path: Path):
        """
        Initialize Git wrapper for a repository.

        Args:
            repo_path: Path to Git repository

        Raises:
            RepositoryNotFoundError: If path is not a Git repository
            InvalidRepositoryError: If repository is corrupted
        """
        self._repo_path = repo_path
        self._repo: pygit2.Repository = pygit2.Repository(str(repo_path))

    # Repository Info
    def get_repository_info(self) -> Repository:
        """Get repository metadata and current state."""

    def is_bare(self) -> bool:
        """Check if repository is bare."""

    def get_head(self) -> Optional[Branch]:
        """Get current HEAD branch (None if detached)."""

    # Branch Operations
    def list_branches(self, local: bool = True, remote: bool = False) -> List[Branch]:
        """
        List branches.

        Args:
            local: Include local branches
            remote: Include remote branches
        """

    def create_branch(self, name: str, start_point: str = "HEAD") -> Branch:
        """
        Create a new branch.

        Args:
            name: Branch name
            start_point: Commit reference to branch from
        """

    def delete_branch(self, name: str, force: bool = False) -> None:
        """Delete a branch."""

    def checkout_branch(self, name: str) -> None:
        """Switch to a branch."""

    def rename_branch(self, old_name: str, new_name: str) -> None:
        """Rename a branch."""

    # Commit Operations
    def get_commit(self, sha: str) -> Commit:
        """Get commit by SHA."""

    def list_commits(
        self,
        branch: Optional[str] = None,
        limit: int = 100,
        skip: int = 0
    ) -> List[Commit]:
        """
        Get commit history.

        Args:
            branch: Branch name (None = current branch)
            limit: Max commits to return
            skip: Number of commits to skip
        """

    def create_commit(
        self,
        message: str,
        author_name: str,
        author_email: str,
        files: Optional[List[Path]] = None
    ) -> Commit:
        """
        Create a new commit.

        Args:
            message: Commit message
            author_name: Author name
            author_email: Author email
            files: Files to stage (None = all staged files)
        """

    # Merge Operations
    def merge(
        self,
        branch: str,
        strategy: str = "recursive"
    ) -> MergeResult:
        """
        Merge a branch into current branch.

        Args:
            branch: Branch to merge
            strategy: Merge strategy (recursive, ours, theirs, octopus)

        Returns:
            MergeResult with conflict information
        """

    def abort_merge(self) -> None:
        """Abort an in-progress merge."""

    def is_merge_in_progress(self) -> bool:
        """Check if a merge is in progress."""

    # Rebase Operations
    def rebase(
        self,
        branch: str,
        onto: Optional[str] = None,
        interactive: bool = False
    ) -> RebaseResult:
        """
        Rebase current branch onto another.

        Args:
            branch: Branch to rebase onto
            onto: Alternative base (for advanced rebasing)
            interactive: Enable interactive rebase
        """

    def rebase_continue(self) -> RebaseResult:
        """Continue rebase after resolving conflicts."""

    def rebase_abort(self) -> None:
        """Abort in-progress rebase."""

    def rebase_skip(self) -> RebaseResult:
        """Skip current commit in rebase."""

    def rebase_interactive(self, onto: str) -> tuple:
        """
        Start interactive rebase preparation.

        Returns:
            Tuple of (commits_to_rebase, base_commit_sha)
        """

    def rebase_execute(self, todo_items: list) -> RebaseResult:
        """
        Execute interactive rebase with todo list.

        Args:
            todo_items: List of RebaseTodoItem with action and commit
                       Actions: pick, reword, edit, squash, fixup, drop
        """

    def is_rebase_in_progress(self) -> bool:
        """Check if a rebase is in progress."""

    def get_rebase_state(self) -> RebaseState:
        """Get current rebase state (current step, total steps, etc.)."""

    # File Operations
    def get_file_content(self, file_path: Path, ref: str = "HEAD") -> str:
        """Get file content at a specific ref."""

    def get_file_content_at_head(self, file_path: Path) -> str:
        """Get file content at HEAD commit."""

    def get_file_content_staged(self, file_path: Path) -> str:
        """Get file content from staging area (index)."""

    def get_file_content_at_branch(self, file_path: Path, branch_name: str) -> str:
        """Get file content at a specific branch."""

    def get_file_content_at_commit(self, file_path: Path, commit_sha: str) -> str:
        """Get file content at a specific commit."""

    def get_file_content_working(self, file_path: Path) -> str:
        """Get file content from working directory."""

    def get_file_history(self, file_path: Path, limit: int = 20) -> List[Commit]:
        """Get commits that modified a specific file."""

    def get_commit_files(self, commit_sha: str) -> List[Dict[str, str]]:
        """
        Get list of files changed in a commit.

        Returns:
            List of dicts with 'path' and 'status' (M/A/D/R) keys
        """

    def is_file_staged(self, file_path: Path) -> bool:
        """Check if a file has staged changes."""

    def get_file_diff(
        self,
        file_path: Path,
        ref1: str = "HEAD",
        ref2: Optional[str] = None
    ) -> str:
        """
        Get diff for a file.

        Args:
            file_path: File to diff
            ref1: First reference (e.g., "HEAD")
            ref2: Second reference (None = working directory)
        """

    def stage_file(self, file_path: Path) -> None:
        """Stage a file for commit."""

    def unstage_file(self, file_path: Path) -> None:
        """Unstage a file."""

    def get_status(self) -> Dict[Path, FileStatus]:
        """Get repository status (modified, added, deleted files)."""

    # Conflict Handling
    def get_conflicted_files(self) -> List[Path]:
        """Get list of files with merge conflicts."""

    def get_conflict_content(self, file_path: Path) -> ConflictContent:
        """
        Get conflict markers and content for a file.

        Returns:
            ConflictContent with base, ours, theirs versions
        """

    def resolve_conflict(self, file_path: Path, content: str) -> None:
        """Mark conflict as resolved with provided content."""

    def stage_resolved_file(self, file_path: Path) -> None:
        """Stage a resolved conflict file (marks conflict as resolved)."""

    def restore_conflict(self, file_path: Path) -> None:
        """
        Restore a file to its conflicted state.

        Uses `git checkout --conflict=merge` to restore conflict markers.
        Only works during an active merge.
        """

    def file_has_conflict_markers(self, file_path: Path) -> bool:
        """
        Check if a file contains Git conflict markers.

        Detects <<<<<<<, =======, and >>>>>>> markers.
        Useful for warning users before staging unresolved conflicts.
        """

    # Remote Operations
    def list_remotes(self) -> List[Remote]:
        """List configured remotes."""

    def fetch(self, remote: str = "origin") -> None:
        """Fetch from remote."""

    def pull(self, remote: str = "origin", branch: Optional[str] = None) -> None:
        """Pull from remote."""

    def push(
        self,
        remote: str = "origin",
        branch: Optional[str] = None,
        force: bool = False
    ) -> None:
        """Push to remote."""

    # Advanced Operations
    def cherry_pick(self, commit_sha: str) -> CherryPickResult:
        """Cherry-pick a commit."""

    def stash_save(self, message: Optional[str] = None) -> None:
        """Save changes to stash."""

    def stash_pop(self) -> None:
        """Apply and remove latest stash."""

    def stash_list(self) -> List[Stash]:
        """List stashes."""

    def get_blame(self, file_path: Path) -> List[BlameLine]:
        """Get blame information for a file."""

    def get_reflog(self, limit: int = 50) -> List[ReflogEntry]:
        """Get reflog entries."""


class MergeResult:
    """Result of a merge operation."""
    success: bool
    conflicts: List[Path]
    message: Optional[str]


class RebaseResult:
    """Result of a rebase operation."""
    success: bool
    completed: bool  # False if conflicts need resolution
    current_commit: Optional[str]
    remaining_commits: int
    conflicts: List[Path]


class ConflictContent:
    """Conflict content for a single file."""
    file_path: Path
    base: Optional[str]  # Common ancestor version
    ours: str            # Current branch version
    theirs: str          # Merging branch version
    markers: str         # Raw conflict markers from file


class FileStatus(Enum):
    """Git file status."""
    UNMODIFIED = "unmodified"
    MODIFIED = "modified"
    ADDED = "added"
    DELETED = "deleted"
    RENAMED = "renamed"
    COPIED = "copied"
    UNTRACKED = "untracked"
    IGNORED = "ignored"
    CONFLICTED = "conflicted"
```

---

### ConflictResolver (`pygitmerge/core/conflict_resolver.py`)

The core merge conflict resolution engine.

```python
from enum import Enum
from typing import List, Optional
from pathlib import Path

class ResolutionStrategy(Enum):
    """Strategies for conflict resolution."""
    TAKE_OURS = "ours"       # Take our version
    TAKE_THEIRS = "theirs"   # Take their version
    TAKE_BOTH = "both"       # Concatenate both
    MANUAL = "manual"        # User manually resolved
    AUTO = "auto"            # Automatically resolved


class ConflictMarker:
    """A single conflict region within a file."""
    start_line: int
    end_line: int
    base_content: List[str]   # Lines between |||||||
    ours_content: List[str]   # Lines between <<<<<<< and |||||||
    theirs_content: List[str] # Lines between ||||||| and >>>>>>>
    resolved: bool
    resolution: Optional[List[str]]  # Resolved content
    strategy: Optional[ResolutionStrategy]


class ConflictResolver:
    """
    Parse and resolve merge conflicts.
    """

    @staticmethod
    def parse_conflict_file(content: str) -> List[ConflictMarker]:
        """
        Parse a file with conflict markers into structured conflicts.

        Args:
            content: File content with Git conflict markers

        Returns:
            List of ConflictMarker objects

        Example:
            <<<<<<< HEAD
            our changes
            ||||||| base
            original
            =======
            their changes
            >>>>>>> branch
        """
        markers = []
        lines = content.splitlines()
        i = 0

        while i < len(lines):
            if lines[i].startswith("<<<<<<<"):
                marker = ConflictResolver._parse_single_conflict(lines, i)
                markers.append(marker)
                i = marker.end_line + 1
            else:
                i += 1

        return markers

    @staticmethod
    def _parse_single_conflict(lines: List[str], start: int) -> ConflictMarker:
        """Parse a single conflict region."""
        # Implementation parses <<<, |||, ===, >>> markers
        pass

    @staticmethod
    def auto_resolve_trivial(markers: List[ConflictMarker]) -> List[ConflictMarker]:
        """
        Automatically resolve trivial conflicts.

        Trivial conflicts:
        - One side identical to base (take other side)
        - Both sides identical (take either)
        - Only whitespace differences
        """
        for marker in markers:
            if not marker.resolved:
                if ConflictResolver._is_trivial(marker):
                    marker.resolution = ConflictResolver._resolve_trivial(marker)
                    marker.resolved = True
                    marker.strategy = ResolutionStrategy.AUTO
        return markers

    @staticmethod
    def resolve_conflict(
        marker: ConflictMarker,
        strategy: ResolutionStrategy,
        custom_content: Optional[List[str]] = None
    ) -> ConflictMarker:
        """
        Resolve a conflict with given strategy.

        Args:
            marker: Conflict to resolve
            strategy: Resolution strategy
            custom_content: Custom content for MANUAL strategy
        """
        if strategy == ResolutionStrategy.TAKE_OURS:
            marker.resolution = marker.ours_content
        elif strategy == ResolutionStrategy.TAKE_THEIRS:
            marker.resolution = marker.theirs_content
        elif strategy == ResolutionStrategy.TAKE_BOTH:
            marker.resolution = marker.ours_content + marker.theirs_content
        elif strategy == ResolutionStrategy.MANUAL:
            marker.resolution = custom_content

        marker.resolved = True
        marker.strategy = strategy
        return marker

    @staticmethod
    def reconstruct_file(
        original_lines: List[str],
        markers: List[ConflictMarker]
    ) -> str:
        """
        Reconstruct file with resolved conflicts.

        Args:
            original_lines: Original file lines with markers
            markers: Resolved conflict markers

        Returns:
            Reconstructed file content
        """
        result = []
        last_end = 0

        for marker in markers:
            # Add lines before conflict
            result.extend(original_lines[last_end:marker.start_line])
            # Add resolution
            result.extend(marker.resolution)
            last_end = marker.end_line + 1

        # Add remaining lines
        result.extend(original_lines[last_end:])

        return "\n".join(result)

    @staticmethod
    def _is_trivial(marker: ConflictMarker) -> bool:
        """Check if conflict is trivially resolvable."""
        # Check if one side == base
        if marker.ours_content == marker.base_content:
            return True
        if marker.theirs_content == marker.base_content:
            return True
        # Check if both sides identical
        if marker.ours_content == marker.theirs_content:
            return True
        return False

    @staticmethod
    def _resolve_trivial(marker: ConflictMarker) -> List[str]:
        """Resolve a trivial conflict."""
        if marker.ours_content == marker.base_content:
            return marker.theirs_content
        if marker.theirs_content == marker.base_content:
            return marker.ours_content
        # Both identical
        return marker.ours_content
```

---

### DiffEngine (`pygitmerge/core/diff_engine.py`)

Generate and analyze diffs.

```python
from typing import List, Tuple
from enum import Enum

class DiffAlgorithm(Enum):
    """Available diff algorithms."""
    MYERS = "myers"
    PATIENCE = "patience"
    HISTOGRAM = "histogram"


class DiffHunk:
    """A continuous block of changes."""
    old_start: int
    old_count: int
    new_start: int
    new_count: int
    lines: List[DiffLine]


class DiffLine:
    """A single line in a diff."""
    line_type: str  # '+', '-', ' ' (context)
    content: str
    old_line_num: Optional[int]
    new_line_num: Optional[int]


class DiffEngine:
    """Generate and analyze diffs."""

    def __init__(self, algorithm: DiffAlgorithm = DiffAlgorithm.MYERS):
        self.algorithm = algorithm

    def diff_texts(self, text1: str, text2: str) -> List[DiffHunk]:
        """
        Generate diff between two texts.

        Args:
            text1: Original text
            text2: Modified text

        Returns:
            List of diff hunks
        """
        pass

    def diff_words(self, line1: str, line2: str) -> List[Tuple[str, str]]:
        """
        Word-level diff within a line (for inline changes).

        Returns:
            List of (word, change_type) tuples
            change_type: 'add', 'remove', 'unchanged'
        """
        pass

    def get_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between texts (0.0 to 1.0).

        Useful for rename detection.
        """
        pass

    def apply_patch(self, original: str, hunks: List[DiffHunk]) -> str:
        """Apply diff hunks to original text."""
        pass
```

---

## Data Models Specification

### Repository Model

```python
from pydantic import BaseModel, Field
from pathlib import Path
from typing import List, Optional
from datetime import datetime

class Author(BaseModel):
    """Git author/committer information."""
    name: str
    email: str
    timestamp: datetime


class Commit(BaseModel):
    """A Git commit."""
    sha: str = Field(..., min_length=40, max_length=40)
    short_sha: str = Field(..., min_length=7, max_length=7)
    author: Author
    committer: Author
    message: str
    message_short: str  # First line of message
    parents: List[str] = Field(default_factory=list)
    tree_sha: str

    @property
    def is_merge(self) -> bool:
        """Check if commit is a merge commit."""
        return len(self.parents) > 1


class Branch(BaseModel):
    """A Git branch."""
    name: str
    full_name: str  # refs/heads/main
    is_head: bool = False
    is_remote: bool = False
    remote_name: Optional[str] = None
    upstream: Optional[str] = None
    commit: Commit
    ahead: int = 0  # Commits ahead of upstream
    behind: int = 0  # Commits behind upstream

    @property
    def tracking_status(self) -> str:
        """Get tracking status string (e.g., '↑3 ↓2')."""
        if not self.upstream:
            return ""
        parts = []
        if self.ahead > 0:
            parts.append(f"↑{self.ahead}")
        if self.behind > 0:
            parts.append(f"↓{self.behind}")
        return " ".join(parts)


class Remote(BaseModel):
    """A Git remote."""
    name: str
    url: str
    fetch_url: str
    push_url: str

    @property
    def is_github(self) -> bool:
        return "github.com" in self.url

    @property
    def is_gitlab(self) -> bool:
        return "gitlab.com" in self.url


class Stash(BaseModel):
    """A stash entry."""
    index: int
    message: str
    commit: Commit


class ReflogEntry(BaseModel):
    """A reflog entry."""
    sha: str
    message: str
    timestamp: datetime


class Repository(BaseModel):
    """A Git repository."""
    path: Path
    name: str
    current_branch: Optional[Branch] = None
    branches: List[Branch] = Field(default_factory=list)
    remotes: List[Remote] = Field(default_factory=list)
    is_bare: bool = False
    head_detached: bool = False
    work_dir: Optional[Path] = None

    @property
    def has_remotes(self) -> bool:
        return len(self.remotes) > 0

    @property
    def default_remote(self) -> Optional[Remote]:
        """Get 'origin' or first remote."""
        for remote in self.remotes:
            if remote.name == "origin":
                return remote
        return self.remotes[0] if self.remotes else None
```

### Conflict Models

```python
from enum import Enum
from typing import Optional, List

class ConflictType(Enum):
    """Type of merge conflict."""
    CONTENT = "content"      # File content differs
    RENAME = "rename"        # File renamed in both branches
    DELETE_MODIFY = "delete_modify"  # Deleted in one, modified in other
    MODIFY_DELETE = "modify_delete"  # Modified in one, deleted in other
    MODE = "mode"            # File mode changed
    BOTH_ADDED = "both_added"  # Same file added in both branches


class Conflict(BaseModel):
    """A merge conflict."""
    file_path: Path
    conflict_type: ConflictType
    base_content: Optional[str] = None
    our_content: Optional[str] = None
    their_content: Optional[str] = None
    markers: List[ConflictMarker] = Field(default_factory=list)
    resolved: bool = False
    resolution: Optional[str] = None
    resolution_strategy: Optional[ResolutionStrategy] = None

    @property
    def has_markers(self) -> bool:
        return len(self.markers) > 0

    @property
    def all_markers_resolved(self) -> bool:
        return all(m.resolved for m in self.markers)


class MergeStatus(Enum):
    """Status of merge operation."""
    IDLE = "idle"
    MERGING = "merging"
    RESOLVING = "resolving"
    STAGING = "staging"
    COMMITTING = "committing"
    COMPLETED = "completed"
    ABORTED = "aborted"
    FAILED = "failed"


class MergeState(BaseModel):
    """State of an ongoing merge."""
    status: MergeStatus = MergeStatus.IDLE
    source_branch: Optional[str] = None
    target_branch: Optional[str] = None
    merge_base_sha: Optional[str] = None
    conflicts: List[Conflict] = Field(default_factory=list)
    merge_commit_sha: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    @property
    def total_conflicts(self) -> int:
        return len(self.conflicts)

    @property
    def resolved_conflicts(self) -> int:
        return sum(1 for c in self.conflicts if c.resolved)

    @property
    def remaining_conflicts(self) -> int:
        return self.total_conflicts - self.resolved_conflicts

    @property
    def all_resolved(self) -> bool:
        return self.remaining_conflicts == 0
```

---

## UI Components Specification

### MergeEditor Widget

```python
from PyQt6.QtWidgets import QWidget, QSplitter, QTextEdit, QVBoxLayout
from PyQt6.QtCore import pyqtSignal

class MergeEditor(QWidget):
    """
    Three-panel merge conflict editor.

    Signals:
        conflict_resolved: Emitted when a conflict is resolved
        all_resolved: Emitted when all conflicts are resolved
        navigation_changed: Emitted when navigating between conflicts
    """

    conflict_resolved = pyqtSignal(int)  # conflict index
    all_resolved = pyqtSignal()
    navigation_changed = pyqtSignal(int, int)  # current, total

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._current_conflict = 0
        self._conflicts: List[Conflict] = []

    def _setup_ui(self):
        """Setup three-panel layout."""
        layout = QVBoxLayout(self)

        # Toolbar with actions
        self.toolbar = MergeToolbar()
        layout.addWidget(self.toolbar)

        # Three-panel splitter
        self.splitter = QSplitter()

        self.left_panel = CodePanel("Ours")
        self.middle_panel = CodePanel("Result", editable=True)
        self.right_panel = CodePanel("Theirs")

        self.splitter.addWidget(self.left_panel)
        self.splitter.addWidget(self.middle_panel)
        self.splitter.addWidget(self.right_panel)

        # Minimap
        self.minimap = ConflictMinimap()

        layout.addWidget(self.splitter)

        # Connect signals
        self.toolbar.take_left.connect(self._take_left)
        self.toolbar.take_right.connect(self._take_right)
        self.toolbar.take_both.connect(self._take_both)
        self.toolbar.next_conflict.connect(self._next_conflict)
        self.toolbar.prev_conflict.connect(self._prev_conflict)

    def load_conflict(self, conflict: Conflict):
        """Load a conflict into the editor."""
        self._conflicts = [conflict]
        self._current_conflict = 0
        self._display_conflict(conflict)

    def load_file_conflicts(self, file_path: Path, conflicts: List[Conflict]):
        """Load all conflicts for a file."""
        self._conflicts = conflicts
        self._current_conflict = 0
        if conflicts:
            self._display_conflict(conflicts[0])

    def _display_conflict(self, conflict: Conflict):
        """Display conflict in panels."""
        self.left_panel.set_text(conflict.our_content or "")
        self.middle_panel.set_text(conflict.resolution or conflict.our_content or "")
        self.right_panel.set_text(conflict.their_content or "")

        # Highlight conflict regions
        if conflict.markers:
            marker = conflict.markers[self._current_conflict]
            self._highlight_region(marker)

    def _take_left(self):
        """Take left (ours) version for current conflict."""
        if not self._conflicts:
            return
        conflict = self._conflicts[self._current_conflict]
        marker = conflict.markers[0]  # Simplification
        ConflictResolver.resolve_conflict(
            marker,
            ResolutionStrategy.TAKE_OURS
        )
        self.middle_panel.set_text(marker.resolution)
        self.conflict_resolved.emit(self._current_conflict)
        self._check_all_resolved()

    def _take_right(self):
        """Take right (theirs) version for current conflict."""
        # Similar to _take_left
        pass

    def _take_both(self):
        """Take both versions (concatenate)."""
        # Similar to _take_left
        pass

    def _next_conflict(self):
        """Navigate to next conflict."""
        if self._current_conflict < len(self._conflicts) - 1:
            self._current_conflict += 1
            self._display_conflict(self._conflicts[self._current_conflict])
            self.navigation_changed.emit(
                self._current_conflict + 1,
                len(self._conflicts)
            )

    def _prev_conflict(self):
        """Navigate to previous conflict."""
        if self._current_conflict > 0:
            self._current_conflict -= 1
            self._display_conflict(self._conflicts[self._current_conflict])
            self.navigation_changed.emit(
                self._current_conflict + 1,
                len(self._conflicts)
            )

    def _check_all_resolved(self):
        """Check if all conflicts are resolved."""
        if all(c.resolved for c in self._conflicts):
            self.all_resolved.emit()


class CodePanel(QTextEdit):
    """Text editor panel with syntax highlighting."""

    def __init__(self, title: str, editable: bool = False):
        super().__init__()
        self.title = title
        self.setReadOnly(not editable)
        self._setup_highlighter()

    def _setup_highlighter(self):
        """Setup Pygments-based syntax highlighter."""
        # TODO: Implement custom QSyntaxHighlighter using Pygments
        pass

    def set_text(self, text: str):
        """Set text content."""
        self.setPlainText(text)

    def highlight_lines(self, start: int, end: int, color: str):
        """Highlight line range."""
        # TODO: Use QTextCharFormat to highlight
        pass


class MergeToolbar(QWidget):
    """Toolbar with merge actions."""

    take_left = pyqtSignal()
    take_right = pyqtSignal()
    take_both = pyqtSignal()
    next_conflict = pyqtSignal()
    prev_conflict = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        """Create toolbar buttons."""
        # TODO: Create QPushButtons with icons and shortcuts
        pass


class ConflictMinimap(QWidget):
    """Visual minimap showing conflict locations."""

    def __init__(self):
        super().__init__()
        self.setFixedWidth(60)

    def set_conflicts(self, conflicts: List[ConflictMarker]):
        """Update minimap with conflict locations."""
        self._conflicts = conflicts
        self.update()  # Trigger repaint

    def paintEvent(self, event):
        """Custom paint for minimap."""
        # TODO: Draw conflict indicators
        pass
```

### FileMergeDialog

```python
from pathlib import Path
from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QRadioButton
from pygitmerge.ui.base_dialog import BaseDialog

class FileMergeDialog(BaseDialog):
    """
    Dialog for selecting two files to merge.

    Allows users to merge any two files (not just Git conflicts).
    Supports both 2-way and optional 3-way merge with base file.

    Signals:
        None (uses standard QDialog.accept/reject)
    """

    def __init__(
        self,
        git_wrapper: GitWrapper | None = None,
        left_file: str | Path | None = None,
        right_file: str | Path | None = None,
        parent: QWidget | None = None,
    ):
        """
        Initialize file merge dialog.

        Args:
            git_wrapper: Optional GitWrapper for repository context
            left_file: Optional pre-filled left file path
            right_file: Optional pre-filled right file path
            parent: Optional parent widget
        """
        pass

    def get_file_paths(self) -> tuple[Path, Path, Path | None]:
        """
        Get the selected file paths after dialog acceptance.

        Returns:
            Tuple of (left_path, right_path, base_path)
            base_path is None for 2-way merge
        """
        pass
```

**Usage Example:**
```python
# Open dialog
dialog = FileMergeDialog(git_wrapper, left_file="config.json")
if dialog.exec() == QDialog.DialogCode.Accepted:
    left, right, base = dialog.get_file_paths()

    # Open merge editor
    merge_editor = MergeEditor()
    merge_editor.load_from_files(str(left), str(right), str(base) if base else None)
    merge_editor.show()
```

**Features:**
- File picker with browse buttons for left/right/base files
- Swap button (⇄) to exchange left and right files
- Radio buttons for 2-Way vs 3-Way merge strategy
- Base file picker (conditional - only enabled for 3-way merge)
- Validates files exist before accepting
- Supports both absolute and relative paths (relative to repo root)
- Pre-fill capability when opened from context menu

### MergeResultDialog

```python
from pathlib import Path
from PyQt6.QtWidgets import QDialog, QRadioButton, QLineEdit, QPlainTextEdit, QCheckBox
from pygitmerge.ui.base_dialog import BaseDialog

class MergeResultDialog(BaseDialog):
    """
    Dialog for saving merged result with destination options.

    Provides four save destinations:
    - Overwrite left file
    - Overwrite right file
    - Save to new file
    - Copy to clipboard

    Includes backup option and preview pane.
    """

    def __init__(
        self,
        result_content: str,
        left_path: Path,
        right_path: Path,
        parent: QWidget | None = None,
    ):
        """
        Initialize merge result dialog.

        Args:
            result_content: The merged result content
            left_path: Path to left file
            right_path: Path to right file
            parent: Optional parent widget
        """
        pass

    def get_destination(self) -> str:
        """
        Get selected destination type.

        Returns:
            One of: "overwrite_left", "overwrite_right", "new_file", "clipboard"
        """
        pass

    def get_new_file_path(self) -> Path | None:
        """
        Get the new file path if "new_file" destination was selected.

        Returns:
            Path to new file, or None if different destination
        """
        pass
```

**Usage Example:**
```python
# Get merged result from MergeEditor
result_content = merge_editor.get_result_content()

# Show save dialog
save_dialog = MergeResultDialog(result_content, left_path, right_path)
if save_dialog.exec() == QDialog.DialogCode.Accepted:
    destination = save_dialog.get_destination()

    if destination == "new_file":
        new_path = save_dialog.get_new_file_path()
        print(f"Saved to: {new_path}")
    elif destination == "clipboard":
        print("Result copied to clipboard")
    else:
        print(f"Overwritten: {destination}")
```

**Features:**
- Four destination options via radio buttons
- Backup checkbox (enabled for overwrite options)
- Preview pane showing first 20 lines of result
- Statistics display (total lines, total characters)
- File browser for "new file" destination
- Automatic backup creation with timestamp format
- Clipboard integration for quick sharing
- Overwrite confirmation when new file already exists

### MergeEditor.load_from_files()

```python
class MergeEditor(QWidget):
    """Extended MergeEditor with support for arbitrary file loading."""

    def load_from_files(
        self,
        left_path: str,
        right_path: str,
        base_path: str | None = None,
    ):
        """
        Load files directly from disk for merging (non-Git files).

        Unlike load_conflict_file(), this method loads plain files without
        git conflict markers and performs a 3-way merge.

        Args:
            left_path: Path to left file (incoming version)
            right_path: Path to right file (current version)
            base_path: Optional path to base file (common ancestor)

        Raises:
            FileNotFoundError: If any file doesn't exist
            UnicodeDecodeError: If file encoding is not UTF-8
        """
        pass
```

**Usage Example:**
```python
# Load arbitrary files into merge editor
merge_editor = MergeEditor()
merge_editor.load_from_files(
    left_path="/path/to/config1.json",
    right_path="/path/to/config2.json",
    base_path="/path/to/config_base.json"  # Optional
)

# Files are merged automatically, conflicts shown in UI
# User resolves conflicts using Accept Left/Right buttons
# Result is available via get_result_content()
```

**Behavior:**
- Reads files using UTF-8 encoding
- Performs automatic 3-way merge if base_path provided
- Falls back to 2-way merge if base_path is None
- Sets panel labels to filenames (e.g., "Left: config1.json")
- Applies syntax highlighting based on file extension
- Calculates diffs asynchronously for large files (>1000 lines)
- Hides base panel for 2-way merge
- No conflict markers in input files (unlike Git conflicts)

### FileCompareDialog

```python
from pathlib import Path
from PyQt6.QtWidgets import QDialog, QCheckBox, QComboBox, QListWidget
from pygitmerge.ui.base_dialog import BaseDialog

class FileCompareDialog(BaseDialog):
    """
    Dialog for comparing two files with ignore options.

    Provides file selection UI, ignore options (whitespace, case, comments),
    syntax highlighting selection, and recent comparisons list.
    """

    def __init__(
        self,
        git_wrapper: GitWrapper | None,
        left_file: str | Path | None = None,
        right_file: str | Path | None = None,
        parent: QWidget | None = None,
    ):
        """
        Initialize the file compare dialog.

        Args:
            git_wrapper: GitWrapper instance (can be None for non-repo files)
            left_file: Optional pre-filled left file path
            right_file: Optional pre-filled right file path
            parent: Optional parent widget
        """
        pass

    def get_comparison_options(self) -> dict:
        """
        Get the selected comparison options.

        Returns:
            Dictionary with keys:
                - ignore_whitespace: bool
                - ignore_case: bool
                - ignore_comments: bool
                - syntax_mode: str (e.g., "Auto-detect", "Python", "JavaScript")
        """
        pass

    def get_file_paths(self) -> tuple[Path, Path]:
        """
        Get the selected file paths.

        Returns:
            Tuple of (left_path, right_path) as Path objects
        """
        pass
```

**Usage Example:**
```python
from pygitmerge.ui.file_compare_dialog import FileCompareDialog

# Open file compare dialog
dialog = FileCompareDialog(
    git_wrapper=git_wrapper,
    left_file="src/main.py",
    right_file="src/main_backup.py"
)

if dialog.exec() == QDialog.DialogCode.Accepted:
    left_path, right_path = dialog.get_file_paths()
    options = dialog.get_comparison_options()

    # Options are used internally by _on_compare()
    # which opens UnifiedDiffDialog with preprocessed content
```

**Features:**
- File selection with browse buttons and swap button
- Ignore options: whitespace, case, comments
- Syntax highlighting dropdown (25+ languages)
- Recent comparisons list (last 10 comparisons)
  - Single-click loads files
  - Double-click loads and compares
  - Persisted via QSettings
- Opens UnifiedDiffDialog with preprocessed content
- Language auto-detection for comment removal
- Binary file detection and error handling
- Relative path support for repository files

**Integration:**
- Accessible via **Tools → Compare Files...** (`Ctrl+Shift+C`)
- Context menu: Right-click file → **Compare with Another File...**
- Uses `diff_preprocessing.py` for ignore options
- Opens `UnifiedDiffDialog` for side-by-side view

### DirectoryCompareDialog

```python
from pathlib import Path
from PyQt6.QtWidgets import QDialog, QTreeWidget, QCheckBox
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.core.directory_compare import FileComparisonResult, FileStatus

class DirectoryCompareDialog(BaseDialog):
    """
    Dialog for comparing directory trees with recursive scanning.

    Provides directory selection, recursive file comparison with hash-based
    equality checking, tree view with status icons, filtering, statistics,
    and file operations (view diff, copy to left/right).
    """

    def __init__(
        self,
        git_wrapper: GitWrapper | None,
        left_dir: str | Path | None = None,
        right_dir: str | Path | None = None,
        parent: QWidget | None = None,
    ):
        """
        Initialize the directory compare dialog.

        Args:
            git_wrapper: GitWrapper instance (can be None)
            left_dir: Optional pre-filled left directory path
            right_dir: Optional pre-filled right directory path
            parent: Optional parent widget
        """
        pass

    def _scan_directories(self) -> None:
        """
        Scan and compare directories recursively.

        Uses pygitmerge.core.directory_compare.compare_directories()
        to perform hash-based comparison of all files.
        """
        pass

    def _view_diff(self, result: FileComparisonResult) -> None:
        """
        Open diff view for a file comparison result.

        Opens FileCompareDialog with ignore options, which then opens
        UnifiedDiffDialog with preprocessed content.

        Args:
            result: FileComparisonResult with left_path and right_path
        """
        pass

    def _copy_file(self, source: Path, target: Path) -> None:
        """
        Copy file from source to target.

        Args:
            source: Source file path
            target: Target file path (including filename)
        """
        pass
```

**Usage Example:**
```python
from pygitmerge.ui.directory_compare_dialog import DirectoryCompareDialog

# Open directory compare dialog
dialog = DirectoryCompareDialog(
    git_wrapper=None,
    left_dir="/path/to/backup",
    right_dir="/path/to/current"
)

dialog.exec()
# User interacts with tree view, filters, and actions within the dialog
```

**Features:**
- Directory selection with browse buttons and swap button
- Recursive directory scanning with progress indicator
- Hash-based file comparison (MD5) for accurate equality
- Tree view with status icons:
  - ✓ Identical (green) - Files have matching content hashes
  - ≠ Modified (yellow) - Files differ in content
  - ← Only Left (blue) - File exists only in left directory
  - → Only Right (blue) - File exists only in right directory
- Filter panel: Show Identical/Modified/Only-Left/Only-Right
- Statistics footer: Total files, Identical, Modified, Only Left, Only Right
- Context menu actions:
  - **View Diff**: Opens FileCompareDialog with ignore options
  - **Copy to Right**: Copies left file to right directory
  - **Copy to Left**: Copies right file to left directory
- Full directory structure displayed
- Recursive subdirectory support
- Binary file detection

**Integration:**
- Accessible via **Tools → Compare Directories...** (`Ctrl+Shift+D`)
- Uses `pygitmerge.core.directory_compare` for scanning
- Opens `FileCompareDialog` for individual file diffs
- File operations use `shutil` for copying

**Core Module: directory_compare.py**

```python
from pathlib import Path
from enum import Enum
from dataclasses import dataclass
import hashlib

class FileStatus(Enum):
    """Status of file comparison."""
    IDENTICAL = "identical"
    MODIFIED = "modified"
    ONLY_LEFT = "only_left"
    ONLY_RIGHT = "only_right"

@dataclass
class FileComparisonResult:
    """Result of comparing a single file."""
    relative_path: Path
    status: FileStatus
    left_path: Path | None
    right_path: Path | None
    left_size: int | None
    right_size: int | None

def compare_directories(
    left_dir: Path,
    right_dir: Path,
    ignore_patterns: list[str] | None = None
) -> list[FileComparisonResult]:
    """
    Compare two directory trees recursively.

    Args:
        left_dir: Path to left directory
        right_dir: Path to right directory
        ignore_patterns: Optional list of glob patterns to ignore (e.g., ["*.pyc", ".git"])

    Returns:
        List of FileComparisonResult for all files found

    Uses MD5 hashing to compare file contents efficiently.
    """
    pass
```

**Core Module: diff_preprocessing.py**

```python
def preprocess_for_diff(
    content: str,
    ignore_whitespace: bool = False,
    ignore_case: bool = False,
    ignore_comments: bool = False,
    language: str | None = None,
) -> str:
    """
    Preprocess file content for diff with ignore options.

    Args:
        content: Original file content
        ignore_whitespace: If True, normalize all whitespace
        ignore_case: If True, convert to lowercase
        ignore_comments: If True, remove comment-only lines
        language: Programming language for comment detection (auto-detected if None)

    Returns:
        Preprocessed content as string

    Supported languages: Python, JavaScript, TypeScript, C++, C, Java, Go,
    Rust, PHP, Ruby, Perl, Shell, HTML, XML, CSS, SQL, Lua, MATLAB, R (25+ total)
    """
    pass

def detect_language_from_filename(filename: str) -> str | None:
    """
    Detect programming language from filename extension.

    Args:
        filename: File name or path

    Returns:
        Language name or None if unknown

    Example:
        >>> detect_language_from_filename("main.py")
        "python"
        >>> detect_language_from_filename("app.js")
        "javascript"
    """
    pass
```

---

## File Operations API

### Backup Functions

```python
from pathlib import Path
from datetime import datetime
import shutil

def create_backup(file_path: Path | str) -> Path:
    """
    Create a backup of a file before overwriting.

    Args:
        file_path: Path to the file to backup

    Returns:
        Path to the created backup file

    Raises:
        FileNotFoundError: If the source file does not exist
        PermissionError: If backup cannot be created due to permissions

    Example:
        >>> backup_path = create_backup("/path/to/config.json")
        >>> # Creates: /path/to/config.json.backup-20260203-143052
    """
    pass
```

**Backup Format:**
- Pattern: `{filename}.{extension}.backup-{timestamp}`
- Timestamp format: `YYYYMMDD-HHMMSS`
- Example: `config.json.backup-20260203-143052`
- Uses `shutil.copy2()` to preserve file metadata

**Usage Example:**
```python
from pygitmerge.core.file_operations import create_backup

# Create backup before overwriting
original_file = Path("important_config.json")
backup_path = create_backup(original_file)
print(f"Backup created: {backup_path}")

# Now safe to overwrite original
original_file.write_text(merged_content, encoding="utf-8")
```

---

## Merge Algorithm Details

### 3-Way Merge Algorithm

```python
def three_way_merge(base: str, ours: str, theirs: str) -> MergeResult:
    """
    Perform 3-way merge.

    Algorithm:
    1. Compute diff(base, ours) -> changes_ours
    2. Compute diff(base, theirs) -> changes_theirs
    3. For each line:
       - If both unchanged: keep base
       - If only ours changed: take ours
       - If only theirs changed: take theirs
       - If both changed differently: CONFLICT
       - If both changed identically: take change

    Returns:
        MergeResult with merged content or conflicts
    """
    base_lines = base.splitlines()
    our_lines = ours.splitlines()
    their_lines = theirs.splitlines()

    # Compute line-by-line changes
    ours_changes = compute_changes(base_lines, our_lines)
    theirs_changes = compute_changes(base_lines, their_lines)

    result = []
    conflicts = []

    for line_num in range(len(base_lines)):
        our_change = ours_changes.get(line_num)
        their_change = theirs_changes.get(line_num)

        if not our_change and not their_change:
            # Both unchanged
            result.append(base_lines[line_num])
        elif our_change and not their_change:
            # Only we changed
            result.append(our_lines[line_num])
        elif their_change and not our_change:
            # Only they changed
            result.append(their_lines[line_num])
        elif our_change == their_change:
            # Both changed identically
            result.append(our_lines[line_num])
        else:
            # CONFLICT
            conflict = create_conflict(
                line_num,
                base_lines[line_num],
                our_lines[line_num],
                their_lines[line_num]
            )
            conflicts.append(conflict)
            result.append(format_conflict_markers(conflict))

    return MergeResult(
        success=len(conflicts) == 0,
        content="\n".join(result),
        conflicts=conflicts
    )
```

---

## Configuration System

```python
from pydantic_settings import BaseSettings
from pathlib import Path

class AppConfig(BaseSettings):
    """Application configuration."""

    # General
    theme: str = "dark"
    language: str = "en"

    # Editor
    font_family: str = "JetBrains Mono"
    font_size: int = 12
    tab_width: int = 4
    show_line_numbers: bool = True

    # Merge
    diff_algorithm: DiffAlgorithm = DiffAlgorithm.MYERS
    auto_resolve_trivial: bool = True
    syntax_highlighting: bool = True

    # Git
    default_branch_name: str = "main"
    author_name: str = ""
    author_email: str = ""

    # UI
    window_width: int = 1400
    window_height: int = 900
    splitter_ratio: List[int] = [1, 2, 1]  # left:middle:right

    class Config:
        env_file = ".env"
        env_prefix = "PYGITMERGE_"


def load_config() -> AppConfig:
    """Load configuration from file and environment."""
    config_path = Path.home() / ".config" / "pygitmerge" / "config.yaml"
    if config_path.exists():
        import yaml
        with open(config_path) as f:
            data = yaml.safe_load(f)
        return AppConfig(**data)
    return AppConfig()
```

---

## Error Handling Strategy

```python
class PyGitMergeError(Exception):
    """Base exception for all PyGitMerge errors."""
    pass


class RepositoryError(PyGitMergeError):
    """Repository-related errors."""
    pass


class RepositoryNotFoundError(RepositoryError):
    """Repository not found at path."""
    pass


class InvalidRepositoryError(RepositoryError):
    """Repository is corrupted or invalid."""
    pass


class GitOperationError(PyGitMergeError):
    """Git operation failed."""
    def __init__(self, operation: str, details: str):
        self.operation = operation
        self.details = details
        super().__init__(f"{operation} failed: {details}")


class MergeConflictError(PyGitMergeError):
    """Merge resulted in conflicts."""
    def __init__(self, conflicts: List[Path]):
        self.conflicts = conflicts
        super().__init__(f"{len(conflicts)} files with conflicts")


class ConfigurationError(PyGitMergeError):
    """Configuration error."""
    pass


# Error handling in UI
def handle_error(error: Exception, parent_widget: QWidget):
    """Display error to user in UI."""
    from PyQt6.QtWidgets import QMessageBox

    if isinstance(error, RepositoryNotFoundError):
        QMessageBox.critical(
            parent_widget,
            "Repository Not Found",
            f"No Git repository found at specified path."
        )
    elif isinstance(error, GitOperationError):
        QMessageBox.warning(
            parent_widget,
            f"Git Operation Failed: {error.operation}",
            error.details
        )
    else:
        QMessageBox.critical(
            parent_widget,
            "Unexpected Error",
            str(error)
        )
```

---

## Next Steps

See [ARCHITECTURE.md](ARCHITECTURE.md) for the system design and [../CONTRIBUTING.md](../CONTRIBUTING.md) for the development workflow.
