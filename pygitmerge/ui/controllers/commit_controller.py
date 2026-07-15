# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""
Commit controller.

Handles commit-related operations like revert, reset, and edit message.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QApplication, QMessageBox

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol

logger = logging.getLogger(__name__)


class CommitController:
    """
    Controller for commit operations.

    Handles:
    - Commit created event
    - Revert commit
    - Reset to commit (soft, mixed, hard)
    - Edit commit message (reword)
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def on_commit_created(self, commit_sha: str) -> None:
        """Handle commit created in changes view."""
        w = self._window
        if not w._git_wrapper:
            return

        short_sha = commit_sha[:8]

        # Refresh commit history to show new commit
        w._load_commits()
        # Refresh branches in case HEAD moved
        w._load_branches()
        # Refresh files view to update status indicators
        w._files_view.refresh()
        # Update status
        w._status_label.setText(w.tr("Commit created: {sha}").format(sha=short_sha))

        # Switch to History tab (index 0) to show the new commit
        w._tab_widget.setCurrentIndex(0)

        # Check if branch has a remote to push to
        repo_info = w._git_wrapper.get_repository_info()
        if not repo_info.has_remotes:
            # No remotes configured - just show success message
            QMessageBox.information(
                w,
                w.tr("Commit Created"),
                w.tr("Successfully created commit {sha}").format(sha=short_sha),
            )
            return

        # Check if branch has upstream
        try:
            ahead, behind = w._git_wrapper.get_ahead_behind()
            has_upstream = True
        except Exception:
            # No upstream configured
            has_upstream = False
            ahead = 0

        if not has_upstream:
            # No upstream - ask if user wants to publish the branch
            result = QMessageBox.question(
                w,
                w.tr("Commit Created - Publish Branch?"),
                w.tr(
                    "Successfully created commit {sha}\n\n"
                    "This branch does not have a remote tracking branch.\n\n"
                    "Do you want to publish this branch to the remote?"
                ).format(sha=short_sha),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if result == QMessageBox.StandardButton.Yes:
                self._do_push_after_commit(short_sha, set_upstream=True)
            return

        # Branch has upstream - ask if user wants to push
        result = QMessageBox.question(
            w,
            w.tr("Commit Created - Push Now?"),
            w.tr(
                "Successfully created commit {sha}\n\n"
                "Your branch is now {ahead} commit(s) ahead of the remote.\n\n"
                "Do you want to push now?"
            ).format(sha=short_sha, ahead=ahead),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if result == QMessageBox.StandardButton.Yes:
            self._do_push_after_commit(short_sha)

    def _do_push_after_commit(self, short_sha: str, set_upstream: bool = False) -> None:
        """
        Perform push after a commit operation.

        Args:
            short_sha: Short SHA of the new commit (for status messages)
            set_upstream: If True, set upstream tracking branch
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            action = w.tr("Publishing branch...") if set_upstream else w.tr("Pushing...")
            w._status_label.setText(action)
            QApplication.processEvents()

            w._git_wrapper.push(
                set_upstream=set_upstream,
                callbacks=w._remote_callbacks,
            )

            # Reload to reflect new state
            w._repository = w._git_wrapper.get_repository_info()
            w._update_repository_info()
            w._load_commits()
            w._load_branches()

            if set_upstream:
                w._status_label.setText(
                    w.tr("Commit {sha} created and branch published").format(sha=short_sha)
                )
                QMessageBox.information(
                    w,
                    w.tr("Branch Published"),
                    w.tr(
                        "Successfully created commit {sha} and published branch to remote."
                    ).format(sha=short_sha),
                )
            else:
                w._status_label.setText(
                    w.tr("Commit {sha} created and pushed").format(sha=short_sha)
                )
                QMessageBox.information(
                    w,
                    w.tr("Push Complete"),
                    w.tr("Successfully created commit {sha} and pushed to remote.").format(
                        sha=short_sha
                    ),
                )

            w._logger.info(f"Pushed after commit {short_sha}")

        except Exception as e:
            logger.exception(f"Push after commit failed: {e}")
            w._logger.exception(f"Failed to push after commit {short_sha}")
            QMessageBox.critical(
                w,
                w.tr("Push Failed"),
                w.tr(
                    "Commit was created successfully, but push failed:\n\n{error}\n\n"
                    "You can push manually later."
                ).format(error=str(e)),
            )
            w._status_label.setText(w.tr("Commit created, push failed"))

    def on_revert_commit(self, commit_sha: str) -> None:
        """
        Handle revert commit request.

        Args:
            commit_sha: SHA of the commit to revert
        """
        w = self._window
        if not w._git_wrapper:
            return

        # Get commit info for the dialog
        short_sha = commit_sha[:7]
        commit_info = w._git_wrapper.get_commit(commit_sha)
        commit_message = commit_info.message.split("\n")[0] if commit_info else "Unknown"

        # Truncate message if too long
        if len(commit_message) > 60:
            commit_message = commit_message[:57] + "..."

        # Confirm revert
        result = QMessageBox.question(
            w,
            w.tr("Revert Commit"),
            w.tr(
                "This will create a new commit that undoes the changes from:\n\n"
                "  {sha}: {message}\n\n"
                "Continue?"
            ).format(sha=short_sha, message=commit_message),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if result != QMessageBox.StandardButton.Yes:
            return

        try:
            w._status_label.setText(w.tr("Reverting {sha}...").format(sha=short_sha))
            QApplication.processEvents()

            revert_result = w._git_wrapper.revert_commit(commit_sha)

            if revert_result.success:
                # Revert completed successfully
                w._repository = w._git_wrapper.get_repository_info()
                w._update_repository_info()
                w._load_commits()
                w._changes_view.refresh()
                w._status_label.setText(w.tr("Successfully reverted {sha}").format(sha=short_sha))
                w._logger.info(f"Reverted commit {short_sha}")
                QMessageBox.information(
                    w,
                    w.tr("Revert Complete"),
                    w.tr("Successfully reverted commit {sha}.\n\nNew commit: {new_sha}").format(
                        sha=short_sha, new_sha=revert_result.new_commit_sha[:7]
                    ),
                )
            elif revert_result.has_conflicts:
                # Revert has conflicts
                w._changes_view.refresh()  # Refresh to show conflicted files
                w._status_label.setText(
                    w.tr("Revert conflicts: {count} file(s)").format(
                        count=len(revert_result.conflicted_files)
                    )
                )
                conflict_list = "\n".join(f"  • {f}" for f in revert_result.conflicted_files[:10])
                if len(revert_result.conflicted_files) > 10:
                    conflict_list += w.tr("\n  ... and {count} more").format(
                        count=len(revert_result.conflicted_files) - 10
                    )

                QMessageBox.warning(
                    w,
                    w.tr("Revert Conflicts"),
                    w.tr(
                        "Conflicts occurred during revert:\n\n{conflicts}\n\n"
                        "Resolve the conflicts in the Changes tab, then commit.\n"
                        "Or use 'Abort Revert' to cancel."
                    ).format(conflicts=conflict_list),
                )
                w._logger.warning(f"Revert conflicts: {revert_result.conflicted_files}")
            else:
                # Revert failed for other reason
                w._status_label.setText(w.tr("Revert failed"))
                QMessageBox.critical(
                    w,
                    w.tr("Revert Failed"),
                    w.tr("Revert failed:\n{message}").format(message=revert_result.message),
                )
                w._logger.error(f"Revert failed: {revert_result.message}")

        except Exception as e:
            w._logger.exception(f"Failed to revert commit {short_sha}")
            QMessageBox.critical(
                w,
                w.tr("Error"),
                w.tr("Failed to revert commit:\n{error}").format(error=e),
            )

    def on_reset_to_commit(self, commit_sha: str, mode: str) -> None:
        """
        Handle reset to commit request.

        Args:
            commit_sha: SHA of the target commit
            mode: Reset mode ("soft", "mixed", or "hard")
        """
        logger.info(f"[RESET DEBUG] on_reset_to_commit called: sha={commit_sha}, mode={mode}")

        w = self._window
        if not w._git_wrapper:
            logger.warning("[RESET DEBUG] No git_wrapper available, returning early")
            return

        short_sha = commit_sha[:7]
        commit_info = w._git_wrapper.get_commit(commit_sha)
        commit_message = commit_info.message.split("\n")[0] if commit_info else "Unknown"
        if len(commit_message) > 60:
            commit_message = commit_message[:57] + "..."

        if not self._confirm_reset(mode, short_sha, commit_message):
            logger.info(f"[RESET DEBUG] User cancelled reset (mode={mode})")
            w._status_label.setText(w.tr("Reset cancelled"))
            return

        logger.info(f"[RESET DEBUG] User confirmed reset, proceeding with mode={mode}")
        self._execute_reset(commit_sha, short_sha, mode)

    def _confirm_reset(self, mode: str, short_sha: str, commit_message: str) -> bool:
        """Show mode-appropriate confirmation dialog. Returns True if user confirmed."""
        w = self._window

        if mode == "soft":
            result = QMessageBox.question(
                w,
                w.tr("Soft Reset"),
                w.tr(
                    "This will move the branch pointer to:\n\n"
                    "  {sha}: {message}\n\n"
                    "Your changes will remain staged (in the index).\n\n"
                    "Continue?"
                ).format(sha=short_sha, message=commit_message),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            return result == QMessageBox.StandardButton.Yes

        if mode == "mixed":
            result = QMessageBox.question(
                w,
                w.tr("Mixed Reset"),
                w.tr(
                    "This will move the branch pointer to:\n\n"
                    "  {sha}: {message}\n\n"
                    "Your changes will be unstaged (kept in working directory).\n\n"
                    "⚠️ The index will be reset to match the target commit.\n\n"
                    "Continue?"
                ).format(sha=short_sha, message=commit_message),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            return result == QMessageBox.StandardButton.Yes

        if mode == "hard":
            return self._confirm_hard_reset(short_sha, commit_message)

        return False

    def _confirm_hard_reset(self, short_sha: str, commit_message: str) -> bool:
        """Show destructive hard-reset confirmation requiring the user to type 'RESET'."""
        from PyQt6.QtWidgets import QInputDialog

        w = self._window
        dialog_text = w.tr(
            "⚠️ DANGER: Hard Reset ⚠️\n\n"
            "This will reset everything to:\n\n"
            "  {sha}: {message}\n\n"
            "This will PERMANENTLY DELETE:\n"
            "  • All uncommitted changes in your working directory\n"
            "  • All staged changes in the index\n"
            "  • Any commits after {sha} on this branch\n\n"
            "⚠️ THIS CANNOT BE UNDONE! ⚠️\n\n"
            "Type 'RESET' (all caps) to confirm:"
        ).format(sha=short_sha, message=commit_message)

        text, ok = QInputDialog.getText(w, w.tr("⚠️ Confirm Hard Reset"), dialog_text)

        if ok and text != "RESET":
            QMessageBox.warning(
                w,
                w.tr("Confirmation Failed"),
                w.tr(
                    "You must type 'RESET' (all caps) to confirm hard reset.\n\n"
                    "Hard reset was cancelled."
                ),
            )
        return ok and text == "RESET"

    def _execute_reset(self, commit_sha: str, short_sha: str, mode: str) -> None:
        """Perform the git reset and show success/failure feedback."""
        w = self._window
        try:
            w._status_label.setText(
                w.tr("Resetting to {sha} ({mode})...").format(sha=short_sha, mode=mode)
            )
            QApplication.processEvents()

            logger.info(
                f"[RESET DEBUG] Calling git_wrapper.reset_to_commit({commit_sha}, mode={mode})"
            )
            w._git_wrapper.reset_to_commit(commit_sha, mode=mode)
            logger.info("[RESET DEBUG] reset_to_commit completed successfully")

            w._repository = w._git_wrapper.get_repository_info()
            w._update_repository_info()
            w._load_commits()
            w._changes_view.refresh()
            w._load_branches()

            w._status_label.setText(
                w.tr("Reset to {sha} ({mode})").format(sha=short_sha, mode=mode)
            )
            w._logger.info(f"Reset to {short_sha} (mode={mode})")

            self._show_reset_success(short_sha, mode)

        except Exception as e:
            logger.exception(f"[RESET DEBUG] Exception during reset: {e}")
            w._logger.exception(f"Failed to reset to {short_sha} ({mode})")
            QMessageBox.critical(
                w,
                w.tr("Reset Failed"),
                w.tr("Failed to reset to {sha}:\n\n{error}").format(sha=short_sha, error=str(e)),
            )
            w._status_label.setText(w.tr("Reset failed"))

    def _show_reset_success(self, short_sha: str, mode: str) -> None:
        """Show success message after reset, offering force push if branch is behind remote."""
        w = self._window
        mode_description = {
            "soft": w.tr("Changes remain staged"),
            "mixed": w.tr("Changes remain in working directory (unstaged)"),
            "hard": w.tr("All changes discarded"),
        }

        try:
            _ahead, behind = w._git_wrapper.get_ahead_behind()
        except Exception as e:
            logger.debug(f"[RESET DEBUG] Could not get ahead/behind: {e}")
            _ahead, behind = 0, 0

        if behind > 0:
            result = QMessageBox.question(
                w,
                w.tr("Reset Complete - Force Push Required"),
                w.tr(
                    "Successfully reset to {sha}\n\n"
                    "Mode: {mode}\n"
                    "{description}\n\n"
                    "⚠️ Your branch is now {behind} commit(s) behind the remote.\n\n"
                    "To update the remote, a force push is required.\n"
                    "This will overwrite the remote branch history.\n\n"
                    "Do you want to force push now?"
                ).format(
                    sha=short_sha,
                    mode=mode.capitalize(),
                    description=mode_description.get(mode, ""),
                    behind=behind,
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if result == QMessageBox.StandardButton.Yes:
                self._do_force_push_after_reset(short_sha)
        else:
            QMessageBox.information(
                w,
                w.tr("Reset Complete"),
                w.tr("Successfully reset to {sha}\n\nMode: {mode}\n{description}").format(
                    sha=short_sha,
                    mode=mode.capitalize(),
                    description=mode_description.get(mode, ""),
                ),
            )

    def _do_force_push_after_reset(self, short_sha: str) -> None:
        """
        Perform force push after a reset operation.

        Args:
            short_sha: Short SHA of the reset target (for status messages)
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._status_label.setText(w.tr("Force pushing after reset..."))
            QApplication.processEvents()

            w._git_wrapper.push(
                force=True,
                callbacks=w._remote_callbacks,
            )

            # Reload to reflect new state
            w._repository = w._git_wrapper.get_repository_info()
            w._update_repository_info()
            w._load_commits()
            w._load_branches()

            w._status_label.setText(w.tr("Reset to {sha} and force pushed").format(sha=short_sha))
            w._logger.info(f"Force pushed after reset to {short_sha}")

            QMessageBox.information(
                w,
                w.tr("Force Push Complete"),
                w.tr(
                    "Successfully force pushed to remote.\n\n"
                    "The remote branch now matches your local reset."
                ),
            )

        except Exception as e:
            logger.exception(f"Force push after reset failed: {e}")
            w._logger.exception(f"Failed to force push after reset to {short_sha}")
            QMessageBox.critical(
                w,
                w.tr("Force Push Failed"),
                w.tr(
                    "Reset was successful, but force push failed:\n\n{error}\n\n"
                    "You can manually push later using Push with 'Force push' option."
                ).format(error=str(e)),
            )
            w._status_label.setText(w.tr("Force push failed"))

    def on_edit_commit_message(self, commit_sha: str, current_message: str) -> None:
        """
        Handle edit commit message request.

        Args:
            commit_sha: SHA of the commit to edit
            current_message: Current commit message
        """
        w = self._window
        if not w._git_wrapper:
            return

        # Get commit info
        short_sha = commit_sha[:7]

        # Check if this is the HEAD commit
        head_sha = w._git_wrapper.get_head_sha()
        is_head = head_sha is not None and commit_sha == head_sha

        if not is_head:
            # This is an older commit - show explanation why we don't support it
            self._show_non_head_edit_dialog(short_sha)
            return

        # Show dialog to edit message
        from PyQt6.QtWidgets import QInputDialog

        new_message, ok = QInputDialog.getMultiLineText(
            w,
            w.tr("Edit Commit Message"),
            w.tr("Edit message for commit {sha}:\n").format(sha=short_sha),
            current_message,
        )

        if not ok or not new_message.strip():
            w._status_label.setText(w.tr("Edit cancelled"))
            return

        # Trim the message
        new_message = new_message.strip()

        # Determine whether the commit was already pushed BEFORE rewording.
        # Reword creates a new commit with a new SHA and _load_commits() rebuilds
        # _unpushed_shas with those new SHAs, so checking the original SHA
        # afterwards always reported "not pushed" and popped a force-push prompt
        # (default Yes) even for never-pushed commits (BUG-U4).
        was_already_pushed = commit_sha not in w._commit_view._unpushed_shas

        # Perform the reword
        try:
            w._status_label.setText(
                w.tr("Updating commit message for {sha}...").format(sha=short_sha)
            )
            QApplication.processEvents()

            w._git_wrapper.reword_commit_message(commit_sha, new_message)

            # Reload commits to show updated message
            w._load_commits()

            w._status_label.setText(w.tr("Updated commit message for {sha}").format(sha=short_sha))
            w._logger.info(f"Updated commit message for {short_sha}")

            # Show success with force-push option only if it was already pushed.
            repo_info = w._git_wrapper.get_repository_info()
            if was_already_pushed and repo_info.has_remotes:
                # Commit was already pushed - offer force push
                reply = QMessageBox.question(
                    w,
                    w.tr("Commit Message Updated - Force Push?"),
                    w.tr(
                        "Successfully updated commit message for {sha}\n\n"
                        "⚠️ IMPORTANT: This commit was already pushed!\n\n"
                        "⚠️ WARNING: Force pushing rewrites history on the remote!\n"
                        "Only do this if you're the only one working on this branch.\n\n"
                        "Do you want to Force Push now?"
                    ).format(sha=short_sha),
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.Yes,  # Default to Yes for convenience
                )

                if reply == QMessageBox.StandardButton.Yes:
                    # User wants to force push immediately
                    w._status_label.setText(w.tr("Force pushing..."))
                    QApplication.processEvents()
                    try:
                        # Call push through git ops controller
                        w._git_ops_controller._do_push(force=True)
                        w._status_label.setText(w.tr("Force pushed successfully"))
                    except Exception as push_error:
                        w._logger.exception("Force push failed after commit edit")
                        QMessageBox.critical(
                            w,
                            w.tr("Force Push Failed"),
                            w.tr("Failed to force push:\n\n{error}").format(error=push_error),
                        )
                        w._status_label.setText(w.tr("Force push failed"))
            else:
                QMessageBox.information(
                    w,
                    w.tr("Success"),
                    w.tr("Successfully updated commit message for {sha}").format(sha=short_sha),
                )

        except ValueError as e:
            # Non-HEAD commit - show helpful message
            w._logger.warning(f"Cannot reword non-HEAD commit: {e}")
            QMessageBox.warning(
                w,
                w.tr("Feature Not Available"),
                w.tr(
                    "Editing messages for older commits is not yet fully supported.\n\n"
                    "{error}\n\n"
                    "To edit older commit messages, use:\n"
                    "Git → Interactive Rebase from the menu"
                ).format(error=str(e)),
            )
            w._status_label.setText(w.tr("Reword failed - use Interactive Rebase"))

        except Exception as e:
            w._logger.exception(f"Failed to reword commit {short_sha}")
            QMessageBox.critical(
                w,
                w.tr("Reword Failed"),
                w.tr("Failed to update commit message for {sha}:\n\n{error}").format(
                    sha=short_sha, error=str(e)
                ),
            )
            w._status_label.setText(w.tr("Reword failed"))

    def _show_non_head_edit_dialog(self, short_sha: str) -> None:
        """Show dialog explaining why editing non-HEAD commits isn't supported."""
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import (
            QDialog,
            QHBoxLayout,
            QLabel,
            QPushButton,
            QTextEdit,
            QVBoxLayout,
        )

        w = self._window

        # Create custom dialog
        dialog = QDialog(w)
        dialog.setWindowTitle(w.tr("Edit Commit Message - Not Available"))
        dialog.setMinimumWidth(600)

        # Main layout
        layout = QVBoxLayout(dialog)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        # Icon and main text in horizontal layout
        top_layout = QHBoxLayout()
        top_layout.setSpacing(15)

        # Info icon (using Unicode character)
        icon_label = QLabel("ℹ️")
        icon_label.setStyleSheet("font-size: 32px;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        top_layout.addWidget(icon_label)

        # Text container
        text_layout = QVBoxLayout()
        text_layout.setSpacing(10)

        # Main message
        main_text = QLabel(
            w.tr("Editing messages for older commits is not supported in this dialog.")
        )
        main_text.setWordWrap(True)
        main_text.setStyleSheet("font-weight: bold; font-size: 11pt;")
        text_layout.addWidget(main_text)

        # Explanation
        explanation = QLabel(
            w.tr(
                "Commit {sha} is not HEAD (the most recent commit).\n\n"
                "Changing the message of an older commit requires rewriting Git history, "
                "which changes the SHA (unique ID) of this commit and all commits after it."
            ).format(sha=short_sha)
        )
        explanation.setWordWrap(True)
        text_layout.addWidget(explanation)

        top_layout.addLayout(text_layout, 1)
        layout.addLayout(top_layout)

        # Details section (initially hidden)
        details_text = QTextEdit()
        details_text.setReadOnly(True)
        details_text.setPlainText(
            """-------------------------------------------------------------------
  WHY IS THIS RISKY?
-------------------------------------------------------------------

\U0001f6a8 TEAM COLLABORATION PROBLEMS:

   \u2022 If other developers have already pulled these commits, their Git
     history will conflict with yours

   \u2022 This leads to merge problems, confusion, and frustrated colleagues

   \u2022 Everyone who has the old commits will need to reset their branches


\u26a0\ufe0f  CHANGED SHAs (COMMIT IDs):

   \u2022 All commits from this point forward get NEW SHAs

   \u2022 Any references to the old SHAs become invalid:
     - Issue tracker references (#123 fixed in abc123...)
     - Code review comments
     - Build/CI references
     - Documentation

   \u2022 Git treats them as completely different commits


\U0001f4a5 FORCE PUSH REQUIRED:

   \u2022 You'll need to force-push to overwrite the remote repository

   \u2022 Force-push can accidentally delete other people's work

   \u2022 No safety net - the old history is lost on the remote


-------------------------------------------------------------------
  WHAT SHOULD YOU DO INSTEAD?
-------------------------------------------------------------------

\u2705 FOR SINGLE USERS (or when you know what you're doing):

   \u2192 Use: Git \u2192 Interactive Rebase (from the menu)

   \u2192 This gives you full control over rewriting history safely

   \u2192 You can reword, reorder, squash, or drop commits

   \u2192 PyGitMerge's Interactive Rebase dialog guides you through it


\U0001f465 FOR TEAM PROJECTS:

   \u2192 Usually better to leave old commit messages unchanged

   \u2192 If you really need to change it:
     1. Coordinate with your team first
     2. Announce that you'll rewrite history
     3. Wait until everyone has pushed their changes
     4. Use Interactive Rebase
     5. Force-push and notify everyone to reset their branches

   \u2192 Consider if a new commit with a better explanation is simpler


-------------------------------------------------------------------
  SUMMARY
-------------------------------------------------------------------

Rewriting history is a powerful Git feature, but use it carefully!

HEAD commit messages can be changed safely (with git commit --amend).
Older commits require Interactive Rebase and coordination."""
        )
        details_text.setMinimumHeight(400)
        details_text.setMaximumHeight(400)
        details_text.setVisible(False)
        layout.addWidget(details_text)

        # Button layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        # Show/Hide Details button
        show_details_text = w.tr("Show Details...")
        hide_details_text = w.tr("Hide Details...")
        details_button = QPushButton(show_details_text)
        details_button.setDefault(False)

        def toggle_details():
            is_visible = details_text.isVisible()
            details_text.setVisible(not is_visible)
            details_button.setText(hide_details_text if not is_visible else show_details_text)
            # Adjust dialog size
            if not is_visible:
                dialog.setMinimumWidth(800)
            else:
                dialog.setMinimumWidth(600)
            dialog.adjustSize()

        details_button.clicked.connect(toggle_details)
        button_layout.addWidget(details_button)

        button_layout.addStretch()

        # OK button
        ok_button = QPushButton(w.tr("OK"))
        ok_button.setDefault(True)
        ok_button.clicked.connect(dialog.accept)
        button_layout.addWidget(ok_button)

        layout.addLayout(button_layout)

        dialog.exec()
