"""
Bug Test: Löschen eines Unterverzeichnisses mit Dateien verhindert Commit.

Szenario:
1. Repository mit einer Datei in einem Unterverzeichnis (committed)
2. Unterverzeichnis inkl. Datei löschen
3. Versuch, diese Änderung zu committen

Erwartung: Deletion sollte wie jede andere Änderung committbar sein.
Bug: stage_file() verwendet index.add() statt index.remove() für gelöschte Dateien.

Root Cause: In status_manager.py:406 wird index.add() verwendet, was nur für
existierende Dateien funktioniert. Für gelöschte Dateien muss index.remove()
verwendet werden.
"""

import shutil

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(32)
@pytest.mark.e2e_gui
def test_bug_stage_deleted_file(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """
    Bug: stage_file() schlägt fehl bei gelöschten Dateien.

    Der Bug tritt auf wenn:
    1. Eine Datei existiert und ist committed
    2. Die Datei wird gelöscht (extern, z.B. via Dateimanager)
    3. User versucht, die einzelne gelöschte Datei zu stagen (Doppelklick)

    Erwartet: Datei wird gestaged
    Tatsächlich: Fehler "could not find ... to stat"
    """

    # === SETUP ===
    e2e.narrate("Setup: Repository mit Datei in Unterverzeichnis erstellen")
    repo_path = toni.init_local_repo("stage-deleted-file-bug")
    inspector = GitInspector(repo_path)

    # Unterverzeichnis mit Datei erstellen
    subdir = repo_path / "subdir"
    subdir.mkdir()
    test_file = subdir / "test_file.txt"
    test_file.write_text("Test content\n")

    # Initial commit
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial: Add subdir with file")

    assert inspector.is_clean(), "Setup: Working dir should be clean"
    assert test_file.exists(), "Setup: Test file should exist"

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Datei committed")

    # === PHASE 1: Repository öffnen ===
    e2e.narrate("Phase 1: Repository öffnen")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    assert inspector.get_current_branch() == "main"

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_initial", "BUG_stage_deleted")

    # === PHASE 2: Datei löschen (simuliert externes Löschen) ===
    e2e.narrate("Phase 2: Datei extern löschen (simuliert Dateimanager)")

    test_file.unlink()  # Nur die Datei löschen, nicht das Verzeichnis

    assert not test_file.exists(), "Test file should be deleted"

    e2e.click_tab("Changes")
    e2e.refresh()
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_deletion", "BUG_stage_deleted")
        screenshot_manager.add_timeline_event("Test", "Datei gelöscht")

    # === PHASE 3: Prüfen, ob Deletion in Changes angezeigt wird ===
    e2e.narrate("Phase 3: Verifiziere, dass gelöschte Datei in Changes erscheint")

    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Git status:\n{status}")

    # Gelöschte Dateien werden mit ' D' (unstaged) markiert
    assert "D" in status, f"Deleted file should appear in status, got: {status}"
    assert "subdir/test_file.txt" in status, "Deleted file path should be in status"

    # === PHASE 4: KRITISCHER TEST - Einzelne gelöschte Datei stagen ===
    e2e.narrate("Phase 4: Versuche, die gelöschte Datei einzeln zu stagen (Doppelklick)")

    # HIER ist der Bug: stage_file() verwendet index.add() statt index.remove()
    # Das schlägt fehl mit: "could not find ... to stat"
    e2e.stage_file("test_file.txt")
    e2e.wait(0.3)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_after_stage", "BUG_stage_deleted")

    # Prüfen ob Datei tatsächlich gestaged wurde
    status_after = inspector._git("status", "--porcelain")
    e2e.narrate(f"Nach Staging:\n{status_after}")

    # Nach erfolgreichem Staging sollte 'D ' (staged deletion) angezeigt werden
    # Wenn Bug: Datei ist immer noch ' D' (unstaged)
    assert status_after.startswith("D ") or "D  subdir/test_file.txt" in status_after, (
        f"File should be staged (D in first column), got: {status_after}"
    )

    # === PHASE 5: Commit der Deletion ===
    e2e.narrate("Phase 5: Commit der Deletion")

    e2e.enter_commit_message("chore: Remove test file")
    e2e.commit()
    e2e.wait(1)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "04_after_commit", "BUG_stage_deleted")
        screenshot_manager.add_timeline_event("Test", "Commit durchgeführt")

    # === VERIFICATION ===
    e2e.narrate("Verification: Prüfe, ob Commit erfolgreich war")

    assert inspector.is_clean(), "Working dir should be clean after commit"
    assert inspector.commit_exists_with_message("Remove test file"), "Commit should exist"

    e2e.narrate("✓ Test bestanden: Gelöschte Datei konnte gestaged und committed werden")


@pytest.mark.order(33)
@pytest.mark.e2e_gui
def test_bug_stage_all_deleted_files_workaround(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """
    Workaround-Test: stage_all() funktioniert bei gelöschten Dateien.

    Dieser Test zeigt, dass stage_all() (index.add_all()) funktioniert,
    während stage_file() (index.add()) bei gelöschten Dateien fehlschlägt.

    Das ist der Workaround für User: "Stage All" verwenden statt Einzeldatei.
    """

    # === SETUP ===
    e2e.narrate("Setup: Repository mit mehreren Dateien erstellen")
    repo_path = toni.init_local_repo("stage-all-workaround")
    inspector = GitInspector(repo_path)

    # Mehrere Dateien in Unterverzeichnis erstellen
    subdir = repo_path / "src"
    subdir.mkdir()
    (subdir / "file1.txt").write_text("Content 1\n")
    (subdir / "file2.txt").write_text("Content 2\n")
    (subdir / "file3.txt").write_text("Content 3\n")

    # Initial commit
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial: Add source files")

    assert inspector.is_clean()

    # === PHASE 1: Repository öffnen ===
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_initial", "BUG_stage_all_workaround")

    # === PHASE 2: Gesamtes Verzeichnis löschen ===
    e2e.narrate("Phase 2: Gesamtes src-Verzeichnis löschen")

    shutil.rmtree(subdir)

    assert not subdir.exists()

    e2e.click_tab("Changes")
    e2e.refresh()
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_deletion", "BUG_stage_all_workaround")

    # === PHASE 3: Verifiziere Deletions ===
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Git status:\n{status}")

    deleted_lines = [line for line in status.split("\n") if "D" in line]
    assert len(deleted_lines) >= 3, f"Should have 3 deleted files, got: {deleted_lines}"

    # === PHASE 4: Workaround - stage_all() verwenden ===
    e2e.narrate("Phase 4: Workaround - Stage All verwenden (funktioniert!)")

    # stage_all() verwendet index.add_all(), das gelöschte Dateien korrekt behandelt
    e2e.stage_all()
    e2e.wait(0.3)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_staged", "BUG_stage_all_workaround")

    # Verifiziere, dass alle Dateien gestaged sind
    status_after = inspector._git("status", "--porcelain")
    e2e.narrate(f"Nach Stage All:\n{status_after}")

    # Alle 'D ' (staged deletions)
    staged_deletions = [line for line in status_after.split("\n") if line.startswith("D ")]
    assert len(staged_deletions) >= 3, f"All files should be staged, got: {status_after}"

    # === PHASE 5: Commit ===
    e2e.narrate("Phase 5: Commit")

    e2e.enter_commit_message("refactor: Remove src directory")
    e2e.commit()
    e2e.wait(1)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "04_after_commit", "BUG_stage_all_workaround")

    # === VERIFICATION ===
    assert inspector.is_clean(), "Working dir should be clean"
    assert inspector.commit_exists_with_message("Remove src directory")

    e2e.narrate("✓ Workaround funktioniert: stage_all() behandelt gelöschte Dateien korrekt")
