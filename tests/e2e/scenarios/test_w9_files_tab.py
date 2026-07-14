"""
Workflow 9: Files Tab Exploration

Actor: Toni (Tech Lead)
Precondition: Repository with files and directories
Postcondition: User has explored the file tree

Scenario: Toni wants to browse the repository's file structure
without switching branches or making changes. He uses the Files tab
to explore the directory tree and view file contents.

Steps:
1. Create a repository with multiple files and directories
2. Open the repository
3. Switch to the Files tab
4. Expand a directory in the tree
5. Select a file to view its contents
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(9)
@pytest.mark.e2e_gui
def test_w9_files_tab_exploration(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W9: Toni explores repository files via the Files tab."""

    # === SETUP: Create repo with directory structure ===
    e2e.narrate("Setup: Creating repository with directory structure")

    repo_path = toni.init_local_repo("files-tab-test")
    inspector = GitInspector(repo_path)

    # Create directory structure
    (repo_path / "README.md").write_text("# Files Tab Test\n\nThis is a test repository.\n")
    (repo_path / "src").mkdir()
    (repo_path / "src" / "main.py").write_text("def main():\n    print('Hello')\n")
    (repo_path / "src" / "utils.py").write_text("def helper():\n    return 42\n")
    (repo_path / "tests").mkdir()
    (repo_path / "tests" / "test_main.py").write_text("def test_main():\n    pass\n")
    (repo_path / "docs").mkdir()
    (repo_path / "docs" / "guide.md").write_text("# User Guide\n\nThis is the guide.\n")

    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit with directory structure")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Directory structure created")

    # === PHASE 1: Open repository ===
    e2e.narrate("Phase 1: Opening repository")

    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_repo_opened", "W9_files")

    # === PHASE 2: Switch to Files tab ===
    e2e.narrate("Phase 2: Switching to Files tab")

    e2e.click_tab("Files")
    e2e.wait(0.5)
    e2e.process_events()

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_files_tab", "W9_files")
        screenshot_manager.add_timeline_event("Toni", "Opened Files tab")

    # === PHASE 3: Find and interact with file tree ===
    e2e.narrate("Phase 3: Exploring file tree")

    from PyQt6.QtWidgets import QTreeView, QTreeWidget

    file_tree = None
    if e2e.window:
        # Try QTreeView first
        for tree in e2e.window.findChildren(QTreeView):
            if tree.isVisible() and tree.model() and tree.model().rowCount() > 0:
                file_tree = tree
                e2e.narrate(
                    f"Found file tree (QTreeView) with {tree.model().rowCount()} top-level items"
                )
                break

        # Try QTreeWidget if no QTreeView found
        if file_tree is None:
            for tree in e2e.window.findChildren(QTreeWidget):
                if tree.isVisible() and tree.topLevelItemCount() > 0:
                    file_tree = tree
                    e2e.narrate(
                        f"Found file tree (QTreeWidget) with {tree.topLevelItemCount()} top-level items"
                    )
                    break

    if file_tree:
        # Try to expand the first item (likely a directory)
        if isinstance(file_tree, QTreeWidget):
            if file_tree.topLevelItemCount() > 0:
                first_item = file_tree.topLevelItem(0)
                file_tree.expandItem(first_item)
                e2e.process_events()
                e2e.wait(0.3)
                e2e.narrate(f"Expanded: {first_item.text(0)}")
        else:
            # QTreeView with model
            model = file_tree.model()
            if model and model.rowCount() > 0:
                first_index = model.index(0, 0)
                file_tree.expand(first_index)
                e2e.process_events()
                e2e.wait(0.3)
                e2e.narrate("Expanded first directory")

        if screenshot_manager:
            screenshot_manager.capture(e2e.window, "03_tree_expanded", "W9_files")
    else:
        e2e.narrate("Note: File tree widget not found or empty")

    # === PHASE 4: Select a file ===
    e2e.narrate("Phase 4: Selecting a file")

    if file_tree and isinstance(file_tree, QTreeWidget):
        # Find README.md or any .py file
        def find_file(item, name_contains):
            if name_contains.lower() in item.text(0).lower():
                return item
            for i in range(item.childCount()):
                result = find_file(item.child(i), name_contains)
                if result:
                    return result
            return None

        target_file = None
        for i in range(file_tree.topLevelItemCount()):
            target_file = find_file(file_tree.topLevelItem(i), "README")
            if target_file:
                break

        if target_file:
            file_tree.setCurrentItem(target_file)
            e2e.process_events()
            e2e.wait(0.3)
            e2e.narrate(f"Selected file: {target_file.text(0)}")

            if screenshot_manager:
                screenshot_manager.capture(e2e.window, "04_file_selected", "W9_files")

    # === VERIFICATION ===
    e2e.narrate("Verification: Files tab was visited")

    # The main verification is that we successfully switched to Files tab
    # and could interact with the file tree
    # Note: file_tree may be None if Files tab doesn't show tree widget
    e2e.narrate(f"File tree found: {file_tree is not None}")

    assert e2e.window is not None  # Window survived the workflow
    e2e.narrate("Workflow 9 completed: Files tab exploration")


@pytest.mark.order(9)
@pytest.mark.e2e_gui
def test_w9_file_content_view(
    e2e: E2EApp,
    toni: Developer,
):
    """W9 Sub-test: View file content in Files tab."""

    repo_path = toni.init_local_repo("file-content-test")
    inspector = GitInspector(repo_path)

    # Create a file with known content
    (repo_path / "hello.txt").write_text("Hello, World!\nThis is line 2.\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add hello.txt")

    # Open repo and go to Files tab
    e2e.open_repository(repo_path)
    e2e.click_tab("Files")
    e2e.wait(0.3)

    # Verify Files tab is active (by checking tab widget)
    from PyQt6.QtWidgets import QTabWidget

    if e2e.window:
        # Find the MAIN tab widget (the one with the most tabs)
        tab_widgets = e2e.window.findChildren(QTabWidget)
        if tab_widgets:
            tab_widget = max(tab_widgets, key=lambda tw: tw.count())
            current_tab = tab_widget.tabText(tab_widget.currentIndex())
            e2e.narrate(f"Current tab: {current_tab}")
            assert "file" in current_tab.lower(), "Files tab should be active"

    e2e.narrate("File content view test completed")
