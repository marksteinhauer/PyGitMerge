"""
E2E Test Report Generator.

Generates a comprehensive Markdown report after each E2E test run.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


class E2EReportGenerator:
    """
    Generates comprehensive E2E test reports in Markdown format.
    """

    def __init__(self, log_dir: Path, docs_dir: Path):
        """
        Initialize the report generator.

        Args:
            log_dir: Directory containing E2E log files
            docs_dir: Directory to write the report
        """
        self.log_dir = Path(log_dir)
        self.docs_dir = Path(docs_dir)
        self.docs_dir.mkdir(parents=True, exist_ok=True)

    def generate_report(
        self,
        test_results: dict[str, Any],
        logger_data: dict[str, Any] | None = None,
        test_files: list[Path] | None = None,
    ) -> Path:
        """
        Generate the E2E test report.

        Args:
            test_results: pytest test results
            logger_data: Data from E2ELogger (coverage, etc.)
            test_files: List of test files to analyze

        Returns:
            Path to the generated report
        """
        report_path = self.docs_dir / "E2E_TEST_REPORT.md"

        # Get logger data from JSON if not provided
        if logger_data is None:
            logger_data = self._load_latest_logger_data()

        # Analyze test files for quality metrics
        quality_metrics = {}
        if test_files:
            quality_metrics = self._analyze_test_quality(test_files)

        # Generate report content
        content = self._generate_content(test_results, logger_data, quality_metrics)

        # Write report
        report_path.write_text(content, encoding="utf-8")

        return report_path

    def _load_latest_logger_data(self) -> dict[str, Any] | None:
        """Load the latest logger JSON data."""
        json_files = sorted(self.log_dir.glob("*.json"), key=lambda p: p.stat().st_mtime)
        if not json_files:
            return None

        latest = json_files[-1]
        with open(latest, encoding="utf-8") as f:
            return json.load(f)

    def _analyze_test_quality(self, test_files: list[Path]) -> dict[str, Any]:
        """Analyze test files for quality metrics."""
        metrics = {
            "cli_calls": 0,
            "cli_calls_setup": 0,
            "cli_calls_workaround": 0,
            "file_writes": 0,
            "file_writes_setup": 0,
            "file_writes_workaround": 0,
            "details": [],
        }

        for test_file in test_files:
            if not test_file.exists():
                continue

            content = test_file.read_text(encoding="utf-8")
            lines = content.split("\n")

            file_metrics = {
                "file": test_file.name,
                "cli_calls": 0,
                "file_writes": 0,
                "in_setup": False,
            }

            in_setup_section = False
            in_fallback_section = False

            for i, line in enumerate(lines):
                # Detect setup sections
                if "# === SETUP" in line or "# Setup" in line.lower():
                    in_setup_section = True
                elif "# === PHASE" in line or "# ===" in line:
                    in_setup_section = False

                # Detect fallback/workaround sections
                if "fallback" in line.lower() or "workaround" in line.lower():
                    in_fallback_section = True
                elif line.strip().startswith("# ==="):
                    in_fallback_section = False

                # Count inspector._git() calls
                git_matches = re.findall(r"inspector\._git\(", line)
                if git_matches:
                    count = len(git_matches)
                    metrics["cli_calls"] += count
                    file_metrics["cli_calls"] += count
                    if in_setup_section:
                        metrics["cli_calls_setup"] += count
                    elif in_fallback_section:
                        metrics["cli_calls_workaround"] += count

                # Count .write_text() calls
                write_matches = re.findall(r"\.write_text\(", line)
                if write_matches:
                    count = len(write_matches)
                    metrics["file_writes"] += count
                    file_metrics["file_writes"] += count
                    if in_setup_section:
                        metrics["file_writes_setup"] += count
                    elif in_fallback_section:
                        metrics["file_writes_workaround"] += count

            if file_metrics["cli_calls"] > 0 or file_metrics["file_writes"] > 0:
                metrics["details"].append(file_metrics)

        return metrics

    def _generate_content(
        self,
        test_results: dict[str, Any],
        logger_data: dict[str, Any] | None,
        quality_metrics: dict[str, Any],
    ) -> str:
        """Generate the Markdown content."""
        lines = []

        # Header
        lines.append("# E2E Test Report")
        lines.append("")
        lines.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        lines.append("")

        # === 1. Summary ===
        lines.append("## 1. Zusammenfassung")
        lines.append("")
        lines.append(
            f"- **Datum/Uhrzeit:** {test_results.get('timestamp', datetime.now().isoformat())}"
        )
        lines.append(f"- **Tests bestanden:** {test_results.get('passed', 0)}")
        lines.append(f"- **Tests fehlgeschlagen:** {test_results.get('failed', 0)}")
        lines.append(f"- **Tests übersprungen:** {test_results.get('skipped', 0)}")
        lines.append(f"- **Gesamtlaufzeit:** {test_results.get('duration', 0):.2f}s")
        lines.append("")

        # === 2. Coverage Overview ===
        lines.append("## 2. Coverage Übersicht")
        lines.append("")

        if logger_data and "coverage" in logger_data:
            coverage = logger_data["coverage"]

            # GUI Actions
            gui_actions = coverage.get("gui_actions", {})
            covered_actions = sum(1 for v in gui_actions.values() if v > 0)
            total_actions = len(gui_actions)
            pct_actions = (covered_actions / total_actions * 100) if total_actions > 0 else 0
            lines.append(
                f"- **GUI Actions:** {covered_actions}/{total_actions} ({pct_actions:.0f}%)"
            )

            # Dialogs
            dialogs = coverage.get("dialogs_opened", {})
            covered_dialogs = sum(1 for v in dialogs.values() if v > 0)
            total_dialogs = len(dialogs)
            pct_dialogs = (covered_dialogs / total_dialogs * 100) if total_dialogs > 0 else 0
            lines.append(f"- **Dialoge:** {covered_dialogs}/{total_dialogs} ({pct_dialogs:.0f}%)")

            # Tabs
            tabs = coverage.get("tabs_visited", {})
            covered_tabs = sum(1 for v in tabs.values() if v > 0)
            total_tabs = len(tabs)
            pct_tabs = (covered_tabs / total_tabs * 100) if total_tabs > 0 else 0
            lines.append(f"- **Tabs:** {covered_tabs}/{total_tabs} ({pct_tabs:.0f}%)")

            # Menu Items
            menu_items = coverage.get("menu_items_clicked", {})
            total_menu = len(menu_items)
            lines.append(f"- **Menü-Items:** {total_menu} verschiedene")
        else:
            lines.append("*Keine Logger-Daten verfügbar*")

        lines.append("")

        # === 3. Workflow Overview ===
        lines.append("## 3. Workflow-Übersicht")
        lines.append("")
        lines.append("| Workflow | Beschreibung | Tests | Status |")
        lines.append("|----------|--------------|-------|--------|")

        workflow_info = {
            "W1": ("Basic Repository", "Repo öffnen, Branch erstellen, Commit"),
            "W2": ("Branch Workflow", "Branch erstellen, wechseln, löschen"),
            "W3": ("Parallel Development", "Merge-Konflikt erzeugen und lösen"),
            "W4": ("Hotfix Stash", "Stash save/pop während Hotfix"),
            "W5": ("Rebase", "Interactive Rebase"),
            "W6": ("Staging", "Dateien stagen/unstagen"),
            "W7": ("Commit Workflow", "Commit erstellen"),
            "W8": ("Merge Workflow", "Branch mergen"),
            "W9": ("Discard Changes", "Änderungen verwerfen"),
            "W10": ("Remote Operations", "Fetch"),
            "W11": ("Cherry Pick", "Commit cherry-picken"),
            "W12": ("Revert Commit", "Commit rückgängig machen"),
            "W13": ("Tag Operations", "Tags erstellen/löschen"),
            "W14": ("Amend Commit", "Commit ändern"),
            "W15": ("Branch Rename", "Branch umbenennen"),
            "W16": ("Additional Actions", "Weitere GUI-Aktionen"),
            "W17": ("Remote Actions", "Clone, Pull, Push"),
            "W18": ("Dialog Coverage", "Dialog-Tests"),
        }

        workflow_tests = test_results.get("workflows", {})

        for wf_id, (name, desc) in workflow_info.items():
            wf_data = workflow_tests.get(wf_id, {"count": 0, "passed": 0, "failed": 0})
            count = wf_data.get("count", 0)
            failed = wf_data.get("failed", 0)

            if count == 0:
                status = "-"
            elif failed > 0:
                status = "❌"
            else:
                status = "✅"

            lines.append(f"| {wf_id} | {name}: {desc} | {count} | {status} |")

        lines.append("")

        # === 4. Nicht abgedeckte Features ===
        lines.append("## 4. Nicht abgedeckte Features")
        lines.append("")

        if logger_data and "coverage" in logger_data:
            coverage = logger_data["coverage"]
            uncovered = []

            # GUI Actions
            for action, count in coverage.get("gui_actions", {}).items():
                if count == 0:
                    uncovered.append(f"GUI Action: `{action}`")

            # Dialogs
            for dialog, count in coverage.get("dialogs_opened", {}).items():
                if count == 0:
                    uncovered.append(f"Dialog: `{dialog}`")

            # Tabs
            for tab, count in coverage.get("tabs_visited", {}).items():
                if count == 0:
                    uncovered.append(f"Tab: `{tab}`")

            if uncovered:
                for item in uncovered:
                    lines.append(f"- {item}")
            else:
                lines.append("*Alle bekannten Features sind abgedeckt!* ✅")
        else:
            lines.append("*Keine Logger-Daten verfügbar*")

        lines.append("")

        # === 5. Test Quality ===
        lines.append("## 5. Test-Qualität")
        lines.append("")

        if quality_metrics:
            cli_total = quality_metrics.get("cli_calls", 0)
            cli_setup = quality_metrics.get("cli_calls_setup", 0)
            cli_workaround = quality_metrics.get("cli_calls_workaround", 0)
            cli_gui_bypass = cli_total - cli_setup - cli_workaround

            file_total = quality_metrics.get("file_writes", 0)
            file_setup = quality_metrics.get("file_writes_setup", 0)
            file_workaround = quality_metrics.get("file_writes_workaround", 0)
            file_gui_bypass = file_total - file_setup - file_workaround

            lines.append("### CLI-Aufrufe (`inspector._git()`)")
            lines.append(f"- **Gesamt:** {cli_total}")
            lines.append(f"- **Setup:** {cli_setup} (erwartete Test-Vorbereitung)")
            lines.append(f"- **Workaround/Fallback:** {cli_workaround} (GUI funktioniert nicht)")
            lines.append(f"- **Sonstige:** {cli_gui_bypass}")
            lines.append("")

            lines.append("### Direkte Datei-Manipulationen (`.write_text()`)")
            lines.append(f"- **Gesamt:** {file_total}")
            lines.append(f"- **Setup:** {file_setup} (erwartete Test-Vorbereitung)")
            lines.append(f"- **Workaround/Fallback:** {file_workaround}")
            lines.append(f"- **Sonstige:** {file_gui_bypass}")
            lines.append("")

            # Quality assessment
            lines.append("### Bewertung")
            if cli_workaround > 0 or file_workaround > 0:
                lines.append(
                    f"⚠️ **{cli_workaround + file_workaround}** CLI/Datei-Operationen sind Workarounds für fehlende GUI-Funktionalität."
                )
            else:
                lines.append(
                    "✅ Keine Workarounds erkannt - alle CLI/Datei-Operationen sind Test-Setup."
                )
        else:
            lines.append("*Keine Qualitätsmetriken verfügbar*")

        lines.append("")

        # === 6. Known Issues / TODOs ===
        lines.append("## 6. Bekannte Probleme / TODOs")
        lines.append("")

        if logger_data:
            warnings = logger_data.get("coverage", {}).get("warnings", [])
            if warnings:
                lines.append("### Logger-Warnungen")
                for w in warnings:
                    lines.append(f"- {w}")
                lines.append("")

        # Static known issues
        lines.append("### Bekannte Einschränkungen")
        lines.append("- `QFileDialog`: Native Datei-Dialoge sind schwer automatisiert testbar")
        lines.append("- `ConflictResolutionDialog`: Wird via MergeResolutionWindow getestet")
        lines.append("")

        # === 7. Links ===
        lines.append("## 7. Links")
        lines.append("")

        # Find latest files
        screenshot_reports = list(Path("docs/e2e_screenshots").glob("**/report.html"))
        if screenshot_reports:
            latest_screenshot = max(screenshot_reports, key=lambda p: p.stat().st_mtime)
            lines.append(f"- **Screenshot Report:** [{latest_screenshot}]({latest_screenshot})")

        json_files = sorted(self.log_dir.glob("*.json"), key=lambda p: p.stat().st_mtime)
        if json_files:
            latest_json = json_files[-1]
            lines.append(f"- **JSON Log:** [{latest_json.name}]({latest_json})")

        log_files = sorted(self.log_dir.glob("*.log"), key=lambda p: p.stat().st_mtime)
        if log_files:
            latest_log = log_files[-1]
            lines.append(f"- **Text Log:** [{latest_log.name}]({latest_log})")

        lines.append("")
        lines.append("---")
        lines.append("*Report generiert von `tests/e2e/framework/report_generator.py`*")

        return "\n".join(lines)


def generate_report_from_session(
    session,
    log_dir: Path,
    docs_dir: Path,
    test_files: list[Path] | None = None,
) -> Path:
    """
    Generate report from pytest session.

    Args:
        session: pytest session object
        log_dir: Directory containing E2E logs
        docs_dir: Directory for report output
        test_files: Optional list of test files to analyze

    Returns:
        Path to generated report
    """
    # Extract test results from session
    test_results = {
        "timestamp": datetime.now().isoformat(),
        "passed": 0,
        "failed": 0,
        "skipped": 0,
        "duration": 0.0,
        "workflows": {},
    }

    # Parse session results
    if hasattr(session, "testscollected"):
        for item in session.items:
            # Get workflow from test name
            wf_match = re.search(r"test_w(\d+)", item.name.lower())
            wf_id = f"W{wf_match.group(1)}" if wf_match else "Other"

            if wf_id not in test_results["workflows"]:
                test_results["workflows"][wf_id] = {"count": 0, "passed": 0, "failed": 0}

            test_results["workflows"][wf_id]["count"] += 1

            # Check result
            if hasattr(item, "rep_call"):
                if item.rep_call.passed:
                    test_results["passed"] += 1
                    test_results["workflows"][wf_id]["passed"] += 1
                elif item.rep_call.failed:
                    test_results["failed"] += 1
                    test_results["workflows"][wf_id]["failed"] += 1
                elif item.rep_call.skipped:
                    test_results["skipped"] += 1

    # Get duration
    if hasattr(session, "duration"):
        test_results["duration"] = session.duration

    # Generate report
    generator = E2EReportGenerator(log_dir, docs_dir)
    return generator.generate_report(test_results, test_files=test_files)
