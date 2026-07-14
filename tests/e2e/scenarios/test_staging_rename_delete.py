"""
Tests: Staging und Unstaging von umbenannten und gelöschten Dateien.

Ergänzt die bestehenden Tests:
- test_bug_subdirectory_deletion.py (Stage gelöschte Datei)
- test_w7_selective_staging.py (Selektives Staging modifizierter Dateien)

Neue Szenarien:
1. Unstage einer gestageten Deletion (via Unstage All)
2. Stage einer Umbenennung (via Stage All)
3. Unstage einer gestageten Umbenennung (via Unstage All)

Hinweis: unstage_file() (Double-Click auf Staged-Liste) funktioniert nicht
zuverlässig für gelöschte oder umbenannte Dateien. Die Tests verwenden daher
unstage_all() / click_button("Unstage All") für diese Fälle.
"""

import os

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(34)
@pytest.mark.e2e_gui
def test_unstage_deleted_file(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """
    Unstage einer gestageten Deletion über die GUI.

    Ablauf:
    1. Datei erstellen und committen
    2. Datei löschen
    3. Deletion stagen (stage_file)
    4. Deletion unstagen (Unstage All)
    5. Verifizieren: Datei ist wieder in "unstaged" als Delete
    """

    # === SETUP ===
    e2e.narrate("Setup: Repository mit einer Datei erstellen")
    repo_path = toni.init_local_repo("unstage-deleted-file")
    inspector = GitInspector(repo_path)

    (repo_path / "doomed.txt").write_text("This file will be deleted\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial: Add doomed.txt")

    assert inspector.is_clean()

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Datei committed")

    # === PHASE 1: Datei löschen ===
    e2e.narrate("Phase 1: Datei löschen")
    (repo_path / "doomed.txt").unlink()
    assert not (repo_path / "doomed.txt").exists()

    # === PHASE 2: Repository öffnen und Deletion anzeigen ===
    e2e.narrate("Phase 2: Repository öffnen")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)
    e2e.click_tab("Changes")
    e2e.refresh()
    e2e.wait(0.3)

    # Verifiziere: Datei ist unstaged deleted
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Status vor Staging:\n{status}")
    assert " D doomed.txt" in status, f"Should show unstaged deletion, got: {status}"

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_deletion_unstaged", "staging_delete")

    # === PHASE 3: Deletion stagen ===
    e2e.narrate("Phase 3: Gelöschte Datei stagen")
    e2e.stage_file("doomed.txt")
    e2e.wait(0.3)

    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Status nach Staging:\n{status}")
    assert "D  doomed.txt" in status, f"Should show staged deletion, got: {status}"

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_deletion_staged", "staging_delete")

    # === PHASE 4: Deletion unstagen via Doppelklick (unstage_file) ===
    e2e.narrate("Phase 4: Gestagete Deletion per Doppelklick unstagen")

    e2e.unstage_file("doomed.txt")
    e2e.refresh()
    e2e.wait(0.3)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_deletion_unstaged_again", "staging_delete")

    # === VERIFICATION ===
    e2e.narrate("Verification: Datei sollte wieder unstaged-deleted sein")
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Status nach Unstaging:\n{status}")

    assert " D doomed.txt" in status, (
        f"After unstaging, file should be unstaged deletion ( D), got: {status}"
    )

    # Datei darf nicht wiederhergestellt werden
    assert not (repo_path / "doomed.txt").exists(), (
        "Unstaging a deletion must not restore the file on disk"
    )

    e2e.narrate("✓ Unstage gelöschte Datei funktioniert korrekt")


@pytest.mark.order(35)
@pytest.mark.e2e_gui
def test_stage_renamed_file_via_stage_all(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """
    Stage einer Umbenennung über Stage All.

    Ablauf:
    1. Datei erstellen und committen
    2. Datei auf Disk umbenennen (os.rename)
    3. Stage All ausführen
    4. Verifizieren: Git erkennt die Umbenennung (R in diff --cached)
    5. Commit und Clean-Check

    Hinweis: stage_file() kann untracked Files nicht stagen (sucht nur in
    unstaged_changes). Daher muss stage_all() verwendet werden.
    """

    # === SETUP ===
    e2e.narrate("Setup: Repository mit Datei für Umbenennung erstellen")
    repo_path = toni.init_local_repo("stage-renamed-file")
    inspector = GitInspector(repo_path)

    (repo_path / "original.txt").write_text("Content for rename detection\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial: Add original.txt")

    assert inspector.is_clean()

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Datei committed")

    # === PHASE 1: Datei umbenennen ===
    e2e.narrate("Phase 1: Datei umbenennen (original.txt → renamed.txt)")
    os.rename(repo_path / "original.txt", repo_path / "renamed.txt")

    assert not (repo_path / "original.txt").exists()
    assert (repo_path / "renamed.txt").exists()

    # === PHASE 2: Repository öffnen ===
    e2e.narrate("Phase 2: Repository öffnen")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)
    e2e.click_tab("Changes")
    e2e.refresh()
    e2e.wait(0.3)

    # Vor Staging: Delete + Untracked
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Status vor Staging:\n{status}")
    assert " D original.txt" in status, f"Old file should show as deleted, got: {status}"
    assert "?? renamed.txt" in status, f"New file should show as untracked, got: {status}"

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_rename_unstaged", "staging_rename")

    # === PHASE 3: Stage All ===
    e2e.narrate("Phase 3: Stage All — Git sollte Umbenennung erkennen")
    e2e.stage_all()
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_rename_staged", "staging_rename")

    # === VERIFICATION ===
    e2e.narrate("Verification: Prüfe ob Git die Umbenennung erkennt")

    # diff --cached --name-status zeigt Renames als "R100\toriginal.txt\trenamed.txt"
    diff_status = inspector._git("diff", "--cached", "--name-status")
    e2e.narrate(f"diff --cached --name-status:\n{diff_status}")

    assert "R" in diff_status, f"Git should detect rename (R in diff), got: {diff_status}"
    assert "original.txt" in diff_status, f"Should reference old name, got: {diff_status}"
    assert "renamed.txt" in diff_status, f"Should reference new name, got: {diff_status}"

    # porcelain zeigt ebenfalls Rename
    porcelain = inspector._git("status", "--porcelain")
    e2e.narrate(f"porcelain status:\n{porcelain}")

    # === PHASE 4: Commit und Clean-Check ===
    e2e.narrate("Phase 4: Commit der Umbenennung")
    e2e.enter_commit_message("refactor: Rename original.txt to renamed.txt")
    e2e.commit()
    e2e.wait(1)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_rename_committed", "staging_rename")

    assert inspector.is_clean(), "Working dir should be clean after commit"
    assert inspector.commit_exists_with_message("Rename original.txt")

    e2e.narrate("✓ Umbenennung wurde korrekt gestaged und committed")


@pytest.mark.order(36)
@pytest.mark.e2e_gui
def test_unstage_renamed_file(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """
    Unstage einer gestageten Umbenennung per Doppelklick (unstage_file).

    Ablauf:
    1. Datei erstellen und committen
    2. Datei umbenennen
    3. Stage All (Git erkennt Rename)
    4. Unstage der neuen Datei per Doppelklick
    5. Verifizieren: Neue Datei untracked, alte bleibt staged als Deletion
    """

    # === SETUP ===
    e2e.narrate("Setup: Repository mit Datei für Umbenennung erstellen")
    repo_path = toni.init_local_repo("unstage-renamed-file")
    inspector = GitInspector(repo_path)

    (repo_path / "before.txt").write_text("Content for unstage rename test\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial: Add before.txt")

    assert inspector.is_clean()

    # === PHASE 1: Umbenennen und stagen ===
    e2e.narrate("Phase 1: Datei umbenennen und stagen")
    os.rename(repo_path / "before.txt", repo_path / "after.txt")

    e2e.open_repository(repo_path)
    e2e.wait(0.5)
    e2e.click_tab("Changes")
    e2e.refresh()
    e2e.wait(0.3)

    e2e.stage_all()
    e2e.wait(0.5)

    # Verifiziere: Rename ist gestaged (git diff erkennt Rename)
    diff_status = inspector._git("diff", "--cached", "--name-status")
    e2e.narrate(f"Nach Stage All (diff):\n{diff_status}")
    assert "R" in diff_status, f"Should show rename in diff, got: {diff_status}"

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_rename_staged", "unstage_rename")
        screenshot_manager.add_timeline_event("Test", "Rename gestaged")

    # === PHASE 2: Unstage der umbenannten Datei per Doppelklick ===
    e2e.narrate("Phase 2: Unstage der umbenannten Datei per Doppelklick")
    e2e.unstage_file("after.txt")
    e2e.refresh()
    e2e.wait(0.3)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_unstage", "unstage_rename")

    # === VERIFICATION ===
    e2e.narrate("Verification: after.txt sollte unstaged sein")
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Status nach Unstage:\n{status}")

    lines = [line for line in status.split("\n") if line.strip()]

    # after.txt sollte jetzt untracked sein (aus Index entfernt, existiert auf Disk)
    has_untracked_new = any(line.startswith("??") and "after.txt" in line for line in lines)

    # before.txt bleibt als staged Deletion (nur after.txt wurde unstaged)
    has_staged_deletion = any(line.startswith("D ") and "before.txt" in line for line in lines)

    e2e.narrate(
        f"Staged deletion of before.txt: {has_staged_deletion}, "
        f"Untracked after.txt: {has_untracked_new}"
    )

    assert has_untracked_new, f"after.txt should be untracked after unstaging. Got: {status}"
    assert has_staged_deletion, f"before.txt should remain staged as deletion. Got: {status}"

    e2e.narrate("✓ Unstage der umbenannten Datei per Doppelklick funktioniert")
