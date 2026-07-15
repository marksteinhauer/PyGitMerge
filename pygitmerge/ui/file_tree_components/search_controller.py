# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Search Controller for the File Tree View.

Manages all search functionality: filename glob matching, content search,
search history, advanced search dialog integration, and search options.
"""

from __future__ import annotations

import fnmatch
import logging
from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QMenu

from pygitmerge.core.content_search import FileSearchResult
from pygitmerge.ui.advanced_search_dialog import AdvancedSearchDialog, AdvancedSearchOptions

if TYPE_CHECKING:
    from pygitmerge.ui.file_tree_view import FileTreeView

logger = logging.getLogger(__name__)


class SearchController:
    """Manages all search functionality for the file tree view.

    Provides:
    - Filename glob pattern matching
    - Content search with async worker
    - Search history management
    - Advanced search dialog integration
    - Search option toggles (regex, case sensitive)
    """

    def __init__(self, view: FileTreeView) -> None:
        self._view = view

        # Search state
        self._search_text = ""
        self._search_mode = "filename"  # "filename" or "content"
        self._search_debounce_timer: QTimer | None = None

        # Content search state
        self._content_search_worker = None
        self._content_search_results: dict[Path, FileSearchResult] = {}

        # Content search options
        self._is_regex = False
        self._case_sensitive = False

        # Search history (max 10 items, most recent first)
        self._search_history: list[str] = []
        self._max_history_size = 10

        # Advanced search options
        self._advanced_search_options: AdvancedSearchOptions | None = None
        self._advanced_search_active = False

    # --- Search History ---

    def on_search_return_pressed(self):
        """Handle Enter key in search field - add to history."""
        text = self._view._search_input.text().strip()
        if text:
            self.add_to_search_history(text)

    def add_to_search_history(self, search_term: str):
        """Add a search term to history."""
        # Remove if already exists (to move to front)
        if search_term in self._search_history:
            self._search_history.remove(search_term)

        # Add to front
        self._search_history.insert(0, search_term)

        # Trim to max size
        if len(self._search_history) > self._max_history_size:
            self._search_history = self._search_history[: self._max_history_size]

    def show_search_history(self):
        """Show dropdown menu with recent searches."""
        if not self._search_history:
            # Show empty state
            menu = QMenu(self._view)
            action = menu.addAction(self._view.tr("No recent searches"))
            action.setEnabled(False)
            menu.exec(
                self._view._history_btn.mapToGlobal(self._view._history_btn.rect().bottomLeft())
            )
            return

        menu = QMenu(self._view)

        for search_term in self._search_history:
            # Truncate long search terms for display
            display_text = search_term if len(search_term) <= 40 else search_term[:37] + "..."
            action = menu.addAction(display_text)
            # Store full search term in action data
            action.setData(search_term)
            action.triggered.connect(
                lambda checked, term=search_term: self.on_history_item_selected(term)
            )

        menu.addSeparator()
        clear_action = menu.addAction(self._view.tr("Clear history"))
        clear_action.triggered.connect(self.clear_search_history)

        menu.exec(self._view._history_btn.mapToGlobal(self._view._history_btn.rect().bottomLeft()))

    def on_history_item_selected(self, search_term: str):
        """Fill search field with selected history item."""
        self._view._search_input.setText(search_term)
        self._view._search_input.setFocus()

    def clear_search_history(self):
        """Clear all search history."""
        self._search_history.clear()

    # --- Search Mode & Options ---

    def on_search_mode_changed(self, index: int):
        """Handle search mode combo change."""
        self._search_mode = self._view._search_mode_combo.currentData()
        # Show/hide search options based on mode
        if self._search_mode == "filename":
            self._view._search_options_widget.hide()
            self._view._search_input.setPlaceholderText(
                self._view.tr("Search files... (e.g., *.py, src/**/*.json)")
            )
            self._view._search_input.setToolTip(
                self._view.tr(
                    "Search for files using glob patterns:\n"
                    "- *.py → all Python files\n"
                    "- *test*.py → files with 'test' in the name\n"
                    "- src/**/*.json → JSON files in src and subdirs\n"
                    "- config.* → files named config with any extension"
                )
            )
        else:
            self._view._search_options_widget.show()
            self._view._search_input.setPlaceholderText(
                self._view.tr("Search in file contents... (e.g., TODO, class Foo)")
            )
            self._view._search_input.setToolTip(
                self._view.tr(
                    "Search for text inside files:\n"
                    "- TODO → files containing 'TODO'\n"
                    "- class Foo → files containing 'class Foo'\n"
                    "- _BW_ → files containing '_BW_'"
                )
            )
        # Re-apply search with new mode
        if self._search_text:
            self.apply_search(self._search_text)

    def on_regex_changed(self, state: int):
        """Handle regex checkbox change."""
        self._is_regex = bool(state)
        # Re-apply search if in content mode with active search
        if self._search_mode == "content" and self._search_text:
            self.apply_search(self._search_text)

    def on_case_sensitive_changed(self, state: int):
        """Handle case sensitivity checkbox change."""
        self._case_sensitive = bool(state)
        # Re-apply search if in content mode with active search
        if self._search_mode == "content" and self._search_text:
            self.apply_search(self._search_text)

    # --- Filename Search (Glob Pattern) ---

    def on_search_text_changed(self, text: str):
        """Handle search input text change with debouncing."""
        # Cancel previous timer
        if self._search_debounce_timer:
            self._search_debounce_timer.stop()

        # Start new debounce timer (300ms delay)
        self._search_debounce_timer = QTimer()
        self._search_debounce_timer.setSingleShot(True)
        self._search_debounce_timer.timeout.connect(lambda: self.apply_search(text))
        self._search_debounce_timer.start(300)

    def apply_search(self, text: str):
        """Apply search filter."""
        self._search_text = text.strip()

        # Cancel any running content search
        self.cancel_content_search()

        if not self._search_text:
            # No search - show all files with current filter
            self._content_search_results.clear()
            self._view._tree_widget.set_search_filter(None)
            self._view.refresh()
            return

        # Add to search history (debounced search triggers this)
        self.add_to_search_history(self._search_text)

        if self._search_mode == "filename":
            # Apply glob pattern filter
            self._content_search_results.clear()
            self._view._tree_widget.set_search_filter(self.matches_glob_pattern)
            self._view.refresh()
        else:
            # Content search - start async worker
            self._start_content_search()

    def matches_glob_pattern(self, file_path: Path) -> bool:
        """Check if file path matches the current glob search pattern.

        Args:
            file_path: Path to check

        Returns:
            True if the file matches the pattern
        """
        if not self._search_text:
            return True

        pattern = self._search_text
        path_str = str(file_path)
        name = file_path.name

        # Check if pattern contains glob characters
        has_glob_chars = any(c in pattern for c in "*?[{")

        # If pattern contains path separator or **, match full path
        if "/" in pattern or "\\" in pattern or "**" in pattern:
            # Use full path matching
            return fnmatch.fnmatch(path_str, pattern) or fnmatch.fnmatch(path_str, f"**/{pattern}")
        elif has_glob_chars:
            # Match against filename only with glob pattern
            return fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(name.lower(), pattern.lower())
        else:
            # Simple substring search (case-insensitive)
            return pattern.lower() in name.lower()

    # --- Content Search ---

    def _start_content_search(self):
        """Start async content search."""
        from pygitmerge.ui.workers import QtContentSearchWorker

        if not self._view._git_wrapper:
            return

        info = self._view._git_wrapper.get_repository_info()
        if not info.work_dir:
            return

        # Get all files to search
        include_ignored = not self._view._respect_gitignore
        files = self._view._git_wrapper.get_repository_files(include_ignored=include_ignored)

        if not files:
            logger.debug("No files to search")
            return

        # Clear previous results
        self._content_search_results.clear()

        # Show progress UI
        self._view._search_progress_widget.show()
        self._view._search_progress_bar.setRange(0, len(files))
        self._view._search_progress_bar.setValue(0)
        self._view._search_progress_label.setText(
            self._view.tr("Searching {count} files...").format(count=len(files))
        )

        # Create and start worker
        self._content_search_worker = QtContentSearchWorker(
            repo_path=info.work_dir,
            file_paths=files,
            query=self._search_text,
            is_regex=self._is_regex,
            case_sensitive=self._case_sensitive,
            parent=self._view,
        )

        # Connect signals
        self._content_search_worker.progress_update.connect(self._on_content_search_progress)
        self._content_search_worker.file_matched.connect(self._on_content_search_file_matched)
        self._content_search_worker.search_complete.connect(self._on_content_search_complete)
        self._content_search_worker.search_error.connect(self._on_content_search_error)

        # Start search
        self._content_search_worker.start()
        logger.debug(f"Started content search for: {self._search_text}")

    def cancel_content_search(self):
        """Cancel running content search."""
        if self._content_search_worker and self._content_search_worker.isRunning():
            self._content_search_worker.stop()
            self._content_search_worker.wait(1000)  # Wait up to 1 second
            logger.debug("Content search cancelled")

        self._content_search_worker = None
        self._view._search_progress_widget.hide()

    def _on_content_search_progress(self, current: int, total: int):
        """Handle content search progress update."""
        self._view._search_progress_bar.setValue(current)
        self._view._search_progress_label.setText(
            self._view.tr("Searching... {current}/{total}").format(current=current, total=total)
        )

    def _on_content_search_file_matched(self, result: FileSearchResult):
        """Handle content search file match - update tree incrementally."""
        self._content_search_results[result.path] = result
        # Update filter to include this file
        self._view._tree_widget.set_search_filter(self.matches_content_search)
        # Don't refresh entire tree - just note we have results
        logger.debug(f"Content match: {result.path} ({result.match_count} matches)")

    def _on_content_search_complete(self, results):
        """Handle content search completion."""
        self._view._search_progress_widget.hide()
        self._content_search_worker = None

        # Apply filter with results
        if self._content_search_results:
            self._view._tree_widget.set_search_filter(self.matches_content_search)
            self._view.refresh()
            self._view._search_progress_label.setText(
                self._view.tr("Found {count} files").format(count=len(self._content_search_results))
            )
        else:
            self._view._tree_widget.set_search_filter(lambda p: False)  # Show nothing
            self._view.refresh()

        logger.debug(
            f"Content search complete: {results.files_with_matches} files, "
            f"{results.total_matches} matches"
        )

    def _on_content_search_error(self, error: str):
        """Handle content search error."""
        self._view._search_progress_widget.hide()
        self._content_search_worker = None
        logger.error(f"Content search error: {error}")

    def matches_content_search(self, file_path: Path) -> bool:
        """Check if file has content search matches.

        Args:
            file_path: Path to check

        Returns:
            True if the file has matches
        """
        return file_path in self._content_search_results

    # --- Advanced Search ---

    def show_advanced_search(self):
        """Show advanced search dialog."""
        dialog = AdvancedSearchDialog(self._view)

        # Restore previous options if available
        if self._advanced_search_options:
            dialog.set_options(self._advanced_search_options)

        # Connect signal
        dialog.search_requested.connect(self._on_advanced_search_requested)

        dialog.exec()

    def _on_advanced_search_requested(self, options: AdvancedSearchOptions):
        """Handle advanced search request."""
        self._advanced_search_options = options
        self._advanced_search_active = True

        # Clear current simple search
        self._view._search_input.clear()

        # Start the advanced search
        self._start_advanced_search(options)

    def _start_advanced_search(self, options: AdvancedSearchOptions):
        """Start advanced search with the given options."""
        import os
        from datetime import datetime

        from pygitmerge.ui.workers import QtContentSearchWorker

        if not self._view._git_wrapper:
            return

        info = self._view._git_wrapper.get_repository_info()
        if not info.work_dir:
            return

        # Cancel any running search
        self.cancel_content_search()

        # Get all files
        include_ignored = not self._view._respect_gitignore
        all_files = self._view._git_wrapper.get_repository_files(include_ignored=include_ignored)

        if not all_files:
            return

        # Apply include/exclude filters
        filtered_files: list[Path] = []
        for file_path in all_files:
            # Check include patterns
            if options.include_patterns:
                included = any(
                    fnmatch.fnmatch(str(file_path), p) or fnmatch.fnmatch(file_path.name, p)
                    for p in options.include_patterns
                )
                if not included:
                    continue

            # Check exclude patterns
            if options.exclude_patterns:
                excluded = any(
                    fnmatch.fnmatch(str(file_path), p) or fnmatch.fnmatch(file_path.name, p)
                    for p in options.exclude_patterns
                )
                if excluded:
                    continue

            # Check filename pattern
            if options.filename_enabled and options.filename_pattern:
                pattern = options.filename_pattern
                path_str = str(file_path)
                name = file_path.name
                if "/" in pattern or "\\" in pattern or "**" in pattern:
                    if not (
                        fnmatch.fnmatch(path_str, pattern)
                        or fnmatch.fnmatch(path_str, f"**/{pattern}")
                    ):
                        continue
                elif not (
                    fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(name.lower(), pattern.lower())
                ):
                    continue

            # Check date filters
            if options.modified_after or options.modified_before:
                full_path = info.work_dir / file_path
                if full_path.exists():
                    mtime = datetime.fromtimestamp(os.path.getmtime(full_path))
                    mdate = mtime.date()
                    if options.modified_after and mdate < options.modified_after:
                        continue
                    if options.modified_before and mdate > options.modified_before:
                        continue

            filtered_files.append(file_path)

        # If no content search, just apply filename filter
        if not options.content_enabled or not options.content_query:
            # Set filter to show only filtered files
            self._content_search_results.clear()
            filtered_set = set(filtered_files)
            self._view._tree_widget.set_search_filter(lambda p: p in filtered_set)
            self._view.refresh()

            # Show result count
            self._view._search_progress_label.setText(
                self._view.tr("Found {count} files").format(count=len(filtered_files))
            )
            return

        # Start content search on filtered files
        if not filtered_files:
            logger.debug("No files to search after filtering")
            return

        # Clear previous results
        self._content_search_results.clear()

        # Show progress UI
        self._view._search_progress_widget.show()
        self._view._search_progress_bar.setRange(0, len(filtered_files))
        self._view._search_progress_bar.setValue(0)
        self._view._search_progress_label.setText(
            self._view.tr("Searching {count} files...").format(count=len(filtered_files))
        )

        # Calculate max file size in bytes
        max_file_size = options.max_file_size_mb * 1024 * 1024

        # Create and start worker
        self._content_search_worker = QtContentSearchWorker(
            repo_path=info.work_dir,
            file_paths=filtered_files,
            query=options.content_query,
            is_regex=options.content_is_regex,
            case_sensitive=options.content_case_sensitive,
            max_file_size=max_file_size,
            parent=self._view,
        )

        # Connect signals
        self._content_search_worker.progress_update.connect(self._on_content_search_progress)
        self._content_search_worker.file_matched.connect(self._on_content_search_file_matched)
        self._content_search_worker.search_complete.connect(self._on_content_search_complete)
        self._content_search_worker.search_error.connect(self._on_content_search_error)

        # Start search
        self._content_search_worker.start()
        logger.debug(f"Started advanced content search for: {options.content_query}")
