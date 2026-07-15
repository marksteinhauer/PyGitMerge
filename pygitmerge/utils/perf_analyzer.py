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
Performance Log Analyzer for PyGitMerge.

Analyzes perf.log files to identify slow operations, trends, and bottlenecks.
Provides actionable recommendations for performance improvements.

Usage:
    python -m pygitmerge.utils.perf_analyzer --analyze [log_file]
    python -m pygitmerge.utils.perf_analyzer --report today
    python -m pygitmerge.utils.perf_analyzer --summary
"""

import json
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class PerfEntry:
    """Represents a single performance log entry."""

    timestamp: datetime
    operation: str
    duration_ms: float
    details: dict[str, Any]
    caller: str | None = None
    session_id: str | None = None


class PerfLogParser:
    """Parses performance log files."""

    # Pattern: 17:12:04.250 | PERF git_status: 30546.4ms | files=1, backend=cli | caller=ui.main_window._on_refresh:2156
    LOG_PATTERN = re.compile(
        r"(\d{2}):(\d{2}):(\d{2})\.(\d{3})\s*\|\s*PERF\s+(\w+):\s+([\d.]+)ms(?:\s*\|\s*(.*))?",
        re.IGNORECASE,
    )

    def parse_file(self, log_file: Path) -> list[PerfEntry]:
        """
        Parse a performance log file.

        Args:
            log_file: Path to the log file

        Returns:
            List of PerfEntry objects
        """
        entries = []

        if not log_file.exists():
            return entries

        # Extract date from filename (e.g., log_2026_02_09_perf.log)
        date_match = re.search(r"(\d{4})[_-](\d{2})[_-](\d{2})", log_file.name)
        if date_match:
            year, month, day = map(int, date_match.groups())
        else:
            # Fallback to today
            today = datetime.now()
            year, month, day = today.year, today.month, today.day

        with open(log_file, encoding="utf-8", errors="replace") as f:
            for line in f:
                entry = self._parse_line(line, year, month, day)
                if entry:
                    entries.append(entry)

        return entries

    def _parse_line(self, line: str, year: int, month: int, day: int) -> PerfEntry | None:
        """Parse a single log line."""
        match = self.LOG_PATTERN.search(line)
        if not match:
            return None

        hour, minute, second, millisecond, operation, duration, details_str = match.groups()

        # Build timestamp
        timestamp = datetime(
            year,
            month,
            day,
            int(hour),
            int(minute),
            int(second),
            int(millisecond) * 1000,  # Convert ms to microseconds
        )

        # Parse details
        details = {}
        caller = None
        session_id = None

        if details_str:
            # Split by pipes or commas
            for part in re.split(r"[|,]", details_str):
                part = part.strip()
                if "=" in part:
                    key, value = part.split("=", 1)
                    key = key.strip()
                    value = value.strip()

                    if key == "caller":
                        caller = value
                    elif key == "session":
                        session_id = value
                    else:
                        # Try to parse as number
                        try:
                            if "." in value:
                                details[key] = float(value)
                            else:
                                details[key] = int(value)
                        except ValueError:
                            details[key] = value

        return PerfEntry(
            timestamp=timestamp,
            operation=operation,
            duration_ms=float(duration),
            details=details,
            caller=caller,
            session_id=session_id,
        )


class PerfAnalyzer:
    """Analyzes performance data."""

    SLOW_THRESHOLD_MS = 1000
    CRITICAL_THRESHOLD_MS = 5000

    def __init__(self, entries: list[PerfEntry]):
        self.entries = entries

    def get_summary(self) -> dict[str, Any]:
        """Get overall performance summary."""
        if not self.entries:
            return {
                "total_operations": 0,
                "avg_duration_ms": 0,
                "median_duration_ms": 0,
                "p90_duration_ms": 0,
                "p99_duration_ms": 0,
            }

        durations = sorted(entry.duration_ms for entry in self.entries)
        total = len(durations)

        return {
            "total_operations": total,
            "avg_duration_ms": sum(durations) / total,
            "median_duration_ms": durations[total // 2],
            "p90_duration_ms": durations[int(total * 0.9)],
            "p99_duration_ms": durations[int(total * 0.99)] if total > 1 else durations[-1],
            "min_duration_ms": durations[0],
            "max_duration_ms": durations[-1],
        }

    def get_slow_operations(self, threshold_ms: float | None = None) -> list[PerfEntry]:
        """Get operations slower than threshold."""
        threshold = threshold_ms if threshold_ms is not None else self.SLOW_THRESHOLD_MS
        return [entry for entry in self.entries if entry.duration_ms >= threshold]

    def get_by_operation(self) -> dict[str, list[PerfEntry]]:
        """Group entries by operation type."""
        by_operation = defaultdict(list)
        for entry in self.entries:
            by_operation[entry.operation].append(entry)
        return dict(by_operation)

    def get_by_caller(self) -> dict[str, list[PerfEntry]]:
        """Group entries by caller."""
        by_caller = defaultdict(list)
        for entry in self.entries:
            if entry.caller:
                by_caller[entry.caller].append(entry)
        return dict(by_caller)

    def get_operation_stats(self, operation: str) -> dict[str, Any]:
        """Get statistics for a specific operation."""
        op_entries = [e for e in self.entries if e.operation == operation]
        if not op_entries:
            return {}

        durations = [e.duration_ms for e in op_entries]
        return {
            "count": len(durations),
            "avg_ms": sum(durations) / len(durations),
            "min_ms": min(durations),
            "max_ms": max(durations),
            "median_ms": sorted(durations)[len(durations) // 2],
        }

    def get_sessions(self) -> list[str]:
        """
        Get list of unique session IDs, sorted by start time (most recent first).

        Returns:
            List of session IDs
        """
        sessions = set()
        for entry in self.entries:
            if entry.session_id:
                sessions.add(entry.session_id)
        return sorted(sessions, key=lambda sid: self._get_session_start_time(sid), reverse=True)

    def _get_session_start_time(self, session_id: str) -> datetime:
        """
        Get timestamp of first operation in session.

        Args:
            session_id: Session ID

        Returns:
            Timestamp of first operation, or datetime.min if not found
        """
        for entry in self.entries:
            if entry.session_id == session_id:
                return entry.timestamp
        return datetime.min

    def get_session_entries(self, session_id: str) -> list[PerfEntry]:
        """
        Get all entries for a specific session.

        Args:
            session_id: Session ID

        Returns:
            List of entries belonging to this session
        """
        return [e for e in self.entries if e.session_id == session_id]

    def get_session_stats(self, session_id: str) -> dict[str, Any]:
        """
        Get statistics for a specific session.

        Args:
            session_id: Session ID

        Returns:
            Dictionary with session statistics
        """
        entries = self.get_session_entries(session_id)
        if not entries:
            return {}

        start_time = min(e.timestamp for e in entries)
        end_time = max(e.timestamp for e in entries)
        duration_ms = (end_time - start_time).total_seconds() * 1000

        # Extract metadata (repo_path, branch) from session_metadata entries
        repo_path = None
        branch = None
        for entry in entries:
            if entry.operation == "session_metadata":
                if "repo_path" in entry.details:
                    repo_path = entry.details["repo_path"]
                if "branch" in entry.details:
                    branch = entry.details["branch"]

        # Group by operation
        by_operation = {}
        for entry in entries:
            if entry.operation not in by_operation:
                by_operation[entry.operation] = []
            by_operation[entry.operation].append(entry)

        return {
            "session_id": session_id,
            "start_time": start_time,
            "end_time": end_time,
            "total_duration_ms": duration_ms,
            "total_operations": len(entries),
            "unique_operations": len(by_operation),
            "repo_path": repo_path,
            "branch": branch,
            "operations": {
                op: {
                    "count": len(op_entries),
                    "total_ms": sum(e.duration_ms for e in op_entries),
                    "avg_ms": sum(e.duration_ms for e in op_entries) / len(op_entries),
                }
                for op, op_entries in by_operation.items()
            },
        }


class ReportGenerator:
    """Generates human-readable reports."""

    def __init__(self, analyzer: PerfAnalyzer):
        self.analyzer = analyzer

    def generate_summary_report(self) -> str:
        """Generate a summary report."""
        lines = []
        lines.append("=" * 70)
        lines.append("PyGitMerge Performance Report")
        lines.append("=" * 70)
        lines.append("")

        summary = self.analyzer.get_summary()

        if summary["total_operations"] == 0:
            lines.append("No performance data found.")
            return "\n".join(lines)

        lines.append(f"Total Operations: {summary['total_operations']}")
        lines.append(f"Average Duration: {summary['avg_duration_ms']:.1f}ms")
        lines.append(f"Median Duration:  {summary['median_duration_ms']:.1f}ms")
        lines.append(f"90th Percentile:  {summary['p90_duration_ms']:.1f}ms")
        lines.append(f"99th Percentile:  {summary['p99_duration_ms']:.1f}ms")
        lines.append(
            f"Min/Max:          {summary['min_duration_ms']:.1f}ms / {summary['max_duration_ms']:.1f}ms"
        )
        lines.append("")

        # Critical operations
        critical = self.analyzer.get_slow_operations(PerfAnalyzer.CRITICAL_THRESHOLD_MS)
        if critical:
            lines.append(f"🔴 CRITICAL Issues (>{PerfAnalyzer.CRITICAL_THRESHOLD_MS}ms):")
            lines.append("-" * 70)
            for entry in sorted(critical, key=lambda e: e.duration_ms, reverse=True)[:10]:
                caller_info = f" [from {entry.caller}]" if entry.caller else ""
                details_str = ", ".join(f"{k}={v}" for k, v in entry.details.items())
                if details_str:
                    details_str = f" ({details_str})"
                lines.append(
                    f"  {entry.timestamp.strftime('%H:%M:%S')} | "
                    f"{entry.operation}: {entry.duration_ms:.1f}ms{details_str}{caller_info}"
                )
            lines.append("")

        # Slow operations
        slow = self.analyzer.get_slow_operations(PerfAnalyzer.SLOW_THRESHOLD_MS)
        slow = [e for e in slow if e not in critical]  # Exclude critical ones
        if slow:
            lines.append(
                f"🟡 SLOW Operations ({PerfAnalyzer.SLOW_THRESHOLD_MS}-{PerfAnalyzer.CRITICAL_THRESHOLD_MS}ms):"
            )
            lines.append("-" * 70)
            for entry in sorted(slow, key=lambda e: e.duration_ms, reverse=True)[:15]:
                caller_info = f" [from {entry.caller}]" if entry.caller else ""
                lines.append(
                    f"  {entry.timestamp.strftime('%H:%M:%S')} | "
                    f"{entry.operation}: {entry.duration_ms:.1f}ms{caller_info}"
                )
            lines.append("")

        # Operation statistics
        lines.append("📊 Operation Statistics:")
        lines.append("-" * 70)
        by_operation = self.analyzer.get_by_operation()
        # Sort by average duration
        op_stats = [(op, self.analyzer.get_operation_stats(op)) for op in by_operation]
        op_stats.sort(key=lambda x: x[1]["avg_ms"], reverse=True)

        for operation, stats in op_stats[:15]:
            lines.append(
                f"  {operation:25s} | "
                f"count={stats['count']:3d} | "
                f"avg={stats['avg_ms']:7.1f}ms | "
                f"max={stats['max_ms']:7.1f}ms"
            )
        lines.append("")

        # Caller statistics
        by_caller = self.analyzer.get_by_caller()
        if by_caller:
            lines.append("📍 Slowest Callers:")
            lines.append("-" * 70)
            # Calculate average duration per caller
            caller_stats = []
            for caller, entries in by_caller.items():
                avg = sum(e.duration_ms for e in entries) / len(entries)
                total = sum(e.duration_ms for e in entries)
                caller_stats.append((caller, len(entries), avg, total))

            # Sort by total time
            caller_stats.sort(key=lambda x: x[3], reverse=True)

            for caller, count, avg, total in caller_stats[:15]:
                lines.append(
                    f"  {caller:45s} | calls={count:3d} | avg={avg:7.1f}ms | total={total:8.1f}ms"
                )
            lines.append("")

        return "\n".join(lines)


@dataclass
class Recommendation:
    """A single performance recommendation."""

    title: str
    description: str
    category: str  # "quick_wins", "recommended", "long_term"
    impact: str  # "High", "Medium", "Low"
    effort: str  # "1 minute", "5 minutes", "30 minutes", etc.
    commands: list[str] | None = None  # Optional commands to run
    platform: str | None = None  # "windows", "linux", "darwin", or None for all


class PerfRecommender:
    """Generates performance recommendations based on analysis and system info."""

    def __init__(self, analyzer: PerfAnalyzer):
        self.analyzer = analyzer

    def get_recommendations(self) -> dict[str, list[Recommendation]]:
        """
        Get categorized performance recommendations.

        Returns:
            Dict with categories: quick_wins, recommended, long_term
        """
        all_recs = []

        # Git config checks
        all_recs.extend(self._check_git_config())

        # Windows-specific checks
        if sys.platform == "win32":
            all_recs.extend(self._check_windows_specific())

        # Performance pattern checks
        all_recs.extend(self._check_performance_patterns())

        # Categorize
        categorized = {
            "quick_wins": [r for r in all_recs if r.category == "quick_wins"],
            "recommended": [r for r in all_recs if r.category == "recommended"],
            "long_term": [r for r in all_recs if r.category == "long_term"],
        }

        return categorized

    def _check_git_config(self) -> list[Recommendation]:
        """Check Git configuration for performance issues."""
        recommendations = []

        try:
            # Check core.fscache (Windows/macOS)
            if sys.platform in ("win32", "darwin"):
                result = subprocess.run(
                    ["git", "config", "--global", "core.fscache"],
                    capture_output=True,
                    text=True,
                    timeout=2,
                )
                if result.returncode != 0 or result.stdout.strip().lower() != "true":
                    recommendations.append(
                        Recommendation(
                            title="Enable Git FSCache",
                            description="Speeds up file system operations by caching stat() calls. "
                            "Particularly beneficial on Windows and macOS.",
                            category="quick_wins",
                            impact="Medium (20-30% faster)",
                            effort="1 minute",
                            commands=["git config --global core.fscache true"],
                            platform="windows" if sys.platform == "win32" else "darwin",
                        )
                    )

            # Check core.preloadindex
            result = subprocess.run(
                ["git", "config", "--global", "core.preloadindex"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            if result.returncode != 0 or result.stdout.strip().lower() != "true":
                recommendations.append(
                    Recommendation(
                        title="Enable Git Preload Index",
                        description="Preloads index operations in parallel, improving performance "
                        "for large repositories.",
                        category="quick_wins",
                        impact="Low-Medium (10-15% faster)",
                        effort="1 minute",
                        commands=["git config --global core.preloadindex true"],
                    )
                )

            # Check feature.manyFiles
            result = subprocess.run(
                ["git", "config", "--global", "feature.manyFiles"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            if result.returncode != 0 or result.stdout.strip().lower() != "true":
                recommendations.append(
                    Recommendation(
                        title="Enable manyFiles Feature",
                        description="Optimizes Git for repositories with many files. "
                        "Enables several performance features automatically.",
                        category="recommended",
                        impact="Medium (faster status, add, commit)",
                        effort="1 minute",
                        commands=["git config --global feature.manyFiles true"],
                    )
                )

        except Exception:
            pass  # Git config checks are optional

        return recommendations

    def _check_windows_specific(self) -> list[Recommendation]:
        """Check Windows-specific performance issues."""
        recommendations = []

        # Check for antivirus pattern (first access slow, then fast)
        if self._detect_antivirus_pattern():
            recommendations.append(
                Recommendation(
                    title="Add Windows Defender Exclusion for .git Folders",
                    description="Antivirus real-time scanning detected. First git operations are very slow, "
                    "then fast. Adding .git folders to Windows Defender exclusions can dramatically "
                    "improve performance.",
                    category="quick_wins",
                    impact="High (30s → 350ms for git status)",
                    effort="5 minutes",
                    commands=[
                        "# Run in PowerShell as Administrator:",
                        "Add-MpPreference -ExclusionPath 'C:\\Path\\To\\Your\\Repo\\.git'",
                    ],
                    platform="windows",
                )
            )

        # Check long paths
        try:
            result = subprocess.run(
                ["git", "config", "--global", "core.longpaths"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            if result.returncode != 0 or result.stdout.strip().lower() != "true":
                recommendations.append(
                    Recommendation(
                        title="Enable Long Paths Support",
                        description="Windows has a 260-character path limit by default. "
                        "Enabling long paths prevents errors with deep directory structures.",
                        category="recommended",
                        impact="Low (prevents errors)",
                        effort="2 minutes",
                        commands=["git config --global core.longpaths true"],
                        platform="windows",
                    )
                )
        except Exception:
            pass

        return recommendations

    def _check_performance_patterns(self) -> list[Recommendation]:
        """Check for performance patterns and suggest improvements."""
        recommendations = []

        # Check if git_status is slow on average
        by_operation = self.analyzer.get_by_operation()
        if "git_status" in by_operation:
            stats = self.analyzer.get_operation_stats("git_status")
            if stats["avg_ms"] > 2000:
                recommendations.append(
                    Recommendation(
                        title="Run Git Garbage Collection",
                        description=f"git_status averaging {stats['avg_ms']:.0f}ms, which is slow. "
                        "Running git gc can optimize the repository and improve performance.",
                        category="recommended",
                        impact="Medium (20-40% faster)",
                        effort="5-10 minutes (depending on repo size)",
                        commands=[
                            "cd /path/to/repo",
                            "git gc --aggressive",
                            "git repack -a -d --depth=250 --window=250",
                        ],
                    )
                )

        # Check if list_tags is slow
        if "list_tags" in by_operation:
            stats = self.analyzer.get_operation_stats("list_tags")
            if stats["avg_ms"] > 1000:
                recommendations.append(
                    Recommendation(
                        title="Consider Tag Caching",
                        description=f"list_tags averaging {stats['avg_ms']:.0f}ms. "
                        "Tags rarely change - consider implementing a cache with longer TTL.",
                        category="long_term",
                        impact="Medium (saves 1-3s per operation)",
                        effort="Development task",
                    )
                )

        # Check for many slow operations
        slow_ops = self.analyzer.get_slow_operations(self.analyzer.SLOW_THRESHOLD_MS)
        if len(slow_ops) > 10:
            recommendations.append(
                Recommendation(
                    title="Profile Repository Size",
                    description=f"{len(slow_ops)} slow operations detected. "
                    "Consider if repository is too large or needs cleanup.",
                    category="long_term",
                    impact="Variable",
                    effort="Investigation required",
                    commands=["git count-objects -vH", "du -sh .git"],
                )
            )

        return recommendations

    def _detect_antivirus_pattern(self) -> bool:
        """
        Detect if antivirus is likely causing slowdowns.

        Pattern: First git operation very slow (>10s), subsequent ones fast (<1s).
        """
        by_operation = self.analyzer.get_by_operation()

        for _operation, entries in by_operation.items():
            if len(entries) < 2:
                continue

            # Sort by timestamp
            sorted_entries = sorted(entries, key=lambda e: e.timestamp)

            # Check if first entry is much slower than average of rest
            first_duration = sorted_entries[0].duration_ms
            rest_durations = [e.duration_ms for e in sorted_entries[1:]]

            if rest_durations:
                avg_rest = sum(rest_durations) / len(rest_durations)

                # First call >10s, rest <1s → likely antivirus
                if first_duration > 10000 and avg_rest < 1000:
                    return True

        return False


class BaselineManager:
    """Manages performance baselines and historical data."""

    def __init__(self, storage_path: Path | None = None):
        if storage_path is None:
            from pygitmerge.utils.logging_config import get_logs_dir

            logs_dir = get_logs_dir()
            self.storage_path = logs_dir.parent / "perf_baselines.json"
        else:
            self.storage_path = storage_path

        self._data = self._load_baselines()

    def _load_baselines(self) -> dict:
        """Load baselines from JSON file."""
        if not self.storage_path.exists():
            return {}

        try:
            with open(self.storage_path, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_baselines(self) -> None:
        """Save baselines to JSON file."""
        try:
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2)
        except Exception:
            pass  # Silent failure for baseline storage

    def update_baseline(self, operation: str, stats: dict[str, Any]) -> None:
        """
        Update baseline for an operation.

        Args:
            operation: Operation name (e.g., "git_status")
            stats: Stats dict with avg_ms, p90_ms, etc.
        """
        today = datetime.now().strftime("%Y-%m-%d")

        if operation not in self._data:
            self._data[operation] = {
                "baseline_ms": stats["avg_ms"],
                "baseline_date": today,
                "samples": [],
            }

        # Add sample
        sample = {
            "date": today,
            "avg_ms": stats["avg_ms"],
            "p90_ms": stats.get("median_ms", stats["avg_ms"]),
            "max_ms": stats["max_ms"],
            "count": stats["count"],
        }

        # Remove old sample from same day (replace)
        self._data[operation]["samples"] = [
            s for s in self._data[operation]["samples"] if s["date"] != today
        ]

        # Add new sample
        self._data[operation]["samples"].append(sample)

        # Keep only last 30 days
        if len(self._data[operation]["samples"]) > 30:
            self._data[operation]["samples"] = self._data[operation]["samples"][-30:]

        # Update baseline if we have enough samples (use median of last 7 days)
        if len(self._data[operation]["samples"]) >= 3:
            recent_samples = self._data[operation]["samples"][-7:]
            recent_avgs = [s["avg_ms"] for s in recent_samples]
            recent_avgs.sort()
            median_idx = len(recent_avgs) // 2
            self._data[operation]["baseline_ms"] = recent_avgs[median_idx]
            self._data[operation]["baseline_date"] = recent_samples[-1]["date"]

        self._save_baselines()

    def get_baseline(self, operation: str) -> dict[str, Any] | None:
        """
        Get baseline for an operation.

        Returns:
            Dict with baseline_ms, baseline_date, samples or None
        """
        return self._data.get(operation)

    def reset_baseline(self, operation: str | None = None) -> None:
        """
        Reset baseline for operation (or all if None).

        Args:
            operation: Operation name or None for all
        """
        if operation is None:
            self._data = {}
        elif operation in self._data:
            del self._data[operation]

        self._save_baselines()


class TrendAnalyzer:
    """Analyzes performance trends over time."""

    def __init__(self, baseline_manager: BaselineManager):
        self.baseline_manager = baseline_manager

    def analyze_trend(self, operation: str, current_stats: dict[str, Any]) -> dict[str, Any]:
        """
        Analyze performance trend for an operation.

        Args:
            operation: Operation name
            current_stats: Current statistics (avg_ms, max_ms, etc.)

        Returns:
            Dict with trend analysis
        """
        baseline = self.baseline_manager.get_baseline(operation)

        if not baseline:
            return {
                "operation": operation,
                "trend": "unknown",
                "trend_icon": "➖",
                "change_pct": 0.0,
                "current_vs_baseline": 1.0,
                "recommendation": "Not enough historical data",
                "status": "new",
            }

        baseline_ms = baseline["baseline_ms"]
        current_ms = current_stats["avg_ms"]

        # Calculate change
        if baseline_ms == 0:
            change_pct = 0.0
            ratio = 1.0
        else:
            change_pct = ((current_ms - baseline_ms) / baseline_ms) * 100
            ratio = current_ms / baseline_ms

        # Determine trend
        if abs(change_pct) < 5:
            trend = "stable"
            trend_icon = "→"
            status = "ok"
        elif change_pct < -5:
            trend = "improving"
            trend_icon = "↓"
            status = "good"
        else:
            trend = "degrading"
            trend_icon = "↑"
            status = "warning" if change_pct < 20 else "critical"

        # Generate recommendation
        recommendation = self._get_trend_recommendation(trend, change_pct, ratio)

        return {
            "operation": operation,
            "trend": trend,
            "trend_icon": trend_icon,
            "change_pct": change_pct,
            "current_vs_baseline": ratio,
            "baseline_ms": baseline_ms,
            "current_ms": current_ms,
            "recommendation": recommendation,
            "status": status,
            "samples_count": len(baseline.get("samples", [])),
        }

    def _get_trend_recommendation(self, trend: str, change_pct: float, ratio: float) -> str:
        """Generate recommendation based on trend."""
        if trend == "stable":
            return "Performance is stable"
        elif trend == "improving":
            return f"Performance improved by {abs(change_pct):.1f}%"
        else:
            if ratio > 2.0:
                return f"Critical: {ratio:.1f}x slower than baseline! Investigate immediately"
            elif ratio > 1.5:
                return f"Warning: {ratio:.1f}x slower than baseline. Consider running git gc"
            else:
                return f"Performance degraded by {change_pct:.1f}%. Monitor closely"

    def get_all_trends(self, analyzer: PerfAnalyzer) -> dict[str, dict[str, Any]]:
        """
        Get trends for all operations.

        Args:
            analyzer: PerfAnalyzer instance

        Returns:
            Dict mapping operation name to trend analysis
        """
        trends = {}
        by_operation = analyzer.get_by_operation()

        for operation in by_operation:
            stats = analyzer.get_operation_stats(operation)
            trends[operation] = self.analyze_trend(operation, stats)

        return trends


@dataclass
class Anomaly:
    """Represents a detected performance anomaly."""

    type: (
        str  # "first_time_slowness", "progressive_degradation", "spike_pattern", "backend_fallback"
    )
    severity: str  # "info", "warning", "critical"
    title: str
    description: str
    operations: list[str]  # Affected operations
    evidence: dict[str, Any]  # Supporting data
    recommendation: str


class AnomalyDetector:
    """Detects performance anomalies and patterns."""

    def __init__(self, analyzer: PerfAnalyzer, baseline_manager: BaselineManager | None = None):
        self.analyzer = analyzer
        self.baseline_manager = baseline_manager

    def detect_all_anomalies(self) -> list[Anomaly]:
        """
        Detect all types of anomalies.

        Returns:
            List of detected anomalies
        """
        anomalies = []

        # Pattern 1: First-time slowness (Antivirus)
        anomalies.extend(self._detect_first_time_slowness())

        # Pattern 2: Progressive degradation (with baseline data)
        if self.baseline_manager:
            anomalies.extend(self._detect_progressive_degradation())

        # Pattern 3: Spike patterns
        anomalies.extend(self._detect_spike_patterns())

        # Pattern 4: Backend fallback
        anomalies.extend(self._detect_backend_fallback())

        # Sort by severity
        severity_order = {"critical": 0, "warning": 1, "info": 2}
        anomalies.sort(key=lambda a: severity_order.get(a.severity, 3))

        return anomalies

    def _detect_first_time_slowness(self) -> list[Anomaly]:
        """
        Detect first-time slowness pattern (likely antivirus).

        Pattern: First operation >10s, subsequent ones <1s.
        """
        anomalies = []
        by_operation = self.analyzer.get_by_operation()

        for operation, entries in by_operation.items():
            if len(entries) < 2:
                continue

            # Sort by timestamp
            sorted_entries = sorted(entries, key=lambda e: e.timestamp)

            # Check if first entry is much slower than average of rest
            first_duration = sorted_entries[0].duration_ms
            rest_durations = [e.duration_ms for e in sorted_entries[1:]]

            if rest_durations:
                avg_rest = sum(rest_durations) / len(rest_durations)

                # First call >10s, rest <1s → likely antivirus
                if first_duration > 10000 and avg_rest < 1000:
                    anomalies.append(
                        Anomaly(
                            type="first_time_slowness",
                            severity="warning",
                            title="First-Time Slowness Detected",
                            description=f"{operation} was {first_duration / 1000:.1f}s on first call, "
                            f"then averaged {avg_rest:.0f}ms. This pattern suggests antivirus scanning.",
                            operations=[operation],
                            evidence={
                                "first_duration_ms": first_duration,
                                "subsequent_avg_ms": avg_rest,
                                "ratio": first_duration / avg_rest,
                            },
                            recommendation="Add .git folders to antivirus exclusions (see Recommendations section)",
                        )
                    )

        return anomalies

    def _detect_progressive_degradation(self) -> list[Anomaly]:
        """
        Detect progressive degradation over time.

        Uses baseline data to detect operations getting consistently slower.
        """
        anomalies = []

        if not self.baseline_manager:
            return anomalies

        by_operation = self.analyzer.get_by_operation()

        for operation in by_operation:
            baseline_data = self.baseline_manager.get_baseline(operation)
            if not baseline_data or len(baseline_data.get("samples", [])) < 5:
                continue

            # Get last 5 samples
            samples = baseline_data["samples"][-5:]
            avgs = [s["avg_ms"] for s in samples]

            # Check if consistently increasing
            is_degrading = all(avgs[i] <= avgs[i + 1] for i in range(len(avgs) - 1))

            if is_degrading and avgs[-1] > avgs[0] * 1.3:  # 30% slower
                increase_pct = ((avgs[-1] - avgs[0]) / avgs[0]) * 100

                anomalies.append(
                    Anomaly(
                        type="progressive_degradation",
                        severity="warning" if increase_pct < 50 else "critical",
                        title="Progressive Performance Degradation",
                        description=f"{operation} has been getting progressively slower over the last "
                        f"{len(samples)} days ({avgs[0]:.0f}ms → {avgs[-1]:.0f}ms, +{increase_pct:.0f}%).",
                        operations=[operation],
                        evidence={
                            "samples": samples,
                            "initial_ms": avgs[0],
                            "current_ms": avgs[-1],
                            "increase_pct": increase_pct,
                        },
                        recommendation="Consider running git gc or investigating repository growth",
                    )
                )

        return anomalies

    def _detect_spike_patterns(self) -> list[Anomaly]:
        """
        Detect regular spike patterns.

        Identifies operations with inconsistent timing (high variance).
        """
        anomalies = []
        by_operation = self.analyzer.get_by_operation()

        for operation, entries in by_operation.items():
            if len(entries) < 5:
                continue

            durations = [e.duration_ms for e in entries]
            avg = sum(durations) / len(durations)

            # Calculate variance
            variance = sum((d - avg) ** 2 for d in durations) / len(durations)
            std_dev = variance**0.5

            # High coefficient of variation (CV > 0.5 = high variance)
            cv = std_dev / avg if avg > 0 else 0

            if cv > 0.5:
                spikes = [d for d in durations if d > avg + 2 * std_dev]

                if len(spikes) >= 2:
                    anomalies.append(
                        Anomaly(
                            type="spike_pattern",
                            severity="info",
                            title="Inconsistent Performance Detected",
                            description=f"{operation} shows high variance (CV={cv:.2f}). "
                            f"Average {avg:.0f}ms, but {len(spikes)} spikes detected "
                            f"(max: {max(durations):.0f}ms).",
                            operations=[operation],
                            evidence={
                                "avg_ms": avg,
                                "std_dev_ms": std_dev,
                                "coefficient_of_variation": cv,
                                "spike_count": len(spikes),
                                "max_spike_ms": max(spikes) if spikes else 0,
                            },
                            recommendation="Performance is inconsistent. Check for concurrent processes or disk I/O",
                        )
                    )

        return anomalies

    def _detect_backend_fallback(self) -> list[Anomaly]:
        """
        Detect backend fallback pattern (pygit2 → CLI).

        Looks for details indicating backend switches.
        """
        anomalies = []

        # Look for operations with backend details
        operations_with_backends = {}

        for entry in self.analyzer.entries:
            if "backend" in entry.details:
                backend = entry.details["backend"]
                if entry.operation not in operations_with_backends:
                    operations_with_backends[entry.operation] = []
                operations_with_backends[entry.operation].append((backend, entry.duration_ms))

        # Check for fallback pattern
        for operation, backend_data in operations_with_backends.items():
            backends = [b for b, _ in backend_data]
            unique_backends = set(backends)

            # If we see both pygit2 and cli, check if CLI is slower
            if "pygit2" in unique_backends and "cli" in unique_backends:
                pygit2_durations = [d for b, d in backend_data if b == "pygit2"]
                cli_durations = [d for b, d in backend_data if b == "cli"]

                if pygit2_durations and cli_durations:
                    pygit2_avg = sum(pygit2_durations) / len(pygit2_durations)
                    cli_avg = sum(cli_durations) / len(cli_durations)

                    if cli_avg > pygit2_avg * 1.5:  # CLI 50% slower
                        anomalies.append(
                            Anomaly(
                                type="backend_fallback",
                                severity="info",
                                title="Backend Fallback Detected",
                                description=f"{operation} uses both pygit2 ({pygit2_avg:.0f}ms avg) "
                                f"and CLI fallback ({cli_avg:.0f}ms avg). CLI is {cli_avg / pygit2_avg:.1f}x slower.",
                                operations=[operation],
                                evidence={
                                    "pygit2_avg_ms": pygit2_avg,
                                    "cli_avg_ms": cli_avg,
                                    "pygit2_count": len(pygit2_durations),
                                    "cli_count": len(cli_durations),
                                },
                                recommendation="Investigate why pygit2 fallback occurs. May indicate compatibility issues",
                            )
                        )

        return anomalies


class SessionAnomalyDetector:
    """Detects anomalies in repository load sessions."""

    def __init__(self, analyzer: PerfAnalyzer):
        self.analyzer = analyzer

    def detect_session_anomalies(self) -> list[dict[str, Any]]:
        """
        Detect anomalous repository load sessions.

        Returns:
            List of anomaly dictionaries
        """
        import statistics

        sessions = self.analyzer.get_sessions()
        anomalies = []

        # Calculate baseline (median of all sessions)
        session_stats = [self.analyzer.get_session_stats(sid) for sid in sessions]
        if len(session_stats) < 2:
            return []  # Not enough data

        op_counts = [s["total_operations"] for s in session_stats]
        baseline_ops = statistics.median(op_counts)

        # Detect sessions with significantly more operations
        for stats in session_stats:
            ops = stats["total_operations"]
            deviation = (ops - baseline_ops) / baseline_ops if baseline_ops > 0 else 0

            if deviation > 1.5:  # 150% more operations than baseline
                anomalies.append(
                    {
                        "type": "excessive_operations",
                        "session_id": stats["session_id"],
                        "start_time": stats["start_time"],
                        "operations": ops,
                        "baseline": baseline_ops,
                        "severity": "high" if deviation > 3 else "medium",
                        "message": f"Session has {ops} operations (baseline: {baseline_ops:.0f})",
                    }
                )

        return anomalies


def find_latest_perf_log() -> Path | None:
    """Find the most recent performance log file."""
    from pygitmerge.utils.logging_config import get_logs_dir

    logs_dir = get_logs_dir()
    if not logs_dir.exists():
        return None

    # Look for perf logs
    perf_logs = list(logs_dir.glob("*perf.log"))
    if not perf_logs:
        return None

    # Return most recent
    return max(perf_logs, key=lambda p: p.stat().st_mtime)


def compare_logs(log1_path: Path, log2_path: Path) -> None:
    """Compare two performance logs."""

    parser_obj = PerfLogParser()

    # Parse both logs
    entries1 = parser_obj.parse_file(log1_path)
    entries2 = parser_obj.parse_file(log2_path)

    if not entries1 or not entries2:
        print("Error: One or both logs have no performance data.", file=sys.stderr)
        sys.exit(1)

    analyzer1 = PerfAnalyzer(entries1)
    analyzer2 = PerfAnalyzer(entries2)

    # Print comparison
    print("=" * 80)
    print("Performance Comparison")
    print("=" * 80)
    print()
    print(f"Log 1: {log1_path.name} ({len(entries1)} operations)")
    print(f"Log 2: {log2_path.name} ({len(entries2)} operations)")
    print()

    # Compare by operation
    ops1 = analyzer1.get_by_operation()
    ops2 = analyzer2.get_by_operation()

    all_ops = set(ops1.keys()) | set(ops2.keys())

    print(f"{'Operation':<25} {'Log 1':<12} {'Log 2':<12} {'Change':<15}")
    print("-" * 80)

    for operation in sorted(all_ops):
        stats1 = analyzer1.get_operation_stats(operation) if operation in ops1 else None
        stats2 = analyzer2.get_operation_stats(operation) if operation in ops2 else None

        if stats1 and stats2:
            avg1 = stats1["avg_ms"]
            avg2 = stats2["avg_ms"]
            change_pct = ((avg2 - avg1) / avg1) * 100 if avg1 > 0 else 0

            # Format change with color indicator
            if abs(change_pct) < 5:
                indicator = "→"  # Stable
            elif change_pct < -5:
                indicator = "✓"  # Improved
            else:
                indicator = "✗"  # Degraded

            print(f"{operation:<25} {avg1:>9.1f}ms {avg2:>9.1f}ms {indicator} {change_pct:>+6.1f}%")
        elif stats1:
            print(f"{operation:<25} {stats1['avg_ms']:>9.1f}ms {'N/A':<12} (removed)")
        else:
            print(f"{operation:<25} {'N/A':<12} {stats2['avg_ms']:>9.1f}ms (new)")

    print()


def watch_mode() -> None:
    """Watch mode - monitor performance log in real-time."""
    import time

    log_file = find_latest_perf_log()
    if not log_file:
        print("Error: No performance log file found.", file=sys.stderr)
        sys.exit(1)

    print(f"Watching: {log_file.name}")
    print("Press Ctrl+C to stop...")
    print()

    # Track last file size to detect new entries
    last_size = log_file.stat().st_size
    parser_obj = PerfLogParser()

    try:
        while True:
            current_size = log_file.stat().st_size

            if current_size > last_size:
                # New data available
                entries = parser_obj.parse_file(log_file)

                if entries:
                    # Show only recent entries
                    recent = entries[-5:]  # Last 5
                    for entry in recent:
                        # Color code by speed
                        if entry.duration_ms > PerfAnalyzer.CRITICAL_THRESHOLD_MS:
                            indicator = "🔴"
                        elif entry.duration_ms > PerfAnalyzer.SLOW_THRESHOLD_MS:
                            indicator = "🟡"
                        else:
                            indicator = "✓"

                        caller_info = f" [from {entry.caller}]" if entry.caller else ""
                        print(
                            f"{entry.timestamp.strftime('%H:%M:%S')} | "
                            f"{entry.operation:<20} {entry.duration_ms:>8.1f}ms "
                            f"{indicator}{caller_info}"
                        )

                last_size = current_size

            time.sleep(1)  # Check every second

    except KeyboardInterrupt:
        print("\nStopped watching.")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Analyze PyGitMerge performance logs")
    parser.add_argument("log_file", nargs="?", help="Path to performance log file")
    parser.add_argument(
        "--summary",
        "-s",
        action="store_true",
        help="Show summary report",
    )
    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("LOG1", "LOG2"),
        help="Compare two performance logs",
    )
    parser.add_argument(
        "--watch",
        "-w",
        action="store_true",
        help="Watch mode - monitor performance log in real-time",
    )

    args = parser.parse_args()

    # Watch mode
    if args.watch:
        watch_mode()
        return

    # Compare mode
    if args.compare:
        log1 = Path(args.compare[0])
        log2 = Path(args.compare[1])

        if not log1.exists():
            print(f"Error: Log file not found: {log1}", file=sys.stderr)
            sys.exit(1)
        if not log2.exists():
            print(f"Error: Log file not found: {log2}", file=sys.stderr)
            sys.exit(1)

        compare_logs(log1, log2)
        return

    # Regular analysis mode
    # Determine log file
    if args.log_file:
        log_file = Path(args.log_file)
    else:
        log_file = find_latest_perf_log()
        if not log_file:
            print("Error: No performance log files found.", file=sys.stderr)
            print("Log directory:", file=sys.stderr)
            from pygitmerge.utils.logging_config import get_logs_dir

            print(f"  {get_logs_dir()}", file=sys.stderr)
            sys.exit(1)

    if not log_file.exists():
        print(f"Error: Log file not found: {log_file}", file=sys.stderr)
        sys.exit(1)

    print(f"Analyzing: {log_file.name}")
    print()

    # Parse log
    parser_obj = PerfLogParser()
    entries = parser_obj.parse_file(log_file)

    if not entries:
        print("No performance data found in log file.")
        sys.exit(0)

    # Analyze
    analyzer = PerfAnalyzer(entries)

    # Generate report
    generator = ReportGenerator(analyzer)
    report = generator.generate_summary_report()
    print(report)


if __name__ == "__main__":
    main()
