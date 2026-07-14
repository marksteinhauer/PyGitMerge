"""
E2E Test Logger - Strukturiertes Logging für GUI-Tests.

Protokolliert GUI-Aktionen, Dialoge und Verifikationen
in menschenlesbarem und maschinenlesbarem Format.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Literal


@dataclass
class LogEntry:
    """Ein einzelner Log-Eintrag."""

    timestamp: str
    category: Literal["GUI", "DIALOG", "VERIFY", "SETUP", "TEST"]
    type: str
    action: str
    params: dict = field(default_factory=dict)
    success: bool = True
    details: dict = field(default_factory=dict)
    warning: str | None = None


@dataclass
class DialogEvent:
    """Dialog-Ereignis."""

    type: str  # QInputDialog, QMessageBox, MergeDialog, etc.
    title: str
    opened_at: str
    closed_at: str | None = None
    result: str | None = None  # OK, Cancel, Yes, No
    inputs: dict = field(default_factory=dict)


@dataclass
class Verification:
    """Eine Verifikation."""

    timestamp: str
    method: str
    params: dict
    expected: Any
    actual: Any
    passed: bool


class E2ELogger:
    """
    Strukturierter Logger für E2E Tests.

    Protokolliert GUI-Aktionen, Dialoge und Verifikationen
    in menschenlesbarem und maschinenlesbarem Format.
    """

    # Bekannte GUI-Aktionen für Coverage-Tracking
    KNOWN_GUI_ACTIONS = [
        "open_repository",
        "close_repository",
        "clone_repository",
        "click_tab",
        "click_menu",
        "click_button",
        "click_toolbar_button",
        "create_branch",
        "delete_branch",
        "checkout_branch",
        "rename_branch",
        "stage_all",
        "stage_file",
        "unstage_all",
        "unstage_file",
        "commit",
        "amend_commit",
        "merge_branch",
        "abort_merge",
        "complete_merge",
        "rebase",
        "rebase_continue",
        "rebase_abort",
        "stash_save",
        "stash_apply",
        "stash_pop",
        "stash_drop",
        "fetch",
        "pull",
        "push",
        "create_tag",
        "delete_tag",
        "cherry_pick",
        "revert_commit",
        "refresh",
        "discard_changes",
    ]

    KNOWN_DIALOGS = [
        "QInputDialog",
        "QMessageBox",
        "QFileDialog",
        "MergeDialog",
        "RebaseDialog",
        "StashDialog",
        "PushDialog",
        "CloneDialog",
        "RemoteDialog",
        "SettingsDialog",
        "BranchCompareDialog",
        "CommitCompareDialog",
        "ConflictResolutionDialog",
        "VersionSelectorDialog",
    ]

    KNOWN_TABS = ["History", "Changes", "Files"]

    def __init__(self, log_dir: Path, run_name: str | None = None):
        """
        Initialisiert den Logger.

        Args:
            log_dir: Verzeichnis für Log-Dateien
            run_name: Optional - Name des Test-Runs
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.run_id = run_name or f"e2e_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.log_file = self.log_dir / f"{self.run_id}.log"
        self.json_file = self.log_dir / f"{self.run_id}.json"

        self._entries: list[LogEntry] = []
        self._dialogs: list[DialogEvent] = []
        self._verifications: list[Verification] = []
        self._current_test: str | None = None
        self._test_start_time: datetime | None = None
        self._tests: list[dict] = []

        # Coverage Tracking
        self._action_counts: dict[str, int] = {a: 0 for a in self.KNOWN_GUI_ACTIONS}
        self._dialog_counts: dict[str, int] = {d: 0 for d in self.KNOWN_DIALOGS}
        self._tab_counts: dict[str, int] = {t: 0 for t in self.KNOWN_TABS}
        self._menu_clicks: dict[str, int] = {}
        self._warnings: list[str] = []

        # Python Logger für Datei
        self._setup_file_logger()

        self._log_header()

    def _setup_file_logger(self):
        """Richtet den File-Logger ein."""
        self._file_logger = logging.getLogger(f"e2e.{self.run_id}")
        self._file_logger.setLevel(logging.DEBUG)

        # Clear existing handlers to avoid duplicates on re-initialization
        self._file_logger.handlers.clear()

        # File Handler
        fh = logging.FileHandler(self.log_file, encoding="utf-8")
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(logging.Formatter("%(message)s"))
        self._file_logger.addHandler(fh)

        # Also to Console (INFO level only)
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(logging.Formatter("%(message)s"))
        self._file_logger.addHandler(ch)

    def _log_header(self):
        """Schreibt den Log-Header."""
        self._file_logger.info("=" * 80)
        self._file_logger.info(f"E2E TEST RUN - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self._file_logger.info("=" * 80)
        self._file_logger.info("")

    def _timestamp(self) -> str:
        """Gibt aktuellen Timestamp zurück."""
        return datetime.now().strftime("%H:%M:%S.%f")[:-3]

    def _iso_timestamp(self) -> str:
        """Gibt ISO Timestamp zurück."""
        return datetime.now().isoformat()

    # === Test Lifecycle ===

    def test_start(self, test_name: str, developer: str | None = None):
        """Markiert Test-Start."""
        self._current_test = test_name
        self._test_start_time = datetime.now()

        self._file_logger.info(f"[{self._timestamp()}] === TEST START: {test_name} ===")
        if developer:
            self._file_logger.info(f"[{self._timestamp()}] [SETUP] Developer: {developer}")

    def test_end(self, status: str = "PASSED"):
        """Markiert Test-Ende."""
        if self._current_test and self._test_start_time:
            duration = (datetime.now() - self._test_start_time).total_seconds()
            self._file_logger.info(
                f"[{self._timestamp()}] === TEST END: {self._current_test} === "
                f"{status} ({duration:.3f}s)"
            )
            self._file_logger.info("")

            self._tests.append(
                {
                    "name": self._current_test,
                    "status": status,
                    "duration_seconds": duration,
                }
            )

        self._current_test = None
        self._test_start_time = None

    # === GUI Actions ===

    def gui_action(
        self,
        action: str,
        params: dict | None = None,
        success: bool = True,
        category: str = "GUI",
    ):
        """
        Protokolliert eine GUI-Aktion.

        Args:
            action: Name der Aktion (z.B. "create_branch")
            params: Parameter der Aktion
            success: Ob erfolgreich
            category: Kategorie (GUI, REPO, BRANCH, etc.)
        """
        params = params or {}

        # Coverage tracking
        if action in self._action_counts:
            self._action_counts[action] += 1

        # Format params für Log
        param_str = ", ".join(f"{k}={v!r}" for k, v in params.items())
        status = "-> SUCCESS" if success else "-> FAILED"

        self._file_logger.info(f"[{self._timestamp()}] [{category}] {action}({param_str}) {status}")

        self._entries.append(
            LogEntry(
                timestamp=self._iso_timestamp(),
                category=category,
                type=action,
                action=action,
                params=params,
                success=success,
            )
        )

    def tab_switch(self, tab_name: str):
        """Protokolliert Tab-Wechsel."""
        if tab_name in self._tab_counts:
            self._tab_counts[tab_name] += 1

        self.gui_action("click_tab", {"tab": tab_name}, category="GUI:TAB")

    def menu_click(self, menu: str, item: str):
        """Protokolliert Menü-Klick."""
        key = f"{menu} > {item}"
        self._menu_clicks[key] = self._menu_clicks.get(key, 0) + 1
        self._action_counts["click_menu"] += 1

        self.gui_action("click_menu", {"menu": menu, "item": item}, category="GUI:MENU")

    # === Dialogs ===

    def dialog_open(self, dialog_type: str, title: str = ""):
        """Protokolliert Dialog-Öffnung."""
        if dialog_type in self._dialog_counts:
            self._dialog_counts[dialog_type] += 1

        self._file_logger.info(f'[{self._timestamp()}]   -> [DIALOG:OPEN] {dialog_type} "{title}"')

        self._dialogs.append(
            DialogEvent(type=dialog_type, title=title, opened_at=self._iso_timestamp())
        )

    def dialog_input(self, field_name: str, value: str):
        """Protokolliert Dialog-Eingabe."""
        self._file_logger.info(
            f'[{self._timestamp()}]   -> [DIALOG:INPUT] {field_name} = "{value}"'
        )

        if self._dialogs:
            self._dialogs[-1].inputs[field_name] = value

    def dialog_close(self, result: str = "OK"):
        """Protokolliert Dialog-Schließung."""
        self._file_logger.info(f"[{self._timestamp()}]   -> [DIALOG:CLOSE] {result} clicked")

        if self._dialogs:
            self._dialogs[-1].closed_at = self._iso_timestamp()
            self._dialogs[-1].result = result

    def dialog_not_opened(self, expected_dialog: str, reason: str = "direct method call"):
        """Warnung wenn erwarteter Dialog nicht geöffnet wurde."""
        warning = f"{expected_dialog} not opened - {reason}"
        self._warnings.append(warning)

        self._file_logger.warning(
            f"[{self._timestamp()}]   -> [DIALOG:OPEN] {expected_dialog} "
            f"<- WARNING: NOT OPENED! ({reason})"
        )

    # === Verifications ===

    def verify(
        self,
        method: str,
        params: dict,
        expected: Any,
        actual: Any,
        passed: bool | None = None,
    ):
        """
        Protokolliert eine Verifikation.

        Args:
            method: Name der Verifikationsmethode
            params: Parameter
            expected: Erwarteter Wert
            actual: Tatsächlicher Wert
            passed: Ob bestanden (auto-berechnet wenn None)
        """
        if passed is None:
            passed = expected == actual

        symbol = "[OK]" if passed else "[FAIL]"

        # Format für Log
        if isinstance(actual, bool):
            actual_str = "TRUE" if actual else "FALSE"
        elif isinstance(actual, list | dict):
            actual_str = f"{len(actual)} items"
        else:
            actual_str = str(actual)

        self._file_logger.info(
            f"[{self._timestamp()}]   -> [VERIFY] {method} -> {actual_str} {symbol}"
        )

        self._verifications.append(
            Verification(
                timestamp=self._iso_timestamp(),
                method=method,
                params=params,
                expected=expected,
                actual=actual,
                passed=passed,
            )
        )

    # === Warnings ===

    def warning(self, message: str):
        """Protokolliert eine Warnung."""
        self._warnings.append(message)
        self._file_logger.warning(f"[{self._timestamp()}] WARNING: {message}")

    # === Finalization ===

    def write_summary(self):
        """Schreibt Coverage-Zusammenfassung."""
        self._file_logger.info("")
        self._file_logger.info("=" * 80)
        self._file_logger.info("COVERAGE SUMMARY")
        self._file_logger.info("=" * 80)

        # GUI Actions
        self._file_logger.info("GUI Actions:")
        for action, count in sorted(self._action_counts.items()):
            symbol = "[OK]" if count > 0 else "[--]"
            self._file_logger.info(f"  {symbol} {action}: {count}x")

        # Dialogs
        self._file_logger.info("\nDialogs Opened:")
        for dialog, count in sorted(self._dialog_counts.items()):
            symbol = "[OK]" if count > 0 else "[--]"
            important = dialog in ["MergeDialog", "StashDialog", "RebaseDialog"]
            warning = " <- WARNING!" if count == 0 and important else ""
            self._file_logger.info(f"  {symbol} {dialog}: {count}x{warning}")

        # Tabs
        self._file_logger.info("\nTabs Visited:")
        for tab, count in sorted(self._tab_counts.items()):
            symbol = "[OK]" if count > 0 else "[--]"
            self._file_logger.info(f"  {symbol} {tab}: {count}x")

        # Menu Clicks
        if self._menu_clicks:
            self._file_logger.info("\nMenu Items Clicked:")
            for item, count in sorted(self._menu_clicks.items()):
                self._file_logger.info(f"  [OK] {item}: {count}x")
        else:
            self._file_logger.info("\nMenu Items Clicked: NONE <- WARNING: No menu tests!")

        # Warnings
        if self._warnings:
            self._file_logger.info("\nWARNINGS:")
            for w in self._warnings:
                self._file_logger.info(f"  - {w}")

    def write_json(self):
        """Schreibt JSON-Log."""
        data = {
            "run_id": self.run_id,
            "timestamp": datetime.now().isoformat(),
            "tests": self._tests,
            "coverage": {
                "gui_actions": self._action_counts,
                "dialogs_opened": self._dialog_counts,
                "tabs_visited": self._tab_counts,
                "menu_items_clicked": self._menu_clicks,
                "warnings": self._warnings,
            },
            "entries": [asdict(e) for e in self._entries],
            "verifications": [asdict(v) for v in self._verifications],
        }

        with open(self.json_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        self._file_logger.info(f"\nJSON Log: {self.json_file}")

    def finalize(self):
        """Finalisiert den Log."""
        self.write_summary()
        self.write_json()

        self._file_logger.info("")
        self._file_logger.info("=" * 80)
        self._file_logger.info(f"Log written to: {self.log_file}")
        self._file_logger.info("=" * 80)


# === Singleton für einfachen Zugriff ===

_logger: E2ELogger | None = None


def get_logger() -> E2ELogger | None:
    """Gibt den globalen E2E Logger zurück (oder None wenn nicht initialisiert)."""
    global _logger
    return _logger


def init_logger(log_dir: Path, run_name: str | None = None) -> E2ELogger:
    """Initialisiert den globalen Logger."""
    global _logger
    _logger = E2ELogger(log_dir, run_name)
    return _logger


def reset_logger():
    """Setzt den Logger zurück (für neuen Test-Run)."""
    global _logger
    if _logger:
        _logger.finalize()
    _logger = None
