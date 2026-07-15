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
Performance Dashboard Dialog.

Shows performance statistics and identifies bottlenecks in a user-friendly GUI.
Follows PyGitMerge UI/UX guidelines and theme system.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialogButtonBox,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.utils.logging_config import PerfTimer, get_logger
from pygitmerge.utils.perf_analyzer import PerfAnalyzer, PerfLogParser, find_latest_perf_log

logger = get_logger(__name__)


class NumericTableWidgetItem(QTableWidgetItem):
    """QTableWidgetItem that sorts numerically based on UserRole data."""

    def __lt__(self, other):
        """Compare items numerically using UserRole data."""
        try:
            self_value = self.data(Qt.ItemDataRole.UserRole)
            other_value = other.data(Qt.ItemDataRole.UserRole)

            # If UserRole data exists, use it for comparison
            if self_value is not None and other_value is not None:
                return float(self_value) < float(other_value)

            # Fallback to string comparison
            return super().__lt__(other)
        except (ValueError, TypeError):
            # Fallback to string comparison if conversion fails
            return super().__lt__(other)


# Try to import pyqtgraph for charts (optional)
PYQTGRAPH_AVAILABLE = False
PYQTGRAPH_ERROR = None
pyqtgraph = None


def _try_import_pyqtgraph():
    """Try to import pyqtgraph for lightweight charting."""
    global PYQTGRAPH_AVAILABLE, PYQTGRAPH_ERROR, pyqtgraph

    try:
        import pyqtgraph as pg

        pyqtgraph = pg
        PYQTGRAPH_AVAILABLE = True
        logger.info(f"pyqtgraph version: {pg.__version__} loaded successfully")

        # Set default styles for better appearance
        pg.setConfigOptions(antialias=True)
        pg.setConfigOption("background", None)  # Transparent background
        pg.setConfigOption("foreground", "d")  # Dark foreground

        return True

    except ImportError as e:
        PYQTGRAPH_ERROR = f"Import failed: {e}"
        logger.warning(f"pyqtgraph import failed: {e}")
    except Exception as e:
        PYQTGRAPH_ERROR = f"Unexpected error: {e}"
        logger.warning(f"pyqtgraph setup failed: {e}", exc_info=True)

    return False


# Try import at module load
_try_import_pyqtgraph()


class PerformanceDashboard(BaseDialog):
    """
    Performance Dashboard Dialog.

    Shows performance metrics, bottlenecks, and recommendations.
    Follows PyGitMerge UI conventions (QGroupBox, theme-aware styling).
    """

    def __init__(self, parent=None):
        with PerfTimer("open_performance_dashboard"):
            super().__init__(parent, use_overlay=False)
            self.setWindowTitle(self.tr("Performance Dashboard"))
            self.setObjectName("performanceDashboard")
            self.setMinimumSize(800, 600)
            self.resize(950, 700)

            self._chart_canvas = None
            self._setup_ui()
            self._load_performance_data()

    def _setup_ui(self):
        """Setup the UI following PyGitMerge conventions."""
        layout = QVBoxLayout(self)

        # === Session Filter (at top) ===
        from PyQt6.QtWidgets import QComboBox

        filter_container = QWidget()
        filter_layout = QHBoxLayout(filter_container)
        filter_layout.setContentsMargins(12, 8, 12, 8)

        filter_label = QLabel(self.tr("Filter by Session:"))
        filter_layout.addWidget(filter_label)

        self._session_filter = QComboBox()
        self._session_filter.setObjectName("sessionFilterCombo")
        self._session_filter.addItem(self.tr("All Sessions (aggregated)"), None)
        self._session_filter.currentIndexChanged.connect(self._on_session_filter_changed)
        filter_layout.addWidget(self._session_filter, 1)

        filter_layout.addStretch()
        layout.addWidget(filter_container)

        # Tab Widget (like SettingsDialog)
        self._tab_widget = QTabWidget()
        self._tab_widget.setObjectName("performanceTabs")
        layout.addWidget(self._tab_widget)

        # === Overview Tab ===
        self._tab_widget.addTab(self._create_overview_tab(), self.tr("Overview"))

        # === Statistics Tab ===
        self._tab_widget.addTab(self._create_statistics_tab(), self.tr("Statistics"))

        # === Recommendations Tab ===
        self._tab_widget.addTab(self._create_recommendations_tab(), self.tr("Recommendations"))

        # === Anomalies Tab ===
        self._tab_widget.addTab(self._create_anomalies_tab(), self.tr("Anomalies"))

        # === Charts Tab (only if pyqtgraph is available) ===
        if PYQTGRAPH_AVAILABLE:
            self._tab_widget.addTab(self._create_charts_tab(), self.tr("Charts"))
        else:
            logger.info("Charts tab hidden - pyqtgraph not available (pip install pyqtgraph)")

        # === Sessions Tab ===
        self._tab_widget.addTab(self._create_sessions_tab(), self.tr("Sessions"))

        # === Button Box (standard PyGitMerge pattern) ===
        button_box = QDialogButtonBox()
        button_box.setObjectName("performanceButtonBox")

        self._refresh_btn = button_box.addButton(
            self.tr("Refresh"), QDialogButtonBox.ButtonRole.ActionRole
        )
        self._refresh_btn.clicked.connect(self._load_performance_data)

        self._export_btn = button_box.addButton(
            self.tr("Export Report"), QDialogButtonBox.ButtonRole.ActionRole
        )
        self._export_btn.clicked.connect(self._export_report)

        button_box.addButton(QDialogButtonBox.StandardButton.Close)
        button_box.rejected.connect(self.accept)

        layout.addWidget(button_box)

    def _create_overview_tab(self) -> QWidget:
        """Create the Overview tab with summary, tables, and recommendations."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(12)

        # === Filter Indicator ===
        self._filter_indicator = QLabel()
        self._filter_indicator.setObjectName("settingsHint")
        self._filter_indicator.setStyleSheet("font-weight: bold; color: #2196f3;")
        self._filter_indicator.setVisible(False)
        layout.addWidget(self._filter_indicator)

        # === Summary Group ===
        summary_group = QGroupBox(self.tr("Summary"))
        summary_layout = QVBoxLayout(summary_group)

        self._summary_label = QLabel()
        self._summary_label.setObjectName("performanceSummary")
        self._summary_label.setWordWrap(True)
        self._summary_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        summary_layout.addWidget(self._summary_label)

        layout.addWidget(summary_group)

        # === Issues Group (Critical + Slow combined) ===
        issues_group = QGroupBox(self.tr("Performance Issues"))
        issues_layout = QVBoxLayout(issues_group)

        # Status label (shown when no issues)
        self._issues_status = QLabel()
        self._issues_status.setObjectName("settingsHint")
        issues_layout.addWidget(self._issues_status)

        # Critical Issues Table
        self._critical_label = QLabel(self.tr("Critical Issues (>5s)"))
        self._critical_label.setProperty("class", "section-header-critical")
        self._critical_label.setVisible(False)
        issues_layout.addWidget(self._critical_label)

        self._critical_table = self._create_issues_table()
        self._critical_table.setVisible(False)
        issues_layout.addWidget(self._critical_table)

        # Slow Operations Table
        self._slow_label = QLabel(self.tr("Slow Operations (1-5s)"))
        self._slow_label.setProperty("class", "section-header-warning")
        self._slow_label.setVisible(False)
        issues_layout.addWidget(self._slow_label)

        self._slow_table = self._create_issues_table()
        self._slow_table.setVisible(False)
        issues_layout.addWidget(self._slow_table)

        layout.addWidget(issues_group)

        # Spacer
        layout.addStretch()

        scroll.setWidget(container)
        return scroll

    def _create_statistics_tab(self) -> QWidget:
        """Create the Statistics tab with operation statistics table."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(0)

        # === Statistics Group ===
        stats_group = QGroupBox(self.tr("Operation Statistics"))
        stats_layout = QVBoxLayout(stats_group)
        stats_layout.setContentsMargins(8, 8, 8, 8)

        self._stats_table = QTableWidget()
        self._stats_table.setObjectName("performanceStatsTable")
        self._stats_table.setColumnCount(5)
        self._stats_table.setHorizontalHeaderLabels(
            [
                self.tr("Operation"),
                self.tr("Count"),
                self.tr("Avg Duration (ms)"),
                self.tr("Max Duration (ms)"),
                self.tr("Trend (%)"),
            ]
        )
        self._configure_table(self._stats_table, stretch_first=True)

        # Enable sorting by clicking column headers
        self._stats_table.setSortingEnabled(True)

        # Let table expand to fill available space
        self._stats_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        stats_layout.addWidget(self._stats_table)
        layout.addWidget(stats_group)

        return container

    def _create_recommendations_tab(self) -> QWidget:
        """Create the Recommendations tab."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(0)

        # === Recommendations Group ===
        recs_group = QGroupBox(self.tr("Performance Recommendations"))
        recs_layout = QVBoxLayout(recs_group)
        recs_layout.setContentsMargins(8, 8, 8, 8)

        self._recs_container = QWidget()
        self._recs_layout = QVBoxLayout(self._recs_container)
        self._recs_layout.setContentsMargins(0, 0, 0, 0)
        self._recs_layout.setSpacing(8)

        recs_scroll = QScrollArea()
        recs_scroll.setWidget(self._recs_container)
        recs_scroll.setWidgetResizable(True)
        recs_scroll.setFrameShape(QFrame.Shape.NoFrame)

        # Let scroll area expand to fill available space
        recs_scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        recs_layout.addWidget(recs_scroll)
        layout.addWidget(recs_group)

        return container

    def _create_anomalies_tab(self) -> QWidget:
        """Create the Anomalies tab."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(0)

        # === Anomalies Group ===
        anomalies_group = QGroupBox(self.tr("Detected Anomalies"))
        anomalies_layout = QVBoxLayout(anomalies_group)
        anomalies_layout.setContentsMargins(8, 8, 8, 8)

        self._anomalies_container = QWidget()
        self._anomalies_layout = QVBoxLayout(self._anomalies_container)
        self._anomalies_layout.setContentsMargins(0, 0, 0, 0)
        self._anomalies_layout.setSpacing(8)

        anomalies_scroll = QScrollArea()
        anomalies_scroll.setWidget(self._anomalies_container)
        anomalies_scroll.setWidgetResizable(True)
        anomalies_scroll.setFrameShape(QFrame.Shape.NoFrame)

        # Let scroll area expand to fill available space
        anomalies_scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        anomalies_layout.addWidget(anomalies_scroll)
        layout.addWidget(anomalies_group)

        return container

    def _create_charts_tab(self) -> QWidget:
        """Create the Charts tab."""
        if PYQTGRAPH_AVAILABLE:
            # Create tab widget for multiple charts
            self._charts_tab_widget = QTabWidget()
            self._charts_tab_widget.setObjectName("chartsTabWidget")

            # Placeholder tabs (replaced when data loads)
            placeholder1 = QLabel(self.tr("Loading charts..."))
            placeholder1.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder1.setObjectName("settingsHint")

            placeholder2 = QLabel(self.tr("Loading charts..."))
            placeholder2.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder2.setObjectName("settingsHint")

            self._charts_tab_widget.addTab(placeholder1, self.tr("Time Series"))
            self._charts_tab_widget.addTab(placeholder2, self.tr("Duration Distribution"))

            return self._charts_tab_widget
        else:
            # Show helpful error message
            widget = QWidget()
            layout = QVBoxLayout(widget)

            error_widget = QWidget()
            error_layout = QVBoxLayout(error_widget)
            error_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            icon_label = QLabel("📊")
            icon_label.setStyleSheet("font-size: 48px;")
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            error_layout.addWidget(icon_label)

            title_label = QLabel(self.tr("Charts Unavailable"))
            title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
            title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            error_layout.addWidget(title_label)

            msg = self.tr(
                "pyqtgraph is required for charts.\n\nInstall with:\n  pip install pyqtgraph"
            )
            if PYQTGRAPH_ERROR:
                msg += self.tr("\n\nError: {error}").format(error=PYQTGRAPH_ERROR)

            error_label = QLabel(msg)
            error_label.setObjectName("settingsHint")
            error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            error_label.setWordWrap(True)
            error_layout.addWidget(error_label)

            layout.addWidget(error_widget)

            return widget

    def _create_sessions_tab(self) -> QWidget:
        """Create the Sessions tab with repository load session list."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(0)

        # === Info Label ===
        info_label = QLabel(
            self.tr(
                "Each row represents one repository load session. "
                "Normal sessions have ~18 operations and complete in <500ms."
            )
        )
        info_label.setObjectName("settingsHint")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        # === Sessions Group ===
        sessions_group = QGroupBox(self.tr("Recent Repository Load Sessions"))
        sessions_layout = QVBoxLayout(sessions_group)
        sessions_layout.setContentsMargins(8, 8, 8, 8)

        self._sessions_table = QTableWidget()
        self._sessions_table.setObjectName("performanceSessionsTable")
        self._sessions_table.setColumnCount(5)
        self._sessions_table.setHorizontalHeaderLabels(
            [
                self.tr("Time"),
                self.tr("Session ID"),
                self.tr("Operations"),
                self.tr("Duration (ms)"),
                self.tr("Status"),
            ]
        )
        self._configure_table(self._sessions_table, stretch_first=False)

        # Enable sorting
        self._sessions_table.setSortingEnabled(True)

        # Column widths
        from PyQt6.QtWidgets import QHeaderView

        header = self._sessions_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # Time
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)  # Session ID
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Operations
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Duration
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)  # Status

        # Let table expand
        self._sessions_table.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        sessions_layout.addWidget(self._sessions_table)
        layout.addWidget(sessions_group)

        # === Baseline Info ===
        self._session_baseline_label = QLabel()
        self._session_baseline_label.setObjectName("settingsHint")
        layout.addWidget(self._session_baseline_label)

        return container

    def _create_issues_table(self) -> QTableWidget:
        """Create a table for issues (critical/slow operations)."""
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(
            [self.tr("Time"), self.tr("Operation"), self.tr("Duration"), self.tr("Caller")]
        )
        self._configure_table(table, stretch_first=False)
        table.setMaximumHeight(150)
        return table

    def _configure_table(self, table: QTableWidget, stretch_first: bool = False):
        """Configure table with standard settings."""
        # Read-only
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Hide vertical header (row numbers)
        table.verticalHeader().setVisible(False)

        # Selection behavior
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        # Alternating row colors (theme-aware via QSS)
        table.setAlternatingRowColors(True)

        # Column sizing
        header = table.horizontalHeader()
        if stretch_first:
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            for i in range(1, table.columnCount()):
                header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        else:
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
            if table.columnCount() > 3:
                header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        # Minimum size
        header.setMinimumSectionSize(60)

    def _load_performance_data(self):
        """Load and display performance data."""
        with PerfTimer("load_performance_data"):
            from pygitmerge.utils.perf_analyzer import BaselineManager, TrendAnalyzer

            # Find latest log
            log_file = find_latest_perf_log()

            if not log_file or not log_file.exists():
                self._summary_label.setText(
                    self.tr(
                        "No performance log files found.\n\n"
                        "Performance logging is enabled automatically.\n"
                        "Use the application and check back here."
                    )
                )
                self._issues_status.setText(self.tr("No data available"))
                return

            # Parse log
            parser = PerfLogParser()
            entries = parser.parse_file(log_file)

            if not entries:
                self._summary_label.setText(
                    self.tr("No performance data in {name}").format(name=log_file.name)
                )
                self._issues_status.setText(self.tr("No data available"))
                return

            # Analyze
            analyzer = PerfAnalyzer(entries)

            # Initialize baseline and trend analysis
            baseline_manager = BaselineManager()
            trend_analyzer = TrendAnalyzer(baseline_manager)

            # Update baselines
            by_operation = analyzer.get_by_operation()
            for operation in by_operation:
                stats = analyzer.get_operation_stats(operation)
                baseline_manager.update_baseline(operation, stats)

            # Update session filter first
            self._update_session_filter(analyzer)

            # Update UI
            self._update_summary(log_file.name, analyzer)
            self._update_issues(analyzer)
            self._update_stats_table(analyzer, trend_analyzer)
            self._update_recommendations(analyzer)
            self._update_anomalies(analyzer, baseline_manager)
            self._update_charts(analyzer)
            self._update_sessions_table(analyzer)

    def _update_summary(self, log_name: str, analyzer: PerfAnalyzer):
        """Update summary section."""
        summary = analyzer.get_summary()

        text = f"Log File: {log_name}\n"
        text += f"Total Operations: {summary['total_operations']}\n"
        text += f"Average Duration: {summary['avg_duration_ms']:.1f}ms\n"
        text += f"Median Duration: {summary['median_duration_ms']:.1f}ms\n"
        text += f"90th Percentile: {summary['p90_duration_ms']:.1f}ms\n"
        text += f"99th Percentile: {summary['p99_duration_ms']:.1f}ms\n"
        text += f"Min/Max: {summary['min_duration_ms']:.1f}ms / {summary['max_duration_ms']:.1f}ms"

        self._summary_label.setText(text)

    def _update_issues(self, analyzer: PerfAnalyzer):
        """Update critical and slow operations tables."""
        critical = analyzer.get_slow_operations(PerfAnalyzer.CRITICAL_THRESHOLD_MS)
        slow = [
            e
            for e in analyzer.get_slow_operations(PerfAnalyzer.SLOW_THRESHOLD_MS)
            if e not in critical
        ]

        has_critical = len(critical) > 0
        has_slow = len(slow) > 0

        if not has_critical and not has_slow:
            self._issues_status.setText(
                self.tr("✓ No critical issues or slow operations detected!")
            )
            self._issues_status.setVisible(True)
        else:
            self._issues_status.setVisible(False)

        # Critical table
        self._critical_label.setVisible(has_critical)
        self._critical_table.setVisible(has_critical)
        if has_critical:
            self._populate_issues_table(self._critical_table, critical[:10])

        # Slow table
        self._slow_label.setVisible(has_slow)
        self._slow_table.setVisible(has_slow)
        if has_slow:
            self._populate_issues_table(self._slow_table, slow[:15])

    def _populate_issues_table(self, table: QTableWidget, entries: list):
        """Populate an issues table with entries."""
        table.setRowCount(len(entries))

        for row, entry in enumerate(sorted(entries, key=lambda e: e.duration_ms, reverse=True)):
            # Time
            time_item = QTableWidgetItem(entry.timestamp.strftime("%H:%M:%S"))
            table.setItem(row, 0, time_item)

            # Operation
            op_item = QTableWidgetItem(entry.operation)
            table.setItem(row, 1, op_item)

            # Duration
            duration_item = QTableWidgetItem(f"{entry.duration_ms:.1f}ms")
            duration_item.setTextAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            )
            table.setItem(row, 2, duration_item)

            # Caller
            caller = entry.caller or ""
            if caller:
                # Shorten long caller paths
                parts = caller.split(".")
                if len(parts) > 2:
                    caller = "..." + ".".join(parts[-2:])
            caller_item = QTableWidgetItem(caller)
            table.setItem(row, 3, caller_item)

    def _update_stats_table(self, analyzer: PerfAnalyzer, trend_analyzer):
        """Update operation statistics table."""
        # Disable sorting while updating to avoid issues
        self._stats_table.setSortingEnabled(False)

        by_operation = analyzer.get_by_operation()
        op_stats = [(op, analyzer.get_operation_stats(op)) for op in by_operation]
        op_stats.sort(key=lambda x: x[1]["avg_ms"], reverse=True)

        # Limit to top 20
        op_stats = op_stats[:20]

        self._stats_table.setRowCount(len(op_stats))

        for row, (operation, stats) in enumerate(op_stats):
            # Operation
            op_item = QTableWidgetItem(operation)
            self._stats_table.setItem(row, 0, op_item)

            # Count (set as integer for proper numeric sorting)
            count_item = QTableWidgetItem()
            count_item.setData(Qt.ItemDataRole.DisplayRole, stats["count"])
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._stats_table.setItem(row, 1, count_item)

            # Avg Duration (set as float for proper numeric sorting)
            avg_item = QTableWidgetItem()
            avg_item.setData(Qt.ItemDataRole.DisplayRole, round(stats["avg_ms"], 1))
            avg_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._stats_table.setItem(row, 2, avg_item)

            # Max Duration (set as float for proper numeric sorting)
            max_item = QTableWidgetItem()
            max_item.setData(Qt.ItemDataRole.DisplayRole, round(stats["max_ms"], 1))
            max_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._stats_table.setItem(row, 3, max_item)

            # Trend (numeric with sign, unit in header)
            trend = trend_analyzer.analyze_trend(operation, stats)
            trend_pct = trend.get("change_pct", 0.0) if trend else 0.0

            # Format with proper sign and arrow
            if abs(trend_pct) < 5:
                trend_display = "→ 0.0"
            elif trend_pct > 0:
                trend_display = f"↑ +{trend_pct:.1f}"
            else:
                trend_display = f"↓ {trend_pct:.1f}"

            # Use NumericTableWidgetItem for proper numeric sorting
            trend_item = NumericTableWidgetItem(trend_display)
            trend_item.setData(Qt.ItemDataRole.UserRole, trend_pct)
            trend_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._stats_table.setItem(row, 4, trend_item)

        # Re-enable sorting after update
        self._stats_table.setSortingEnabled(True)

    def _format_trend(self, trend: dict) -> str:
        """Format trend data for display."""
        if not trend or "change_pct" not in trend:
            return "—"

        change = trend["change_pct"]
        if abs(change) < 5:
            return "→ 0.0%"
        elif change > 0:
            return f"↑ +{change:.1f}%"
        else:
            return f"↓ {change:.1f}%"

    def _update_recommendations(self, analyzer: PerfAnalyzer):
        """Update recommendations section."""
        from pygitmerge.utils.perf_analyzer import PerfRecommender

        # Clear existing
        self._clear_layout(self._recs_layout)

        recommender = PerfRecommender(analyzer)
        recs = recommender.get_recommendations()

        all_recs = recs.get("quick_wins", []) + recs.get("recommended", [])

        if not all_recs:
            no_recs = QLabel(self.tr("✓ No recommendations - performance looks good!"))
            no_recs.setObjectName("settingsHint")
            self._recs_layout.addWidget(no_recs)
            return

        for rec in all_recs[:5]:  # Limit to 5
            widget = self._create_recommendation_widget(rec)
            self._recs_layout.addWidget(widget)

        self._recs_layout.addStretch()

    def _create_recommendation_widget(self, rec) -> QWidget:
        """Create a widget for a single recommendation."""
        widget = QFrame()
        widget.setObjectName("recommendationCard")
        widget.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        # Title
        title = QLabel(f"<b>{rec.title}</b>")
        layout.addWidget(title)

        # Description
        desc = QLabel(rec.description)
        desc.setWordWrap(True)
        desc.setObjectName("settingsHint")
        layout.addWidget(desc)

        # Impact/Effort
        meta = QLabel(f"Impact: {rec.impact} | Effort: {rec.effort}")
        meta.setObjectName("settingsHint")
        layout.addWidget(meta)

        # Commands (if any)
        if rec.commands:
            cmd_text = " ".join(rec.commands[:1])  # First command only
            if len(cmd_text) > 60:
                cmd_text = cmd_text[:57] + "..."
            cmd_label = QLabel(f"<code>{cmd_text}</code>")
            cmd_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            layout.addWidget(cmd_label)

        return widget

    def _update_anomalies(self, analyzer: PerfAnalyzer, baseline_manager):
        """Update anomalies section."""
        from pygitmerge.utils.perf_analyzer import AnomalyDetector

        # Clear existing
        self._clear_layout(self._anomalies_layout)

        detector = AnomalyDetector(analyzer, baseline_manager)
        anomalies = detector.detect_all_anomalies()

        if not anomalies:
            no_anomalies = QLabel(self.tr("✓ No anomalies detected"))
            no_anomalies.setObjectName("settingsHint")
            self._anomalies_layout.addWidget(no_anomalies)
            return

        for anomaly in anomalies[:5]:  # Limit to 5
            widget = self._create_anomaly_widget(anomaly)
            self._anomalies_layout.addWidget(widget)

        self._anomalies_layout.addStretch()

    def _create_anomaly_widget(self, anomaly) -> QWidget:
        """Create a widget for a single anomaly."""
        widget = QFrame()
        widget.setObjectName("anomalyCard")
        widget.setFrameShape(QFrame.Shape.StyledPanel)

        # Set severity class for styling
        widget.setProperty("severity", anomaly.severity)

        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        # Icon based on severity
        icons = {"critical": "🔴", "warning": "🟡", "info": "ℹ️"}
        icon = icons.get(anomaly.severity, "ℹ️")

        # Title
        title = QLabel(f"{icon} <b>{anomaly.title}</b>")
        layout.addWidget(title)

        # Description
        desc = QLabel(anomaly.description)
        desc.setWordWrap(True)
        desc.setObjectName("settingsHint")
        layout.addWidget(desc)

        # Recommendation
        if anomaly.recommendation:
            rec = QLabel(f"<i>Recommendation: {anomaly.recommendation}</i>")
            rec.setWordWrap(True)
            rec.setObjectName("settingsHint")
            layout.addWidget(rec)

        return widget

    def _clear_layout(self, layout: QVBoxLayout):
        """Clear all widgets from a layout."""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _update_charts(self, analyzer: PerfAnalyzer):
        """Update charts tab with visualizations using PyQtGraph."""
        if not PYQTGRAPH_AVAILABLE:
            return

        with PerfTimer("update_performance_charts"):
            # Clear existing tabs
            while self._charts_tab_widget.count() > 0:
                widget = self._charts_tab_widget.widget(0)
                self._charts_tab_widget.removeTab(0)
                if widget:
                    widget.deleteLater()

            entries = sorted(analyzer.entries, key=lambda e: e.timestamp)
            if not entries:
                return

            # Detect theme for chart styling
            from pygitmerge.ui.merge_editor_components.colors import is_dark_theme

            if is_dark_theme():
                bg_color = "#2d2d30"
                text_color = "#ffffff"
            else:
                bg_color = "#ffffff"
                text_color = "#333333"

            # Chart colors (work in both themes)
            chart_colors = [
                (33, 150, 243),  # Blue
                (76, 175, 80),  # Green
                (255, 152, 0),  # Orange
                (156, 39, 176),  # Purple
                (244, 67, 54),  # Red
            ]

            # === Chart 1: Time-Series ===
            plot_widget1 = pyqtgraph.PlotWidget()
            plot_widget1.setBackground(bg_color)
            plot_widget1.setLabel("left", "Duration (ms)", color=text_color)
            plot_widget1.setLabel("bottom", "Time", color=text_color)
            plot_widget1.setTitle("Operation Durations Over Time", color=text_color)
            plot_widget1.showGrid(x=True, y=True, alpha=0.3)

            # Group by operation
            by_operation = {}
            for entry in entries:
                if entry.operation not in by_operation:
                    by_operation[entry.operation] = {"times": [], "durations": []}
                # Convert datetime to timestamp for plotting
                timestamp = entry.timestamp.timestamp()
                by_operation[entry.operation]["times"].append(timestamp)
                by_operation[entry.operation]["durations"].append(entry.duration_ms)

            # Top 5 by frequency
            top_ops = sorted(by_operation.items(), key=lambda x: len(x[1]["times"]), reverse=True)[
                :5
            ]

            # Add legend on the right side
            legend1 = plot_widget1.addLegend()
            legend1.anchor(itemPos=(1, 0), parentPos=(1, 0), offset=(-10, 10))

            for idx, (operation, data) in enumerate(top_ops):
                color = chart_colors[idx % len(chart_colors)]
                pen = pyqtgraph.mkPen(color=color, width=2)
                plot_widget1.plot(
                    data["times"],
                    data["durations"],
                    pen=pen,
                    symbol="o",
                    symbolSize=5,
                    symbolBrush=color,
                    name=operation,
                )

            # Format x-axis to show time
            axis = plot_widget1.getAxis("bottom")
            axis.setStyle(tickTextOffset=10)

            self._charts_tab_widget.addTab(plot_widget1, "Time Series")

            # === Chart 2: Duration Distribution ===
            plot_widget2 = pyqtgraph.PlotWidget()
            plot_widget2.setBackground(bg_color)
            plot_widget2.setLabel("left", "Count", color=text_color)
            plot_widget2.setLabel("bottom", "Duration Range", color=text_color)
            plot_widget2.setTitle("Operation Duration Distribution", color=text_color)
            plot_widget2.showGrid(x=False, y=True, alpha=0.3)

            all_durations = [e.duration_ms for e in entries]
            max_dur = max(all_durations) if all_durations else 1000

            # Dynamic bins based on data
            bins = [0, 50, 100, 500, 1000, 2000, 5000, max(10000, max_dur + 1000)]
            bin_labels = ["<50ms", "50-100", "100-500", "0.5-1s", "1-2s", "2-5s", ">5s"]

            # Severity-based colors (green to red) - RGB tuples
            bin_colors = [
                (76, 175, 80),  # Green
                (139, 195, 74),  # Light green
                (205, 220, 57),  # Yellow-green
                (255, 193, 7),  # Yellow
                (255, 152, 0),  # Orange
                (255, 87, 34),  # Deep orange
                (211, 47, 47),  # Red
            ]

            # Calculate histogram
            counts = [0] * (len(bins) - 1)
            for duration in all_durations:
                for i in range(len(bins) - 1):
                    if bins[i] <= duration < bins[i + 1]:
                        counts[i] += 1
                        break

            # Create bar chart
            x_positions = list(range(len(counts)))
            width = 0.8

            for i, (count, color) in enumerate(zip(counts, bin_colors, strict=True)):
                if count > 0:
                    bar = pyqtgraph.BarGraphItem(
                        x=[x_positions[i]],
                        height=[count],
                        width=width,
                        brush=pyqtgraph.mkBrush(color),
                    )
                    plot_widget2.addItem(bar)

                    # Add count label on top of bar
                    text = pyqtgraph.TextItem(str(int(count)), color=text_color, anchor=(0.5, 1))
                    text.setPos(x_positions[i], count)
                    plot_widget2.addItem(text)

            # Set x-axis ticks
            axis = plot_widget2.getAxis("bottom")
            ticks = [[(i, bin_labels[i]) for i in range(len(bin_labels))]]
            axis.setTicks(ticks)

            # Add legend for severity levels on the right side
            legend = plot_widget2.addLegend()
            legend.anchor(itemPos=(1, 0), parentPos=(1, 0), offset=(-10, 10))
            for label, color in [
                ("Fast (<100ms)", (76, 175, 80)),
                ("Moderate (100-500ms)", (205, 220, 57)),
                ("Slow (0.5-2s)", (255, 152, 0)),
                ("Critical (>2s)", (211, 47, 47)),
            ]:
                # Create a small scatter point for legend
                scatter = pyqtgraph.ScatterPlotItem(
                    [0], [0], size=10, brush=pyqtgraph.mkBrush(color)
                )
                legend.addItem(scatter, label)

            self._charts_tab_widget.addTab(plot_widget2, "Duration Distribution")

    def _update_sessions_table(self, analyzer: PerfAnalyzer):
        """Update sessions table with repository load sessions."""
        import statistics

        from PyQt6.QtGui import QColor, QFont

        from pygitmerge.utils.perf_analyzer import SessionAnomalyDetector

        # Disable sorting while updating
        self._sessions_table.setSortingEnabled(False)

        # Get sessions
        sessions = analyzer.get_sessions()
        if not sessions:
            self._sessions_table.setRowCount(0)
            self._session_baseline_label.setText(self.tr("No sessions found"))
            return

        # Get session stats
        session_stats = [analyzer.get_session_stats(sid) for sid in sessions]

        # Calculate baseline
        op_counts = [s["total_operations"] for s in session_stats]
        durations = [s["total_duration_ms"] for s in session_stats]
        baseline_ops = statistics.median(op_counts) if op_counts else 0
        baseline_duration = statistics.median(durations) if durations else 0

        # Update baseline label
        self._session_baseline_label.setText(
            f"Baseline: {baseline_ops:.0f} operations, {baseline_duration:.0f}ms per session"
        )

        # Detect anomalies
        detector = SessionAnomalyDetector(analyzer)
        anomalies = detector.detect_session_anomalies()
        anomaly_sessions = {a["session_id"] for a in anomalies}

        # Limit to last 20 sessions
        session_stats = session_stats[:20]

        self._sessions_table.setRowCount(len(session_stats))

        for row, stats in enumerate(session_stats):
            session_id = stats["session_id"]
            start_time = stats["start_time"]
            ops = stats["total_operations"]
            duration = stats["total_duration_ms"]

            # Time
            time_item = QTableWidgetItem(start_time.strftime("%H:%M:%S"))
            self._sessions_table.setItem(row, 0, time_item)

            # Session ID (shortened)
            id_item = QTableWidgetItem(session_id[:8])
            id_item.setFont(QFont("Courier New", 9))
            self._sessions_table.setItem(row, 1, id_item)

            # Operations
            ops_item = QTableWidgetItem()
            ops_item.setData(Qt.ItemDataRole.DisplayRole, ops)
            ops_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

            # Color code based on deviation from baseline
            if session_id in anomaly_sessions:
                ops_item.setForeground(QColor("#f44336"))  # Red
            else:
                ops_item.setForeground(QColor("#4caf50"))  # Green

            self._sessions_table.setItem(row, 2, ops_item)

            # Duration
            dur_item = QTableWidgetItem()
            dur_item.setData(Qt.ItemDataRole.DisplayRole, round(duration, 1))
            dur_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._sessions_table.setItem(row, 3, dur_item)

            # Status
            if session_id in anomaly_sessions:
                anomaly = next(a for a in anomalies if a["session_id"] == session_id)
                status = f"❌ {anomaly['message']}"
            else:
                status = "✅ Normal"

            status_item = QTableWidgetItem(status)
            self._sessions_table.setItem(row, 4, status_item)

        # Re-enable sorting
        self._sessions_table.setSortingEnabled(True)

    def _update_session_filter(self, analyzer: PerfAnalyzer):
        """Update session filter dropdown with available sessions."""
        from pathlib import Path

        # Save current selection
        current_session = self._session_filter.currentData()

        # Clear and repopulate
        self._session_filter.blockSignals(True)
        self._session_filter.clear()

        # Add "All Sessions" option
        self._session_filter.addItem("All Sessions (aggregated)", None)

        # Add individual sessions
        sessions = analyzer.get_sessions()
        for session_id in sessions[:20]:  # Limit to 20 most recent
            stats = analyzer.get_session_stats(session_id)
            time_str = stats["start_time"].strftime("%H:%M:%S")
            ops = stats["total_operations"]

            # Extract repo name and branch
            repo_name = "unknown"
            if stats.get("repo_path"):
                repo_name = Path(stats["repo_path"]).name

            branch = stats.get("branch", "unknown")

            # Format: "HH:MM:SS - repo_name (branch) - session_id (ops ops)"
            label = f"{time_str} - {repo_name} ({branch}) - {session_id[:8]} ({ops} ops)"
            self._session_filter.addItem(label, session_id)

        # Restore selection if possible
        index = self._session_filter.findData(current_session)
        if index >= 0:
            self._session_filter.setCurrentIndex(index)

        self._session_filter.blockSignals(False)

    def _on_session_filter_changed(self, index: int):
        """Handle session filter change - refresh all tabs."""
        from pygitmerge.utils.perf_analyzer import BaselineManager, TrendAnalyzer

        # Get current log file and re-analyze with filter
        log_file = find_latest_perf_log()
        if not log_file:
            return

        parser = PerfLogParser()
        analyzer = PerfAnalyzer(parser.parse_file(log_file))

        # Get selected session
        selected_session = self._session_filter.currentData()

        if selected_session:
            # Filter analyzer to only this session
            analyzer.entries = analyzer.get_session_entries(selected_session)

        # Update filter indicator
        self._update_filter_indicator(analyzer, selected_session)

        # Refresh all tabs with filtered data
        baseline_manager = BaselineManager()
        trend_analyzer = TrendAnalyzer(baseline_manager)

        # Update baselines
        by_operation = analyzer.get_by_operation()
        for operation in by_operation:
            stats = analyzer.get_operation_stats(operation)
            baseline_manager.update_baseline(operation, stats)

        self._update_summary(log_file.name, analyzer)
        self._update_issues(analyzer)
        self._update_stats_table(analyzer, trend_analyzer)
        self._update_recommendations(analyzer)
        self._update_anomalies(analyzer, baseline_manager)
        self._update_charts(analyzer)
        self._update_sessions_table(analyzer)

    def _update_filter_indicator(self, analyzer: PerfAnalyzer, selected_session: str | None):
        """Update filter indicator to show active session filter."""
        if selected_session:
            stats = analyzer.get_session_stats(selected_session)
            if stats:
                time_str = stats["start_time"].strftime("%H:%M:%S")
                self._filter_indicator.setText(
                    f"📌 Showing data for session {selected_session[:8]} ({time_str})"
                )
                self._filter_indicator.setVisible(True)
        else:
            self._filter_indicator.setVisible(False)

    def _export_report(self):
        """Export detailed report to file."""
        from PyQt6.QtWidgets import QFileDialog, QMessageBox

        from pygitmerge.utils.perf_analyzer import ReportGenerator

        log_file = find_latest_perf_log()
        if not log_file or not log_file.exists():
            QMessageBox.warning(
                self, self.tr("Export Failed"), self.tr("No performance log files found.")
            )
            return

        parser = PerfLogParser()
        entries = parser.parse_file(log_file)

        if not entries:
            QMessageBox.warning(
                self, self.tr("Export Failed"), self.tr("No performance data found.")
            )
            return

        analyzer = PerfAnalyzer(entries)
        generator = ReportGenerator(analyzer)
        report = generator.generate_summary_report()

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            self.tr("Export Performance Report"),
            "performance_report.txt",
            self.tr("Text Files (*.txt);;All Files (*)"),
        )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(report)
                QMessageBox.information(
                    self,
                    self.tr("Export Complete"),
                    self.tr("Report exported to:\n{path}").format(path=file_path),
                )
            except Exception as e:
                QMessageBox.critical(
                    self,
                    self.tr("Export Failed"),
                    self.tr("Failed to export report:\n{error}").format(error=e),
                )
