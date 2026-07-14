"""
ScreenshotManager - Screenshot Capture with Auto-Cleanup.

Manages screenshots for E2E tests with automatic cleanup of old test runs.
Generates HTML reports with timeline visualization.
"""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QWidget


class ScreenshotManager:
    """
    Manages screenshots with automatic cleanup.

    Keeps only the last N test runs and generates
    an HTML report for each run.
    """

    def __init__(self, base_dir: Path, max_runs: int = 5):
        """
        Initialize the screenshot manager.

        Args:
            base_dir: Base directory for screenshots
            max_runs: Maximum number of runs to keep
        """
        self.base_dir = Path(base_dir)
        self.max_runs = max_runs
        self.current_run_dir: Path | None = None
        self._screenshot_count = 0
        self._timeline_events: list[dict] = []

    def start_new_run(self) -> Path:
        """
        Start a new test run, cleanup old runs.

        Returns:
            Path to the run directory
        """
        self._cleanup_old_runs()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_run_dir = self.base_dir / f"run_{timestamp}"
        self.current_run_dir.mkdir(parents=True, exist_ok=True)
        self._screenshot_count = 0
        self._timeline_events = []

        print(f"Screenshot directory: {self.current_run_dir}")
        return self.current_run_dir

    def _cleanup_old_runs(self) -> None:
        """Keep only the last N runs."""
        if not self.base_dir.exists():
            self.base_dir.mkdir(parents=True, exist_ok=True)
            return

        runs = sorted(
            [d for d in self.base_dir.iterdir() if d.is_dir() and d.name.startswith("run_")],
            key=lambda d: d.name,
            reverse=True,
        )

        # Delete everything except the newest max_runs - 1 (leave room for current)
        for old_run in runs[self.max_runs - 1 :]:
            print(f"Cleaning up old test run: {old_run.name}")
            shutil.rmtree(old_run)

    def capture(self, widget: QWidget, name: str, workflow: str | None = None) -> Path | None:
        """
        Capture a screenshot of a widget.

        Args:
            widget: QWidget to capture
            name: Name for the screenshot
            workflow: Optional workflow name for subdirectory

        Returns:
            Path to the screenshot or None
        """
        if self.current_run_dir is None:
            return None

        subdir = self.current_run_dir
        if workflow:
            subdir = subdir / workflow
            subdir.mkdir(exist_ok=True)

        self._screenshot_count += 1
        filename = f"{self._screenshot_count:03d}_{name}.png"
        filepath = subdir / filename

        pixmap = widget.grab()
        pixmap.save(str(filepath))

        return filepath

    def add_timeline_event(
        self, developer: str, action: str, timestamp: datetime | None = None
    ) -> None:
        """
        Add an event to the timeline.

        Args:
            developer: Name of the developer (Toni, Peter, Maria)
            action: Description of the action
            timestamp: Timestamp (default: now)
        """
        self._timeline_events.append(
            {
                "developer": developer,
                "action": action,
                "timestamp": timestamp or datetime.now(),
            }
        )

    def generate_report(self) -> Path | None:
        """
        Generate HTML report with all screenshots.

        Returns:
            Path to the report or None
        """
        if self.current_run_dir is None:
            return None

        html_parts = [
            "<!DOCTYPE html>",
            "<html lang='de'>",
            "<head>",
            "<meta charset='UTF-8'>",
            "<title>E2E Test Report</title>",
            "<style>",
            "body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', "
            "Roboto, sans-serif; ",
            "       max-width: 1400px; margin: 0 auto; padding: 20px; background: #f5f5f5; }",
            "h1 { color: #333; border-bottom: 2px solid #007acc; padding-bottom: 10px; }",
            "h2 { color: #007acc; margin-top: 40px; }",
            ".screenshot { background: white; border-radius: 8px; padding: 15px; margin: 15px 0; ",
            "              box-shadow: 0 2px 4px rgba(0,0,0,0.1); }",
            ".screenshot img { max-width: 100%; border: 1px solid #ddd; border-radius: 4px; }",
            ".screenshot .caption { color: #666; margin-top: 10px; font-size: 14px; }",
            ".summary { background: #e8f4f8; padding: 20px; border-radius: 8px; "
            "margin-bottom: 30px; }",
            ".timestamp { color: #888; font-size: 12px; }",
            # Timeline CSS
            ".timeline { position: relative; padding: 20px 0; }",
            ".timeline-event { display: flex; align-items: center; padding: 10px; "
            "margin: 5px 0; border-radius: 4px; }",
            ".timeline-event.toni { background: #e3f2fd; border-left: 4px solid #2196f3; }",
            ".timeline-event.peter { background: #f3e5f5; border-left: 4px solid #9c27b0; }",
            ".timeline-event.maria { background: #e8f5e9; border-left: 4px solid #4caf50; }",
            ".time { font-family: monospace; margin-right: 15px; color: #666; }",
            ".developer { font-weight: bold; margin-right: 15px; min-width: 80px; }",
            "</style>",
            "</head>",
            "<body>",
            "<h1>E2E Test Report</h1>",
            "<div class='summary'>",
            f"<p><strong>Run:</strong> {self.current_run_dir.name}</p>",
            f"<p><strong>Zeit:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>",
            f"<p><strong>Screenshots:</strong> {self._screenshot_count}</p>",
            "</div>",
        ]

        # Timeline section
        if self._timeline_events:
            html_parts.append("<h2>Workflow Timeline</h2>")
            html_parts.append("<div class='timeline'>")

            for event in sorted(self._timeline_events, key=lambda e: e["timestamp"]):
                dev_class = event["developer"].lower()
                time_str = event["timestamp"].strftime("%H:%M:%S")

                html_parts.append(
                    f"<div class='timeline-event {dev_class}'>"
                    f"<span class='time'>{time_str}</span>"
                    f"<span class='developer'>{event['developer']}</span>"
                    f"<span class='action'>{event['action']}</span>"
                    f"</div>"
                )

            html_parts.append("</div>")

        # Screenshots by workflow
        for workflow_dir in sorted(self.current_run_dir.iterdir()):
            if workflow_dir.is_dir():
                html_parts.append(f"<h2>{workflow_dir.name.replace('_', ' ').title()}</h2>")

                for img in sorted(workflow_dir.glob("*.png")):
                    # Relative path for HTML
                    rel_path = f"{workflow_dir.name}/{img.name}"
                    caption = img.stem.split("_", 1)[1] if "_" in img.stem else img.stem

                    html_parts.append("<div class='screenshot'>")
                    html_parts.append(f"<img src='{rel_path}' alt='{caption}'>")
                    html_parts.append(f"<div class='caption'>{caption}</div>")
                    html_parts.append("</div>")

        # Screenshots in root directory
        root_screenshots = list(self.current_run_dir.glob("*.png"))
        if root_screenshots:
            html_parts.append("<h2>Allgemein</h2>")
            for img in sorted(root_screenshots):
                caption = img.stem.split("_", 1)[1] if "_" in img.stem else img.stem
                html_parts.append("<div class='screenshot'>")
                html_parts.append(f"<img src='{img.name}' alt='{caption}'>")
                html_parts.append(f"<div class='caption'>{caption}</div>")
                html_parts.append("</div>")

        html_parts.extend(["</body>", "</html>"])

        report_path = self.current_run_dir / "report.html"
        report_path.write_text("\n".join(html_parts))

        print(f"Report generated: {report_path}")
        return report_path
