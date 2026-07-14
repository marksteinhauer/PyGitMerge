# Changelog

All notable changes to PyGitMerge will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Internationalization (i18n)** - Multi-language support for UI and documentation
  - Language selection in Settings → Appearance → Language
  - Supported languages: English, Deutsch, Español
  - 1698 translated UI strings per language (92% coverage)
  - Qt Linguist workflow with `.ts` source and `.qm` compiled files
  - User documentation translated (47 files per language)
  - `scripts/update_translations.sh` for translation maintenance
  - `pygitmerge/utils/i18n.py` - Language management with QTranslator
- **Merge Files** - Professional two-file merge tool for arbitrary files
  - New **Tools → Merge Files** menu item (`Ctrl+Shift+M`)
  - Context menu: "Merge with Another File..." on single file selection
  - Context menu: "Merge Selected Files..." on two-file selection
  - `FileMergeDialog` - File picker with 2-way/3-way merge strategy selection
  - `MergeResultDialog` - Four save destinations: overwrite left/right, new file, or clipboard
  - Automatic backup creation before overwriting (format: `filename.backup-YYYYMMDD-HHMMSS`)
  - Preview pane showing first 20 lines with statistics
  - `MergeEditor.load_from_files()` - Load arbitrary files for merging (not just Git conflicts)
  - `create_backup()` API in `pygitmerge.core.file_operations`
  - Full integration with existing MergeEditor (Undo/Redo, Syntax highlighting, Word-diff)
- User documentation: [docs/user/features/merge-files.md](docs/user/features/merge-files.md)
- **Compare Files** - Professional file comparison with powerful ignore options
  - New **Tools → Compare Files** menu item (`Ctrl+Shift+C`)
  - Context menu: "Compare with Another File..." on single file selection
  - Context menu: "Compare Selected Files..." on two-file selection
  - `FileCompareDialog` - File picker with ignore options and recent comparisons
  - Ignore options: whitespace changes, case differences, comments (25+ languages)
  - Syntax highlighting selection with auto-detection
  - Recent comparisons list (last 10, persisted via QSettings):
    - Single-click loads files into picker
    - Double-click loads and compares immediately
  - Opens `UnifiedDiffDialog` with preprocessed content
  - Binary file detection and error handling
  - Language auto-detection for comment removal
  - Supports repository files (relative paths) and external files
- **Compare Directories** - Recursive directory tree comparison (KILLER FEATURE)
  - New **Tools → Compare Directories** menu item (`Ctrl+Shift+D`)
  - `DirectoryCompareDialog` - Full-featured directory comparison
  - Recursive scanning with hash-based comparison (MD5)
  - Tree view with status icons:
    - ✓ Identical (green) - Matching content hashes
    - ≠ Modified (yellow) - Different content
    - ← Only Left (blue) - File exists only in left directory
    - → Only Right (blue) - File exists only in right directory
  - Filter panel: Show/hide Identical, Modified, Only Left, Only Right files
  - Statistics footer: Total files, Identical, Modified, Only Left, Only Right
  - Context menu actions:
    - **View Diff**: Opens `FileCompareDialog` with ignore options for individual files
    - **Copy to Right**: Synchronize file from left to right directory
    - **Copy to Left**: Synchronize file from right to left directory
  - Full directory structure display with expand/collapse
  - Binary file support (hash-based comparison works for any file type)
  - Unique capability not found in VS Code, GitKraken, or most Git tools
  - Essential for comparing branches, backups, migrations, or deployments
- **Diff Preprocessing** - Core module for applying ignore options before comparison
  - `pygitmerge.core.diff_preprocessing` module
  - `preprocess_for_diff()` - Apply ignore options (whitespace, case, comments)
  - `detect_language_from_filename()` - Auto-detect language from file extension
  - Supports 25+ programming languages for comment removal
  - Modular preprocessing pipeline
- **Directory Compare Core** - Core module for directory scanning and comparison
  - `pygitmerge.core.directory_compare` module
  - `compare_directories()` - Recursive directory tree comparison
  - `FileStatus` enum: IDENTICAL, MODIFIED, ONLY_LEFT, ONLY_RIGHT
  - `FileComparisonResult` dataclass with full comparison details
  - MD5 hash-based comparison for efficiency and accuracy
  - Optional ignore patterns (glob-based)
- User documentation:
  - [docs/user/features/file-compare.md](docs/user/features/file-compare.md)
  - [docs/user/features/directory-compare.md](docs/user/features/directory-compare.md)
- Developer documentation:
  - Extended TECHNICAL_SPEC.md with FileCompareDialog and DirectoryCompareDialog APIs
  - Extended ARCHITECTURE.md with detailed component descriptions and design rationale

### Changed
- Fixed code references throughout the developer documentation
- Verified all documentation against the actual codebase
- Extended TECHNICAL_SPEC.md with File Merge APIs and components

## [1.0.22] - 2026-01-25

### Changed
- Refactored Merge Editor: Extracted keyboard shortcuts, search, and toolbar to separate modules
- Improved diff block navigation to show all changes (not just conflicts)
- Block types (changed vs added) are now navigated separately

### Fixed
- Accept Left/Right buttons now work correctly for green (added) blocks
- Lambda capture bug in Delete Line context menu
- Duplicate lines in diff alignment

## [1.0.21] - 2026-01-25

### Added
- VS Code-style syntax highlighting for dark theme
- File list dialog for handling large change sets (>100 files)
- Helpful dialog when llama-cpp-python is missing
- Proxy support for AI assistant model downloads
- Dynamic cache TTL based on repository size

### Changed
- Improved repository management and clone workflow
- Optimized repository opening with background threading and caching

### Fixed
- Tags now sorted by commit date instead of alphabetically
- Proxy dialog no longer shows on download cancel

## [1.0.20] - 2026-01-22

### Added
- Git CLI backend for improved Windows performance (75x faster than pygit2)
- Backend selection in Settings > Advanced > Git Backend

## [1.0.19] - 2026-01-22

### Changed
- Code cleanup and bug fixes from code review

## [1.0.18] - 2026-01-22

### Fixed
- Broken links in user documentation
- Synced requirements.txt with pyproject.toml

## [1.0.17] - 2026-01-22

### Fixed
- CI: Added missing dependencies (diff-match-patch, keyring)
- CI: Fixed Python embedded zip paths
- CI: Made llama-cpp-python optional

## [1.0.16] - 2026-01-22

### Changed
- Replaced PyInstaller with embedded Python to avoid antivirus false positives

## [1.0.15] - 2026-01-22

### Added
- Performance optimizations
- Proxy dialog for model downloads

## [1.0.14] - 2026-01-21

### Added
- Lazy loading for file tree
- Deferred heavy initialization for faster startup

### Fixed
- Word-diff for aligned views (now defaults to off)
- Tests adapted for lazy loading changes
- Assistant visibility handler for uninitialized backends
- Mutable dict default in dataclass

## [1.0.13] - 2026-01-21

### Fixed
- Proactive hint action mapping and button styling
- Settings dialog minimum height increased

## [1.0.12] - 2026-01-21

### Fixed
- Onboarding tour buttons not clickable

## [1.0.11] - 2026-01-21

### Changed
- Windows deployment switched from --onefile to --onedir

## [1.0.10] - 2026-01-21

### Added
- Documentation 2030: Modern guidance system with proactive hints
- Proper modality for all critical dialogs

### Fixed
- Onboarding tour popup modality
- Onboarding tour popup transparent corners

## [1.0.9] - 2026-01-21

### Added
- Comprehensive credential system for Git operations (Keyring integration)
- File tree filters and expand/collapse functionality

### Fixed
- Proxy error diagnostics for corporate environments
- Model download UX with progress polling

## [1.0.8] - 2026-01-20

### Added
- Model selection in AI assistant settings
- GPU detection for AI assistant
- Enhanced RAG (Retrieval Augmented Generation)
- Proxy authentication dialog for model downloads

### Fixed
- Dynamic model name and size display in download section
- Model selection persistence and reload
- Chat bubbles restored in assistant
- Token overflow in assistant

## [1.0.7] - 2026-01-20

### Added
- Industry-standard keyboard shortcuts for merge editor (Alt+Left/Right)

### Changed
- Unified terminology in merge editor
- Major merge editor improvements and refactoring

### Fixed
- Conflict detection and diff alignment
- Ruff linting errors

### Removed
- Word Wrap feature from Merge Editor

## [1.0.6] - 2026-01-18

### Fixed
- Windows build: version, splash, and llama_cpp issues

## [1.0.5] - 2026-01-18

### Fixed
- Windows build improvements for splash and llama_cpp

## [1.0.4] - 2026-01-18

### Fixed
- Build configuration improvements

## [1.0.3] - 2026-01-18

### Fixed
- Initial build fixes

## [1.0.2] - 2026-01-18

### Fixed
- Initial release fixes

## [1.0.0] - 2026-01-18

### Added
- Initial release of PyGitMerge
- Three-way merge editor with visual conflict resolution
- Branch management with remote tracking
- Commit history with graph visualization
- Stash management
- Tag management
- AI-powered coding assistant (local LLM)
- Dark and light theme support
- Cross-platform support (Windows, macOS, Linux)

[Unreleased]: https://github.com/andreasfreyer/GITclient/compare/v1.0.22...HEAD
[1.0.22]: https://github.com/andreasfreyer/GITclient/compare/v1.0.21...v1.0.22
[1.0.21]: https://github.com/andreasfreyer/GITclient/compare/v1.0.20...v1.0.21
[1.0.20]: https://github.com/andreasfreyer/GITclient/compare/v1.0.19...v1.0.20
[1.0.19]: https://github.com/andreasfreyer/GITclient/compare/v1.0.18...v1.0.19
[1.0.18]: https://github.com/andreasfreyer/GITclient/compare/v1.0.17...v1.0.18
[1.0.17]: https://github.com/andreasfreyer/GITclient/compare/v1.0.16...v1.0.17
[1.0.16]: https://github.com/andreasfreyer/GITclient/compare/v1.0.15...v1.0.16
[1.0.15]: https://github.com/andreasfreyer/GITclient/compare/v1.0.14...v1.0.15
[1.0.14]: https://github.com/andreasfreyer/GITclient/compare/v1.0.13...v1.0.14
[1.0.13]: https://github.com/andreasfreyer/GITclient/compare/v1.0.12...v1.0.13
[1.0.12]: https://github.com/andreasfreyer/GITclient/compare/v1.0.11...v1.0.12
[1.0.11]: https://github.com/andreasfreyer/GITclient/compare/v1.0.10...v1.0.11
[1.0.10]: https://github.com/andreasfreyer/GITclient/compare/v1.0.9...v1.0.10
[1.0.9]: https://github.com/andreasfreyer/GITclient/compare/v1.0.8...v1.0.9
[1.0.8]: https://github.com/andreasfreyer/GITclient/compare/v1.0.7...v1.0.8
[1.0.7]: https://github.com/andreasfreyer/GITclient/compare/v1.0.6...v1.0.7
[1.0.6]: https://github.com/andreasfreyer/GITclient/compare/v1.0.5...v1.0.6
[1.0.5]: https://github.com/andreasfreyer/GITclient/compare/v1.0.4...v1.0.5
[1.0.4]: https://github.com/andreasfreyer/GITclient/compare/v1.0.3...v1.0.4
[1.0.3]: https://github.com/andreasfreyer/GITclient/compare/v1.0.2...v1.0.3
[1.0.2]: https://github.com/andreasfreyer/GITclient/compare/v1.0.0...v1.0.2
[1.0.0]: https://github.com/andreasfreyer/GITclient/releases/tag/v1.0.0
