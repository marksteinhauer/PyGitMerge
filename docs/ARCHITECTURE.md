# Architecture Design Document

## Table of Contents
1. [Overview](#overview)
2. [Design Principles](#design-principles)
3. [System Architecture](#system-architecture)
4. [Component Design](#component-design)
5. [Data Flow](#data-flow)
6. [Technology Decisions](#technology-decisions)
7. [Security Considerations](#security-considerations)
8. [Logging System](#logging-system)
9. [Documentation System](#documentation-system)
10. [Knowledge-Base Assistent](#knowledge-base-assistent)
11. [Git Command Logging & Panel](#git-command-logging--panel)

---

## Overview

PyGitMerge is a professional desktop Git client designed with a focus on superior merge and rebase capabilities. The architecture emphasizes:

- **Separation of Concerns**: Clear boundaries between Git operations, business logic, and UI
- **Modularity**: Independent, testable components
- **Extensibility**: Plugin-ready architecture for future enhancements
- **Performance**: Efficient handling of large repositories
- **User Experience**: Responsive, intuitive desktop interface

### Primary Use Case

Solo developers working with Git repositories who need:
1. Advanced visual merge conflict resolution
2. Professional branch management
3. Powerful rebase workflows
4. Standard Git operations with superior UX

---

## Design Principles

### 1. **Layered Architecture**
```
┌─────────────────────────────────────────────┐
│           UI Layer (PyQt6)                  │
│  - Main Window                              │
│  - Merge Editor (3-panel view)              │
│  - Branch Visualizer                        │
└─────────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────────┐
│         Command Layer                       │
│  - MergeCommand                             │
│  - RebaseCommand                            │
│  - BranchCommand                            │
└─────────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────────┐
│         Core Business Logic                 │
│  - ConflictResolver                         │
│  - DiffEngine                               │
│  - MergeStateMachine                        │
└─────────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────────┐
│         Git Abstraction Layer               │
│  - GitWrapper (pygit2)                      │
│  - RepositoryManager                        │
└─────────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────────┐
│         Data Models                         │
│  - Repository, Branch, Commit               │
│  - Conflict, MergeState                     │
└─────────────────────────────────────────────┘
```

### 2. **Dependency Inversion**
- Higher layers depend on abstractions, not concrete implementations
- Core logic is independent of UI framework
- Git operations behind interface for testability

### 3. **Command Pattern**
- All Git operations wrapped in Command objects
- Enables undo/redo functionality
- Facilitates operation queuing and batching

### 4. **Observer Pattern**
- UI components subscribe to model changes
- Reactive updates without tight coupling
- Event-driven architecture

---

## System Architecture

### High-Level Component Diagram

```
┌──────────────────────────────────────────────────────────┐
│                    PyGitMerge                            │
│                                                          │
│  ┌─────────────────────────────────────────────────┐   │
│  │              UI Layer (PyQt6)                   │   │
│  │                                                 │   │
│  │  ┌──────────────┐  ┌──────────────┐           │   │
│  │  │ MainWindow   │  │ MergeEditor  │           │   │
│  │  │              │  │ (3-Panel)    │           │   │
│  │  └──────────────┘  └──────────────┘           │   │
│  │  ┌──────────────┐  ┌──────────────┐           │   │
│  │  │ BranchView   │  │ CommitView   │           │   │
│  │  └──────────────┘  └──────────────┘           │   │
│  └─────────────────────────────────────────────────┘   │
│                       ↕                                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │          Application Controller                 │   │
│  │  - Command Dispatcher                           │   │
│  │  - State Manager                                │   │
│  │  - Event Bus                                    │   │
│  └─────────────────────────────────────────────────┘   │
│                       ↕                                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │          Command Layer                          │   │
│  │  ┌─────────┐ ┌─────────┐ ┌──────────┐         │   │
│  │  │ Merge   │ │ Rebase  │ │ Branch   │         │   │
│  │  │ Command │ │ Command │ │ Command  │         │   │
│  │  └─────────┘ └─────────┘ └──────────┘         │   │
│  └─────────────────────────────────────────────────┘   │
│                       ↕                                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │          Core Business Logic                    │   │
│  │  ┌─────────────────┐  ┌────────────────┐       │   │
│  │  │ ConflictResolver│  │ DiffEngine     │       │   │
│  │  └─────────────────┘  └────────────────┘       │   │
│  │  ┌─────────────────┐  ┌────────────────┐       │   │
│  │  │ MergeStateMgr   │  │ FileTracker    │       │   │
│  │  └─────────────────┘  └────────────────┘       │   │
│  └─────────────────────────────────────────────────┘   │
│                       ↕                                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │          Git Abstraction                        │   │
│  │  ┌─────────────────┐  ┌────────────────┐       │   │
│  │  │ GitWrapper      │  │ RepositoryMgr  │       │   │
│  │  │ (pygit2)        │  │                │       │   │
│  │  └─────────────────┘  └────────────────┘       │   │
│  └─────────────────────────────────────────────────┘   │
│                       ↕                                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │          Data Layer                             │   │
│  │  [Repository] [Branch] [Commit] [Conflict]     │   │
│  └─────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────┘
```

---

## Component Design

### 1. UI Layer (`pygitmerge/ui/`)

#### MainWindow
- **Purpose**: Application shell, menu bar, toolbar, status bar
- **Responsibilities**:
  - Window management
  - View switching (merge, branch, history)
  - Global keyboard shortcuts
  - Theme/settings application

**Theme System**: PyGitMerge supports 5 themes (System, Light, Warm Light, Dark, Midnight) through centralized QSS files. All UI components must be theme-aware. See [THEME_GUIDELINES.md](THEME_GUIDELINES.md) for best practices on theme-aware development.

#### MergeEditor (The Killer Feature)
- **Purpose**: 3-panel merge conflict resolution interface
- **Components**:
  - `LeftPanel`: Base/our branch version
  - `MiddlePanel`: Result/output (editable)
  - `RightPanel`: Their branch version
  - `ConflictNavigator`: Jump between conflicts
  - `ActionToolbar`: Take Left/Right/Both buttons

**Layout Design**:
```
┌─────────────────────────────────────────────────────────────┐
│ File: src/utils.py  [◀ Prev Conflict] [Next Conflict ▶]   │
├──────────────┬─────────────────┬──────────────┬────────────┤
│              │  [Take Left]    │              │            │
│   LEFT       │  [Take Right]   │   RIGHT      │  Minimap   │
│   (Ours)     │  [Take Both]    │   (Theirs)   │            │
│              │  [Edit Manual]  │              │            │
│              │                 │              │            │
│ 14 def calc()│ 14 def calc(): │ 14 def calc():│ ░░░░       │
│ 15   x = 1   │ 15   x = 2  ✓  │ 15   x = 2   │ ░██░  ←    │
│ 16   return x│ 16   return x  │ 16   return x│ ░░░░       │
│              │                 │              │            │
│ 23 # old     │ 23 # updated ✓ │ 23 # updated │ ░░░░       │
│              │                 │              │            │
└──────────────┴─────────────────┴──────────────┴────────────┘
│ Status: 2 conflicts remaining | Line 15 | Conflict 1/3     │
└─────────────────────────────────────────────────────────────┘
```

#### BranchView
- **Purpose**: Visualize branch structure and manage branches
- **Features**:
  - Graph visualization (like `git log --graph`)
  - Create/delete/rename branches
  - Checkout branches
  - Branch stacking view

#### CommitView
- **Purpose**: Browse commit history
- **Features**:
  - Commit list with search/filter
  - Diff viewer for selected commit
  - Commit metadata (author, date, message)
  - Branch filter (current branch vs all branches)
  - Cherry-pick context menu

#### ChangesView
- **Purpose**: Working directory management and commit creation
- **Features**:
  - Unstaged/Staged/Conflicts file lists
  - Diff preview for selected files
  - Stage/Unstage individual files or all
  - Commit message editor with amend option
  - Conflict marker detection warnings
  - Restore conflict state for accidentally staged files

#### FileTreeView
- **Purpose**: Browse all repository files
- **Features**:
  - Hierarchical directory tree
  - File type icons (emoji-based)
  - Click to view file content
  - Show diff for modified files

#### FileComparisonDialog
- **Purpose**: Compare file versions side-by-side
- **Features**:
  - Compare with HEAD, Staged, Branch, or Commit
  - Synchronized scrolling
  - Diff highlighting (QScintilla)
  - File history navigation

#### CommitFilesWidget
- **Purpose**: Show files changed in a commit
- **Features**:
  - Tree view of modified files
  - Status indicators (M/A/D/R)
  - Click to view diff

#### CloneDialog
- **Purpose**: Clone remote repositories
- **Features**:
  - HTTPS/SSH URL support
  - Directory selection
  - Progress indication (QThread)
  - Auto-open after clone

#### PushDialog
- **Purpose**: Configure and execute push operations
- **Features**:
  - Remote/branch selection
  - Force push option with warning
  - Set upstream option

#### BranchCompareDialog
- **Purpose**: Compare two branches
- **Features**:
  - Ahead/behind commit counts
  - Commit list for each direction
  - Visual comparison

#### FileMergeDialog
- **Purpose**: Select and configure files for merging (not just Git conflicts)
- **Features**:
  - Left/Right file pickers with browse buttons
  - Swap button (⇄) to exchange files
  - 2-Way vs 3-Way merge strategy selection
  - Optional base file picker (for 3-way merge)
  - File path validation before opening merge editor
  - Context menu integration (single file and two-file selection)
  - Keyboard shortcut: `Ctrl+Shift+M`

**Workflow Integration**:
```
User → FileMergeDialog → Validate Files → MergeEditor.load_from_files()
                                              ↓
                                        Perform Merge
                                              ↓
                                    MergeResultDialog → Save/Backup
```

#### MergeResultDialog
- **Purpose**: Save merged result with flexible destination options
- **Features**:
  - Four save destinations:
    - Overwrite left file (with backup)
    - Overwrite right file (with backup)
    - Save to new file (with file picker)
    - Copy to clipboard
  - Automatic backup creation (format: `filename.backup-YYYYMMDD-HHMMSS`)
  - Preview pane (first 20 lines of result)
  - Statistics display (total lines, total characters)
  - Backup checkbox (enabled for overwrite options)
  - Overwrite confirmation prompts

**Design Rationale**:
- Provides safety via automatic backups before destructive operations
- Supports multiple workflows (overwrite, new file, clipboard)
- Preview prevents accidental saves of incorrect merges
- Clear labeling of left/right files reduces user confusion

#### FileCompareDialog
- **Purpose**: Compare two files with ignore options and view differences
- **Features**:
  - File selection with browse buttons and swap
  - Ignore options:
    - Ignore whitespace changes (normalization + strip)
    - Ignore case differences (lowercase conversion)
    - Ignore comments (25+ language support)
  - Syntax highlighting selection (auto-detect or manual)
  - Recent comparisons list (last 10):
    - Single-click loads files
    - Double-click loads and compares
    - Persisted via QSettings
  - Opens UnifiedDiffDialog with preprocessed content
  - Binary file detection and error handling
  - Supports repository files (relative paths) and external files

**Integration**:
- Accessible via **Tools → Compare Files...** (`Ctrl+Shift+C`)
- Context menu: Right-click file → **Compare with Another File...**
- Uses `diff_preprocessing.py` for applying ignore options
- Language auto-detection for comment removal

**Design Rationale**:
- Ignore options filter noise (whitespace, case, comments) to focus on meaningful changes
- Recent comparisons speed up iterative workflows
- Preprocessed diffs reduce cognitive load during code review
- Supports both Git-tracked and external files for flexibility

#### DirectoryCompareDialog
- **Purpose**: Compare entire directory trees recursively (KILLER FEATURE)
- **Features**:
  - Directory selection with browse buttons and swap
  - Recursive file scanning with progress indicator
  - Hash-based comparison (MD5) for accurate equality checking
  - Tree view with status icons:
    - ✓ Identical (green) - Matching content hashes
    - ≠ Modified (yellow) - Different content
    - ← Only Left (blue) - File exists only in left directory
    - → Only Right (blue) - File exists only in right directory
  - Filter panel (enable/disable by status type)
  - Statistics footer (total files, identical, modified, only left, only right)
  - Context menu actions:
    - **View Diff**: Opens FileCompareDialog with ignore options
    - **Copy to Right**: Synchronize file from left to right
    - **Copy to Left**: Synchronize file from right to left
  - Full directory structure display with expand/collapse
  - Binary file detection

**Integration**:
- Accessible via **Tools → Compare Directories...** (`Ctrl+Shift+D`)
- Uses `pygitmerge.core.directory_compare` for scanning and hashing
- Opens `FileCompareDialog` for individual file diffs
- File operations use `shutil.copy2()` for metadata preservation

**Design Rationale**:
- Unique capability not found in VS Code, GitKraken, or most Git tools
- Essential for comparing branches, backups, migrations, or deployments
- Hash-based comparison is faster and more accurate than line-by-line diffs
- Tree view provides hierarchical context for understanding changes
- Filter options focus attention on relevant files (modified, missing, etc.)
- Statistics give instant overview of comparison scope
- Supports both Git workflows (branch comparison) and general file management

#### GitPanelContainer & Console Widget System

**GitPanelContainer** - Tab container combining Git Commands Panel and Console Shell

- **Purpose**: Unified panel for command visibility and direct Git interaction
- **Components**:
  - `GitCommandPanel`: Logs all Git operations (existing feature)
  - `ConsoleWidget`: Terminal-style shell with tab-completion

**ConsoleWidget** - Integrated terminal console for direct Git commands

- **Purpose**: Terminal-like interface with Bash-feel for power users
- **Features**:
  - Inline editing after prompt (QTextEdit-based)
  - Git-Bash-style prompt: `~/RepoName (branch *+) $`
  - Tab-completion (commands, branches, files, flags)
  - Persistent command history (~/.pygitmerge/console_history)
  - ANSI color parsing for Git output
  - 14 built-in commands (ls, cd, cat, vi/vim/nano, mkdir, rm, cp, mv, touch, echo, pwd, history, aliases, help, clear)
  - Git aliases from ~/.gitconfig
  - Read-only protection (text before prompt cannot be edited)
  - Repository-restricted cd (cannot leave repo directory)

**Architecture**:

```
GitPanelContainer (QWidget with QTabWidget)
├── Tab 1: GitCommandPanel (existing)
└── Tab 2: ConsoleWidget
              ├── AnsiParser (ANSI codes → Qt formatting)
              ├── PromptGenerator (Git-status prompt generation)
              ├── GitCompleter (Tab-completion logic)
              ├── ConsoleHistory (Persistent ~/.pygitmerge/console_history)
              ├── BuiltinCommands (14 built-in shell commands)
              └── EditorDialog (vi/vim/nano → graphical editor)
```

**Key Design Decisions**:

1. **Prompt-End-Position Tracking**: `_prompt_end_position` marks where prompt ends and user input begins. All text before this position is read-only, preventing accidental deletion of output history.

2. **ANSI Parsing**: `AnsiParser` converts ANSI escape codes (e.g., `\x1b[31m` for red) into Qt `QTextCharFormat` objects. Supports colors (30-37, 90-97), bold (1), and reset (0). Enables Git's colored output in the terminal.

3. **Tab-Completion Architecture**:
   - Context-aware: Analyzes command structure to determine what to complete
   - Git commands: `git ch<TAB>` → `git checkout`
   - Branches: `git checkout ma<TAB>` → `git checkout main`
   - Files: `git add src/<TAB>` → lists files in src/
   - Flags: `git commit --<TAB>` → shows --message, --amend, etc.
   - Popup for multiple matches (QListWidget with Popup flag)
   - 3-second cache for branch lists (performance optimization)

4. **Built-in Commands**: Shell commands executed internally without invoking git/subprocess:
   - `cd`: Repository-restricted (cannot escape repo root)
   - `ls/ll`: File listing (simple and detailed)
   - `cat`: File content display
   - `vi/vim/nano`: Opens EditorDialog (graphical, not terminal-based)
   - File operations: mkdir, rmdir, rm, cp, mv, touch
   - Utilities: pwd, echo, clear, history, aliases, help

5. **Security**: `cd` command validates all paths and prevents leaving repository:
   ```python
   resolved_path = (self._repo_path / target).resolve()
   if not resolved_path.is_relative_to(self._repo_path):
       return "cd: Cannot leave repository directory"
   ```

6. **Theme Independence**: Console has **fixed terminal theme** (dark background #1e1e1e, light text #d4d4d4) regardless of app theme. Documented exception in THEME_GUIDELINES.md. Rationale: Terminals have universal look, ANSI colors optimized for dark backgrounds.

7. **History Navigation**: Up/down arrows navigate persistent history. Stores last 500 commands in `~/.pygitmerge/console_history`.

8. **Signal Integration**: `command_executed` signal emitted after each command → triggers UI refresh in MainWindow → ensures Changes View, Branch View, etc. stay synchronized.

**Data Flow (Command Execution)**:

```
User types command → Enter pressed
    ↓
ConsoleWidget._execute_current_command()
    ↓
BuiltinCommands.execute()? → Built-in handling
    ↓ (if not built-in)
subprocess.run(command, shell=True, cwd=repo_path)
    ↓
AnsiParser.parse(stdout) → Formatted output
    ↓
ConsoleWidget._append_ansi_text() → Display
    ↓
command_executed signal → MainWindow._refresh_views()
```

**File Structure**:
```
pygitmerge/ui/console/
├── __init__.py
├── console_widget.py      # Main QTextEdit-based console
├── ansi_parser.py         # ANSI escape code parsing
├── prompt_generator.py    # Git-status prompt generation
├── completer.py           # Tab-completion logic
├── history.py             # Persistent command history
├── builtin_commands.py    # 14 built-in commands
├── editor_dialog.py       # vi/vim/nano editor dialog
└── git_aliases.py         # Git alias resolution
```

**Integration**:
- MainWindow creates `GitPanelContainer` instead of `GitCommandPanel`
- Console receives `set_repository_path()` on repo open/close
- `command_executed` signal connected to `_refresh_views()`
- Editor dialog reuses existing file editor widget from Files tab
- No QSS styling (fixed terminal theme in widget code)

**Testing Considerations**:
- Built-in command execution (ls, cd, cat, etc.)
- Tab-completion for commands, branches, files
- ANSI color parsing accuracy
- cd security (cannot escape repo)
- History persistence across sessions
- Keyboard shortcuts (Ctrl+L, Ctrl+C, Home, Tab, Up/Down)

---

### 2. Command Layer (`pygitmerge/commands/`)

All commands implement the `Command` interface:

```python
class Command(ABC):
    @abstractmethod
    def execute(self) -> CommandResult:
        """Execute the command"""
        pass

    @abstractmethod
    def undo(self) -> CommandResult:
        """Undo the command (if possible)"""
        pass

    @abstractmethod
    def can_undo(self) -> bool:
        """Check if command is undoable"""
        pass
```

#### Key Commands

**MergeCommand**
- Initiates merge operation
- Detects conflicts
- Delegates to ConflictResolver
- Commits merge result

**RebaseCommand**
- Interactive rebase workflow
- Commit reordering
- Squash/fixup operations
- Conflict handling during rebase

**BranchCommand**
- Create/delete/rename branches
- Branch switching
- Branch stacking operations

---

### 3. Core Business Logic (`pygitmerge/core/`)

#### ConflictResolver
- **Purpose**: Core merge conflict resolution engine
- **Key Methods**:
  ```python
  def parse_conflicts(file_content: str) -> List[Conflict]
  def resolve_conflict(conflict: Conflict, strategy: ResolutionStrategy) -> str
  def auto_resolve_trivial(conflicts: List[Conflict]) -> List[Conflict]
  def apply_resolution(file_path: Path, resolved: str) -> None
  ```

#### DiffEngine
- **Purpose**: Generate and analyze diffs
- **Algorithms**: Myers, Patience (configurable)
- **Features**:
  - Line-by-line diff
  - Word-level diff for inline changes
  - Hunk extraction
  - Similarity detection

#### MergeStateMachine
- **Purpose**: Track merge operation state
- **States**:
  - `IDLE`: No merge in progress
  - `MERGING`: Merge initiated, conflicts detected
  - `RESOLVING`: User resolving conflicts
  - `STAGING`: Changes staged for commit
  - `COMMITTING`: Creating merge commit
  - `COMPLETED`: Merge finished
  - `ABORTED`: Merge aborted

#### FileOperations
- **Purpose**: Safe file manipulation utilities
- **Module**: `pygitmerge.core.file_operations`
- **Key Functions**:
  ```python
  def create_backup(file_path: Path | str) -> Path:
      """
      Create timestamped backup before file modification.
      Format: filename.ext.backup-YYYYMMDD-HHMMSS
      """
  ```
- **Design Features**:
  - Preserves file metadata (timestamps, permissions)
  - Uses `shutil.copy2()` for atomic operations
  - Consistent backup naming convention
  - Raises `FileNotFoundError` for non-existent files
  - Prevents backup overwrites via unique timestamps

**Integration**:
- Used by `MergeResultDialog` before overwriting files
- Provides safety net for destructive operations
- Backups can be restored manually by user if needed
- No automatic cleanup (user manages backup retention)

#### DiffPreprocessing
- **Purpose**: Preprocess file content for diff with ignore options
- **Module**: `pygitmerge.core.diff_preprocessing`
- **Key Functions**:
  ```python
  def preprocess_for_diff(
      content: str,
      ignore_whitespace: bool = False,
      ignore_case: bool = False,
      ignore_comments: bool = False,
      language: str | None = None,
  ) -> str:
      """
      Apply ignore options to file content before diff calculation.
      Returns preprocessed content as string.
      """

  def detect_language_from_filename(filename: str) -> str | None:
      """
      Detect programming language from file extension.
      Supports 25+ languages including Python, JavaScript, C++, Java, etc.
      """
  ```
- **Design Features**:
  - **Ignore Whitespace**: Strips leading/trailing whitespace, collapses multiple spaces to single space
  - **Ignore Case**: Converts all content to lowercase
  - **Ignore Comments**: Removes comment-only lines based on language syntax
  - Language support: Python, JavaScript, TypeScript, C++, C, Java, Go, Rust, PHP, Ruby, Perl, Shell, HTML, XML, CSS, SQL, Lua, MATLAB, R, and more
  - Modular preprocessing pipeline (can enable/disable each option independently)
  - Line-based processing preserves line count for diff accuracy

**Integration**:
- Used by `FileCompareDialog` before opening `UnifiedDiffDialog`
- Used by `DirectoryCompareDialog` when viewing diffs
- Enables users to focus on meaningful changes by filtering formatting noise
- Language detection is automatic but can be overridden via syntax dropdown

#### DirectoryCompare
- **Purpose**: Recursive directory tree comparison with hash-based equality
- **Module**: `pygitmerge.core.directory_compare`
- **Key Classes and Functions**:
  ```python
  class FileStatus(Enum):
      IDENTICAL = "identical"      # Same content hash
      MODIFIED = "modified"         # Different content
      ONLY_LEFT = "only_left"       # File exists only in left dir
      ONLY_RIGHT = "only_right"     # File exists only in right dir

  @dataclass
  class FileComparisonResult:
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
      Uses MD5 hashing for efficient content comparison.
      """
  ```
- **Design Features**:
  - Recursive directory traversal with full tree structure
  - MD5 hash-based comparison (fast and accurate for equality checking)
  - Optional ignore patterns (glob-based, e.g., `["*.pyc", ".git", "__pycache__"]`)
  - Returns comprehensive results including file sizes
  - Handles missing directories gracefully
  - Binary file support (hashes work for any file type)
  - Symmetric comparison (finds files in left-only, right-only, and both)

**Integration**:
- Used by `DirectoryCompareDialog` for recursive scanning
- Provides foundation for directory-level operations
- Enables branch comparison workflows (export two commits to directories, compare)
- Hash-based approach is more accurate than timestamp comparison

---

### 4. Git Abstraction Layer (`pygitmerge/core/`)

#### GitWrapper
- **Purpose**: Wrap pygit2 operations with clean API
- **Key Responsibilities**:
  - Repository initialization/opening
  - Branch operations (create, delete, checkout)
  - Commit operations (create, amend, cherry-pick)
  - Merge operations (merge, rebase)
  - History queries (log, blame)
  - Remote operations (fetch, pull, push)

**Design Note**: All Git operations go through this wrapper to enable:
- Consistent error handling
- Operation logging
- Testing with mock repositories
- Future support for alternative Git implementations

#### RepositoryManager
- **Purpose**: High-level repository lifecycle management
- **Features**:
  - Open/close repositories
  - Repository validation
  - Configuration management
  - Recent repositories tracking

---

### 5. Data Models (`pygitmerge/models/`)

All models use Pydantic for validation and serialization.

#### Repository
```python
class Repository(BaseModel):
    path: Path
    name: str
    current_branch: Optional[Branch]
    branches: List[Branch]
    remotes: List[Remote]
    is_bare: bool
    head_detached: bool
```

#### Branch
```python
class Branch(BaseModel):
    name: str
    is_head: bool
    is_remote: bool
    upstream: Optional[str]
    commit: Commit
    ahead: int  # commits ahead of upstream
    behind: int  # commits behind upstream
```

#### Commit
```python
class Commit(BaseModel):
    sha: str
    author: Author
    committer: Author
    message: str
    timestamp: datetime
    parents: List[str]  # parent commit SHAs
    tree_sha: str
```

#### Conflict
```python
class ConflictType(Enum):
    CONTENT = "content"  # File content conflict
    RENAME = "rename"    # File renamed in both branches
    DELETE = "delete"    # File deleted in one branch, modified in other
    MODE = "mode"        # File mode changed

class Conflict(BaseModel):
    file_path: Path
    conflict_type: ConflictType
    base_content: Optional[str]  # Common ancestor
    our_content: Optional[str]   # Our branch
    their_content: Optional[str]  # Their branch
    markers: List[ConflictMarker]  # Parsed conflict markers
    resolved: bool
    resolution: Optional[str]  # Resolved content
```

#### MergeState
```python
class MergeState(BaseModel):
    status: MergeStatus  # IDLE, MERGING, RESOLVING, etc.
    source_branch: str
    target_branch: str
    conflicts: List[Conflict]
    resolved_conflicts: List[Conflict]
    merge_commit_sha: Optional[str]
    merge_base_sha: Optional[str]
    started_at: datetime
    completed_at: Optional[datetime]
```

---

## Data Flow

### Merge Operation Flow

```
User triggers merge in UI
         ↓
MainWindow → MergeCommand.execute()
         ↓
MergeCommand → GitWrapper.merge(branch)
         ↓
GitWrapper detects conflicts
         ↓
ConflictResolver.parse_conflicts(files)
         ↓
MergeState updated (RESOLVING)
         ↓
UI updates to show MergeEditor
         ↓
User resolves conflicts via UI
         ↓
ConflictResolver.resolve_conflict()
         ↓
MergeState updated (conflict marked resolved)
         ↓
All conflicts resolved?
   NO → Continue resolving
   YES ↓
MergeCommand.commit_merge()
         ↓
GitWrapper.commit()
         ↓
MergeState updated (COMPLETED)
         ↓
UI returns to normal view
```

### Event Flow

```
GitWrapper performs operation
         ↓
Event emitted: RepositoryChanged
         ↓
EventBus distributes event
         ↓
Subscribers notified:
  - BranchView updates branch list
  - CommitView refreshes history
  - StatusBar updates current branch
```

---

## Technology Decisions

### ADR-001: PyQt6 for Desktop UI

**Decision**: Use PyQt6 for GUI framework

**Rationale**:
- ✅ Mature, stable, professional desktop framework
- ✅ Cross-platform (Linux, Windows, macOS)
- ✅ Rich widget set for complex UIs
- ✅ Good documentation and community
- ✅ Native look and feel per platform
- ✅ Strong support for custom widgets (needed for merge editor)

**Alternatives Considered**:
- **Textual** (TUI): Limited for complex visual merge editor
- **Tkinter**: Less modern, limited styling capabilities
- **Electron**: Overhead of Chromium, not native Python

---

### ADR-002: pygit2 for Git Operations

**Decision**: Use pygit2 (libgit2 bindings)

**Rationale**:
- ✅ High performance (C library)
- ✅ Direct access to Git internals
- ✅ No subprocess overhead
- ✅ Better error handling than GitPython
- ✅ Active development

**Alternatives Considered**:
- **GitPython**: Slower (subprocess-based), less control
- **dulwich**: Pure Python, good but slower than libgit2
- **git CLI**: Subprocess overhead, parsing overhead

---

### ADR-003: Pydantic for Data Models

**Decision**: Use Pydantic v2 for all data models

**Rationale**:
- ✅ Runtime type validation
- ✅ Serialization/deserialization built-in
- ✅ Excellent IDE support (type hints)
- ✅ Configuration management
- ✅ Performance (v2 uses Rust core)

---

### ADR-004: Command Pattern for Operations

**Decision**: All Git operations wrapped in Command objects

**Rationale**:
- ✅ Enables undo/redo
- ✅ Operation history/audit trail
- ✅ Testability (mock commands)
- ✅ Asynchronous execution support
- ✅ Progress tracking

---

## Security Considerations

### 1. Repository Access
- Validate repository paths before opening
- Prevent path traversal attacks
- Respect file system permissions

### 2. Credential Management

PyGitMerge implementiert ein mehrschichtiges Credential-System für sichere Authentifizierung.

#### Architektur

```
┌─────────────────────────────────────────────────────────────┐
│                 Remote Operation (Push/Pull/Fetch)           │
│                          GitWrapper                          │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              GitCredentialCallbacks (pygit2)                 │
│                                                              │
│  Credential-Lookup-Reihenfolge:                             │
│  1. SSH-Agent / SSH-Keys                                    │
│  2. Session-Cache (im Speicher)                             │
│  3. System-Keyring (persistent)                             │
│  4. Git Credential Helper                                   │
│  5. Interaktiver Dialog (UI-Callback)                       │
│  6. NTLM/Kerberos (Firmennetzwerke)                        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  Falls keine Credentials gefunden:                           │
│  → CredentialRequiredError oder SSHPassphraseRequiredError  │
│  → UI fängt Exception ab und zeigt Dialog                   │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   UI Layer (PyQt6)                           │
│  ┌─────────────────────┐  ┌─────────────────────────────┐  │
│  │  CredentialDialog   │  │  SSHPassphraseDialog        │  │
│  │  - Username         │  │  - Passphrase               │  │
│  │  - Token/Passwort   │  │  - "Merken" Checkbox        │  │
│  │  - "Speichern"      │  │                             │  │
│  │  - Provider-Links   │  │                             │  │
│  └─────────────────────┘  └─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              KeyringStorage (Sichere Speicherung)            │
│  - Windows: Windows Credential Manager                       │
│  - macOS: Keychain                                          │
│  - Linux: GNOME Keyring / KDE Wallet                        │
└─────────────────────────────────────────────────────────────┘
```

#### Komponenten

| Datei | Zweck |
|-------|-------|
| `utils/credentials.py` | `GitCredentialCallbacks` - pygit2 Callback-Handler |
| `utils/keyring_storage.py` | `KeyringStorage` - System-Keyring Integration |
| `ui/credential_dialog.py` | `CredentialDialog`, `SSHPassphraseDialog` |
| `core/exceptions.py` | `CredentialRequiredError`, `SSHPassphraseRequiredError` |

#### Exception-basierter Flow

Anstatt `None` zurückzugeben wenn keine Credentials gefunden werden, wirft `GitCredentialCallbacks` eine typisierte Exception:

```python
# In credentials.py
class GitCredentialCallbacks(pygit2.RemoteCallbacks):
    def credentials(self, url, username_from_url, allowed_types):
        # ... versucht alle Quellen ...

        # Keine Credentials gefunden
        raise CredentialRequiredError(
            url=url,
            allowed_types=allowed_types,
            message=f"Authentication required for {url}"
        )
```

```python
# In git_wrapper.py (UI-Integration)
def push(self, ...):
    try:
        remote.push(..., callbacks=self._get_callbacks())
    except CredentialRequiredError as e:
        # UI zeigt Dialog, Benutzer gibt Credentials ein
        creds = self._credential_callback(e.url, e.allowed_types)
        if creds:
            callbacks.set_credentials(e.url, *creds)
            # Retry
```

#### Sicherheitsprinzipien

1. **Keine Plaintext-Speicherung**: Credentials werden nur im System-Keyring oder Session-Cache gespeichert
2. **Token statt Passwörter**: HTTPS verwendet Personal Access Tokens, keine echten Passwörter
3. **SSH bevorzugt**: SSH-Keys werden automatisch erkannt und priorisiert
4. **Provider-Erkennung**: Dialoge zeigen direkten Link zur Token-Erstellung (GitHub, GitLab, etc.)
5. **Scope-Prüfung**: Fehlerhafte Tokens werden erkannt und neu angefordert

#### Unterstützte Authentifizierungsmethoden

| Methode | pygit2 Flag | Anwendungsfall |
|---------|-------------|----------------|
| SSH-Key | `GIT_CREDENTIAL_SSH_KEY` | `git@github.com:...` URLs |
| SSH-Agent | `GIT_CREDENTIAL_SSH_KEY` | Automatisch wenn Agent läuft |
| Username/Password | `GIT_CREDENTIAL_USERPASS_PLAINTEXT` | HTTPS mit Token |
| NTLM/Kerberos | `GIT_CREDENTIAL_DEFAULT` | Firmen-Netzwerke |

#### Keyring-Integration

```python
# Verwendung in Code
from pygitmerge.utils.keyring_storage import get_keyring_storage

storage = get_keyring_storage()
if storage.is_available():
    # Speichern
    storage.store("github.com", "username", "token")

    # Abrufen
    cred = storage.get("github.com")
    if cred:
        print(f"User: {cred.username}")

    # Löschen
    storage.delete("github.com")
```

#### Tests

Das Credential-System ist umfassend getestet:
- `tests/utils/test_credentials.py` - 26 Tests für Credential-Callbacks
- `tests/utils/test_keyring_storage.py` - 13 Tests für Keyring-Speicherung
- `tests/ui/test_credential_dialog.py` - 24 Tests für UI-Dialoge

### 3. File Operations
- Validate file paths within repository
- Prevent symlink attacks
- Respect .gitignore patterns
- Sanitize file content display

### 4. Remote Operations
- Verify SSL certificates
- Timeout for network operations
- Rate limiting for API calls
- User confirmation for force push

### 5. Code Execution
- Never eval/exec user input
- Sanitize merge conflict content
- Validate Git hooks (user awareness)

---

## Performance Considerations

### 1. Large Repositories
- Lazy load commit history
- Virtual scrolling for long lists
- Background indexing for search
- Cache Git operations

### 2. Large Files
- Stream large file diffs
- Limit syntax highlighting for huge files
- Binary file detection
- LFS awareness

### 3. UI Responsiveness
- Async Git operations (QThread)
- Progress indicators
- Cancellable operations
- Debounce rapid updates

### 4. Memory Management
- Release Git objects promptly
- Limit in-memory commit history
- Clear caches periodically
- Monitor memory usage

---

## Extensibility

### Plugin Architecture (Future)

```python
class Plugin(ABC):
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def initialize(self, app: Application) -> None:
        pass

    def add_menu_items(self) -> List[MenuItem]:
        return []

    def add_toolbar_items(self) -> List[ToolbarItem]:
        return []
```

**Potential Plugins**:
- GitHub/GitLab integration
- Jira issue linking
- Custom merge strategies
- AI-assisted conflict resolution
- Custom diff viewers (images, JSON, etc.)

---

## Testing Strategy

### Unit Tests
- All core logic (ConflictResolver, DiffEngine)
- All commands
- Data model validation
- Git wrapper (with mock repo)

### Integration Tests
- Full merge workflows
- Rebase operations
- Branch operations
- File system interactions

### UI Tests
- PyQt widget interactions
- Event handling
- View updates
- Keyboard shortcuts

### Performance Tests
- Large repository handling
- Large file diffs
- Memory usage profiling
- UI responsiveness benchmarks

---

## Future Architectural Considerations

### 1. Cloud Sync (Optional)
- Settings sync across machines
- Merge resolution templates
- Custom configurations

### 2. Collaborative Features
- Real-time merge collaboration (WebRTC?)
- Shared merge sessions
- Conflict resolution suggestions from team

### 3. AI Integration
- LLM-powered conflict resolution suggestions
- Commit message generation
- Code review integration
- Semantic merge understanding

---

## Logging System

PyGitMerge includes a comprehensive logging system for debugging and issue reporting.

### Log Files

All logs are stored in `./logs/` relative to the application root:

| File | Purpose |
|------|---------|
| `log_YYYY_MM_DD.log` | Main application log (all events) |
| `log_YYYY_MM_DD_error.log` | Errors and warnings only |
| `log_YYYY_MM_DD_git.log` | Git operations with timing |

### Log Levels

Configurable via Preferences → Advanced → Log Level:

- **DEBUG**: All messages including detailed debug info
- **INFO**: Normal operation messages (recommended)
- **WARNING**: Warnings and errors only
- **ERROR**: Errors only

### Usage in Code

```python
from pygitmerge.utils.logging_config import (
    get_logger,
    log_git_operation,
    log_user_action,
    log_exception
)

# Get a logger for a module
logger = get_logger("ui.merge_editor")
logger.info("Merge editor opened")

# Log Git operations (automatic timing)
log_git_operation("checkout", args={"branch": "main"}, result="success")

# Log user actions
log_user_action("clicked_commit", details={"sha": "abc123"})

# Log exceptions with context
try:
    risky_operation()
except Exception as e:
    log_exception("Failed to process file", e, context={"file": "test.py"})
```

### Git Operation Decorator

Git wrapper methods use the `@log_git_operation` decorator for automatic logging:

```python
@log_git_operation
def checkout(self, branch_name: str) -> None:
    # Method implementation
```

This automatically logs: operation name, arguments, duration, and any errors.

---

## Documentation System

PyGitMerge uses a single-source documentation approach: Markdown files serve both in-app help and online documentation.

### Architecture

```
docs/user/*.md
      │
      ├──► In-App Help (markdown lib → HTML → QTextBrowser)
      │
      └──► MkDocs Website (mkdocs build → static HTML)
```

### Documentation Structure

```
docs/user/
├── index.md                    # Main help index
├── getting-started.md          # Quick start guide
├── keyboard-shortcuts.md       # Shortcut reference
├── concepts/                   # Git concepts for beginners
│   ├── what-is-git.md
│   ├── branches.md
│   ├── commits.md
│   └── ...
├── features/                   # Feature guides
│   ├── changes-view.md
│   ├── merge-editor.md
│   └── ...
└── troubleshooting/
    └── common-issues.md
```

### Help Components

| Component | File | Purpose |
|-----------|------|---------|
| `HelpButton` | `ui/help_button.py` | Small "?" button for contextual help |
| `HelpDialog` | `ui/help_dialog.py` | Main help viewer with navigation |
| Help Menu | `ui/main_window.py` | F1 and Help menu entries |

### Adding Help to a Widget

```python
from pygitmerge.ui.help_button import HelpButtonSmall

# In _setup_ui():
help_btn = HelpButtonSmall(
    "features/my-feature",     # Topic path (without .md)
    anchor="specific-section", # Optional anchor
    tooltip="Help with this"
)
header_layout.addWidget(help_btn)
```

### Writing Documentation

1. Create/edit Markdown file in `docs/user/`
2. Use standard Markdown with GitHub-flavored extensions
3. Tables, code blocks, and admonitions are supported
4. Internal links: `[text](../concepts/branches.md)`
5. Test in-app: Help → User Guide (F1)

### Building Online Docs

```bash
pip install mkdocs mkdocs-material
mkdocs serve    # Development server at localhost:8000
mkdocs build    # Generate static site in ./site/
```

---

## Knowledge-Base Assistent

PyGitMerge enthält einen integrierten Knowledge-Base-Assistenten, der Benutzern bei Fragen zu Git und PyGitMerge hilft.

### Architektur

```
┌─────────────────────────────────────────────────────────┐
│                 AssistantWidget (UI)                     │
│  - Chat-Interface (QScrollArea)                          │
│  - Nachrichtenverlauf (MessageWidget)                    │
│  - Aktions-Buttons (ActionButtonWidget)                  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                IntentClassifier                          │
│  - Regex-basierte Intent-Erkennung                       │
│  - Keyword-basierte Topic-Erkennung                      │
│  - < 5ms Antwortzeit                                     │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                 KnowledgeBase                            │
│  - Lädt YAML-Dateien aus docs/assistant-knowledge/      │
│  - Intent+Topic → KnowledgeEntry Lookup                 │
│  - Strukturierte Antworten                               │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                ResponseBuilder                           │
│  - Formatiert Markdown-Antworten                         │
│  - Fügt Shortcuts, Menüpfade hinzu                       │
│  - Erstellt Action-Buttons                               │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│              ContextProvider (Optional)                  │
│  - Repository-Zustand (Branch, Änderungen)              │
│  - Proactive Hints basierend auf State                  │
│  - Fehler-Historie                                       │
└─────────────────────────────────────────────────────────┘
```

### Komponenten (`pygitmerge/assistant/`)

| Datei | Zweck |
|-------|-------|
| `intent_classifier.py` | Intent (HOW_TO, WHAT_IS, etc.) und Topic (COMMIT, MERGE, etc.) Erkennung |
| `knowledge_base.py` | YAML-Datei-Loader und Entry-Lookup |
| `response_builder.py` | Markdown-Formatierung und Action-Generierung |
| `context_provider.py` | Repository-State-Tracking und Proactive Hints |
| `actions.py` | Action-Handler für klickbare Buttons |

### Datenfluss

```
Benutzer stellt Frage
        ↓
AssistantWidget._on_send_message()
        ↓
IntentClassifier.classify(query)
  - Erkennt Intent: HOW_TO | WHAT_IS | WHERE_IS | TROUBLESHOOT | ...
  - Erkennt Topic: COMMIT | MERGE | BRANCH | CONFLICT | ...
  - Confidence Score
        ↓
KnowledgeBase.lookup(intent, topic)
  - Sucht passenden Entry in YAML-Daten
  - Lädt strukturierte Antwort
        ↓
ResponseBuilder.build_response(classification)
  - Formatiert answer_pygitmerge (Markdown)
  - Fügt shortcuts, menu_path hinzu
  - Optional: answer_cli (Git-Befehle)
  - Erstellt actions (Buttons)
        ↓
Antwort wird sofort angezeigt (kein Streaming)
        ↓
ActionHandler führt Aktionen aus
  - OPEN_CHANGES_TAB: Springt zu Tab
  - COMMIT: Öffnet Commit-Dialog
  - etc.
```

### Intent-Kategorien

Der IntentClassifier erkennt folgende Absichten:

| Intent | Beispiele |
|--------|-----------|
| `HOW_TO` | "Wie mache ich einen Commit?", "Wie merge ich?" |
| `WHAT_IS` | "Was ist ein Branch?", "Was ist Staging?" |
| `WHERE_IS` | "Wo finde ich die Einstellungen?", "Wo ist der Merge-Editor?" |
| `SHORTCUT` | "Shortcut für Pull?", "Tastenkürzel für Commit?" |
| `TROUBLESHOOT` | "Push wird abgelehnt", "Merge schlägt fehl" |
| `COMPARE` | "Unterschied zwischen Merge und Rebase?" |
| `GREETING` | "Hallo", "Hi" |
| `META` | "Was kannst du?", "Wie funktioniert der Assistent?" |

### Topic-Kategorien

Topics decken alle Git-Operationen und UI-Elemente ab:

**Git Operations**: COMMIT, PUSH, PULL, FETCH, MERGE, REBASE, BRANCH, CHECKOUT, STASH, CLONE, TAG, RESET, REVERT, CHERRY_PICK

**UI Elements**: SETTINGS, HISTORY_TAB, CHANGES_TAB, FILES_TAB, MERGE_EDITOR, BRANCH_PANEL

**Concepts**: STAGING, CONFLICT, REMOTE, HEAD, DETACHED_HEAD, REPOSITORY

**Advanced**: SSH, TOKEN, CREDENTIALS, AUTHENTICATION

### Knowledge-Base Struktur

Alle Antworten liegen in `docs/assistant-knowledge/responses/*.yaml`:

```
docs/assistant-knowledge/responses/
├── how_to.yaml          # 20 Einträge (Wie mache ich X?)
├── what_is.yaml         # 14 Einträge (Was ist X?)
├── where_is.yaml        # 9 Einträge (Wo finde ich X?)
├── shortcuts.yaml       # 12 Einträge (Tastenkürzel)
├── troubleshooting.yaml # 10 Einträge (Problemlösungen)
├── greetings.yaml       # Begrüßungen
└── meta.yaml            # Meta-Fragen über Assistenten
```

**YAML Entry Format:**

```yaml
- intent: how_to
  topic: commit
  questions:
    - "Wie mache ich einen Commit?"
    - "Wie committe ich?"
  answer_pygitmerge: |
    So erstellst du einen Commit:

    1. Gehe zum **Changes-Tab** (`Strg+2`)
    2. **Stage** die gewünschten Dateien
    3. Schreibe eine **Commit-Nachricht**
    4. Klicke **Commit** (`Strg+Enter`)
  answer_cli: |
    git add <dateien>
    git commit -m "Deine Nachricht"
  shortcuts:
    - "Strg+2"
    - "Strg+Enter"
  menu_path: "Changes-Tab → Commit"
  related:
    - staging
    - push
  actions:
    - type: OPEN_CHANGES_TAB
      label: "Changes-Tab öffnen"
```

### Neue Einträge hinzufügen

1. Wähle passende YAML-Datei (`how_to.yaml`, `what_is.yaml`, etc.)
2. Füge neuen Entry am Ende der `entries:` Liste hinzu
3. Stelle sicher, dass `intent` und `topic` Enums existieren
4. `answer_pygitmerge` ist Pflicht (PyGitMerge-spezifisch)
5. `answer_cli` ist optional (Git CLI-Befehle)
6. Verwende Markdown-Formatierung
7. Teste: `python -c "import yaml; yaml.safe_load(open('how_to.yaml'))"`

### Performance

- **Antwortzeit**: < 10ms (keine LLM-Inferenz)
- **Startup**: < 100ms (YAML-Dateien laden)
- **Memory**: ~1-2 MB (65 Einträge)
- **Kein Netzwerk** erforderlich
- **Keine Installation** großer Modelle

### Vorteile gegenüber LLM

- ✅ Sofortige Antworten (kein Streaming)
- ✅ Konsistente Qualität
- ✅ Keine Halluzinationen
- ✅ Einfach erweiterbar (YAML editieren)
- ✅ Versionskontrolle freundlich (Git-Diffs lesbar)
- ✅ Keine GPU/CPU-Last
- ✅ Offline ohne großen Download

---

## Git Command Logging & Panel

PyGitMerge features a comprehensive Git Command Logging system that provides full transparency into all Git operations. This is both a learning tool for users and a debugging tool for developers.

### Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                   UI Layer                              │
│  ┌──────────────────────────────────────────────────┐  │
│  │  GitCommandPanel (pygitmerge/ui/)                │  │
│  │  - Command List (QListWidget)                     │  │
│  │  - Output Panel (QPlainTextEdit)                  │  │
│  │  - Filter, Sort, Intern Toggle                    │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                         ↕ (Qt Signals)
┌─────────────────────────────────────────────────────────┐
│                  Event System                           │
│  ┌──────────────────────────────────────────────────┐  │
│  │  GitEvents (pygitmerge/core/git_events.py)       │  │
│  │  - command_executed Signal                        │  │
│  │  - emit_git_command()                             │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                         ↕
┌─────────────────────────────────────────────────────────┐
│                 Git Wrapper Layer                       │
│  ┌──────────────────────────────────────────────────┐  │
│  │  @log_git_operation Decorator                     │  │
│  │  - Captures command name, args, duration          │  │
│  │  - Determines source (user vs internal)           │  │
│  │  - Captures stdout/stderr                         │  │
│  │  - Emits command_executed signal                  │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### @log_git_operation Decorator

All Git operations in `GitWrapper` are decorated with `@log_git_operation`:

```python
@log_git_operation(operation_name="status", invalidates_status=False)
def get_working_directory_status(self, use_cache: bool = True):
    """Get status of all files in working directory."""
    # ... implementation
```

**Parameters:**
- `operation_name` - Custom name for the operation (default: function name)
- `invalidates_status` - Whether this operation changes git status (default: True)

**Decorator Responsibilities:**
1. **Timing** - Measures operation duration in milliseconds
2. **Logging** - Logs to file via `logging_config.py`
3. **Parameter Capture** - Extracts function parameters for display
4. **Source Detection** - Determines if command is "user" or "internal"
5. **Output Capture** - Captures stdout/stderr (CLI backend only)
6. **Event Emission** - Emits `command_executed` signal with all data
7. **Error Handling** - Captures exceptions and emits as failed commands

### Source Detection

Commands are classified as either **user-initiated** or **internal**:

```python
def _is_internal_command(op_name: str) -> bool:
    """Determine if command is internal (background) or user-initiated."""

    # Internal prefixes: read-only operations
    internal_prefixes = ("get_", "list_", "is_", "has_", "check_", "find_")

    # Internal names: specific read operations
    internal_names = {
        "status", "diff", "log", "branches", "remotes",
        "tags", "stash_list", "ahead_behind"
    }

    if any(op_name.startswith(prefix) for prefix in internal_prefixes):
        return True

    return op_name in internal_names
```

**User Commands:**
- `commit`, `push`, `pull`, `fetch`, `merge`, `rebase`, `checkout`, `reset`, etc.
- User explicitly triggered these actions
- Always visible in Git Commands Panel

**Internal Commands:**
- `status`, `list_branches`, `list_commits`, `get_repository_info`, etc.
- Automatically executed for UI updates
- Filterable via "Intern" toggle in panel
- Displayed in muted/gray colors

### Signal Flow

```python
# 1. Git operation is called
git_wrapper.push(branch="main")

# 2. Decorator intercepts
@log_git_operation
def push(...):
    # ... git operation

# 3. Decorator emits signal
emit_git_command(
    command="push",
    args={"branch": "main"},
    duration_ms=1234.5,
    success=True,
    backend="cli",
    stdout="To github.com:user/repo...",
    stderr="",
    source="user"
)

# 4. Signal emitted
git_events.command_executed.emit(
    "push", {"branch": "main"}, 1234.5, True,
    "cli", "To github.com...", "", "user"
)

# 5. UI receives signal
def _on_git_command_executed(self, command, args, duration, ...):
    # Update Git Commands Panel
    self._git_command_panel.add_command(...)
```

### Output Capturing

**CLI Backend:**
- Real stdout/stderr from `subprocess.run()`
- Captured in thread-local storage
- Retrieved by decorator after command execution

**pygit2 Backend:**
- No real stdout/stderr (library calls, not subprocess)
- Synthetic messages generated by `_generate_pygit2_output()`
- Examples:
  - `checkout`: "Switched to branch 'main'"
  - `commit`: "[abc1234] Commit created"
  - `merge`: "Fast-forward merge from 'feature'"

### Panel Features

**Filtering:**
- Text filter searches in command and args (case-insensitive)
- Intern toggle filters internal commands
- Sort toggle (newest/oldest first)

**Display:**
- Timestamp (HH:MM:SS)
- Full command with humanized args
- Duration with color-coding (< 1s normal, < 10s yellow, ≥ 10s orange)
- Success/error indicator (✓/✗)
- Backend indicator (CLI label if CLI backend)
- German explanation of what command does

**Output Panel:**
- Split-view with command list on left, output on right
- Click command to view stdout/stderr
- stderr displayed in red
- Copy/Save buttons for output
- Collapsible splitter

**Error Highlighting:**
- Failed commands have red background tint
- Left red border (3px)
- ERROR label in display
- Automatically shows detailed stderr

### Performance Considerations

**Caching:**
- `get_working_directory_status()` uses cache (TTL: 2-5s)
- Prevents excessive status checks
- Cache invalidated after write operations

**Filtering:**
- Commands logged but not displayed if filtered
- "Intern" toggle hides/shows without re-fetching
- Filter search is case-insensitive substring match

**Memory:**
- Panel stores last 100 commands
- Older commands automatically removed
- CommandData objects are lightweight (< 1KB each)

### Testing Implications

**Unit Tests:**
- Mock `emit_git_command()` to verify events
- Check that decorator captures correct parameters
- Verify source detection logic

**E2E Tests:**
- Verify Git Commands Panel shows commands
- Test filter/sort/intern toggle functionality
- Verify output panel displays stdout/stderr

### Future Enhancements

Planned enhancements:
- **Re-Run Command** - Execute command again from panel
- **Export Log** - Save command history as JSON/CSV
- **Timestamp Toggle** - Relative vs absolute timestamps
- **Command Favorites** - Mark frequently used commands

---

## Conclusion

This architecture provides a solid foundation for a professional Git client with room for growth. The layered design ensures maintainability, the command pattern enables advanced features like undo/redo, and the plugin architecture allows for future extensibility.

Next steps: See [TECHNICAL_SPEC.md](TECHNICAL_SPEC.md) for detailed API specifications and implementation guidance.
