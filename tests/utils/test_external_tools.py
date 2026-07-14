"""Tests for the external tools utility."""

from unittest.mock import MagicMock, patch

from pygitmerge.utils.external_tools import (
    KNOWN_DIFF_TOOLS,
    KNOWN_MERGE_TOOLS,
    detect_available_diff_tools,
    detect_available_merge_tools,
    get_external_diff_tool,
    get_external_merge_tool,
    is_tool_available,
    launch_external_diff,
    launch_external_merge,
)


class TestKnownTools:
    """Tests for known tool configurations."""

    def test_diff_tools_defined(self):
        """Test that diff tools are defined."""
        assert len(KNOWN_DIFF_TOOLS) > 0
        assert "meld" in KNOWN_DIFF_TOOLS
        assert "kdiff3" in KNOWN_DIFF_TOOLS
        assert "code" in KNOWN_DIFF_TOOLS

    def test_merge_tools_defined(self):
        """Test that merge tools are defined."""
        assert len(KNOWN_MERGE_TOOLS) > 0
        assert "meld" in KNOWN_MERGE_TOOLS
        assert "kdiff3" in KNOWN_MERGE_TOOLS

    def test_diff_tool_has_command_and_args(self):
        """Test that diff tools have required fields."""
        for name, config in KNOWN_DIFF_TOOLS.items():
            assert "command" in config, f"{name} missing command"
            assert "args" in config, f"{name} missing args"

    def test_merge_tool_has_command_and_args(self):
        """Test that merge tools have required fields."""
        for name, config in KNOWN_MERGE_TOOLS.items():
            assert "command" in config, f"{name} missing command"
            assert "args" in config, f"{name} missing args"


class TestToolDetection:
    """Tests for tool availability detection."""

    def test_is_tool_available_found(self):
        """Test detecting an available tool."""
        with patch("pygitmerge.utils.external_tools.shutil.which") as mock_which:
            mock_which.return_value = "/usr/bin/meld"

            assert is_tool_available("meld") is True
            mock_which.assert_called_once_with("meld")

    def test_is_tool_available_not_found(self):
        """Test detecting an unavailable tool."""
        with patch("pygitmerge.utils.external_tools.shutil.which") as mock_which:
            mock_which.return_value = None

            assert is_tool_available("nonexistent") is False

    def test_detect_available_diff_tools(self):
        """Test detecting available diff tools."""
        with patch("pygitmerge.utils.external_tools.is_tool_available") as mock_available:
            # Only meld is available
            mock_available.side_effect = lambda name: name == "meld"

            available = detect_available_diff_tools()

            assert "meld" in available
            assert "kdiff3" not in available

    def test_detect_available_merge_tools(self):
        """Test detecting available merge tools."""
        with patch("pygitmerge.utils.external_tools.is_tool_available") as mock_available:
            # Only kdiff3 is available
            mock_available.side_effect = lambda name: name == "kdiff3"

            available = detect_available_merge_tools()

            assert "kdiff3" in available
            assert "meld" not in available


class TestGetConfiguredTools:
    """Tests for getting configured tools from settings."""

    def test_get_external_diff_tool(self):
        """Test getting configured diff tool."""
        with patch("pygitmerge.utils.external_tools.QSettings") as mock_settings:
            instance = MagicMock()
            mock_settings.return_value = instance
            instance.value.return_value = "meld"

            tool = get_external_diff_tool()

            assert tool == "meld"
            instance.value.assert_called_with("tools/external_diff", None)

    def test_get_external_diff_tool_none(self):
        """Test getting diff tool when not configured."""
        with patch("pygitmerge.utils.external_tools.QSettings") as mock_settings:
            instance = MagicMock()
            mock_settings.return_value = instance
            instance.value.return_value = None

            tool = get_external_diff_tool()

            assert tool is None

    def test_get_external_merge_tool(self):
        """Test getting configured merge tool."""
        with patch("pygitmerge.utils.external_tools.QSettings") as mock_settings:
            instance = MagicMock()
            mock_settings.return_value = instance
            instance.value.return_value = "kdiff3"

            tool = get_external_merge_tool()

            assert tool == "kdiff3"


class TestLaunchTools:
    """Tests for launching external tools."""

    def test_launch_external_diff_known_tool(self, tmp_path):
        """Test launching a known diff tool."""
        left_file = tmp_path / "left.txt"
        right_file = tmp_path / "right.txt"
        left_file.write_text("left content")
        right_file.write_text("right content")

        with patch("pygitmerge.utils.external_tools.subprocess.Popen") as mock_popen:
            result = launch_external_diff(left_file, right_file, "meld")

            assert result is True
            mock_popen.assert_called_once()
            args = mock_popen.call_args[0][0]
            assert args[0] == "meld"
            assert str(left_file) in args
            assert str(right_file) in args

    def test_launch_external_diff_unknown_tool(self, tmp_path):
        """Test launching an unknown diff tool."""
        left_file = tmp_path / "left.txt"
        right_file = tmp_path / "right.txt"
        left_file.write_text("left content")
        right_file.write_text("right content")

        with patch("pygitmerge.utils.external_tools.subprocess.Popen") as mock_popen:
            result = launch_external_diff(left_file, right_file, "/usr/bin/custom-diff")

            assert result is True
            mock_popen.assert_called_once()
            args = mock_popen.call_args[0][0]
            assert args[0] == "/usr/bin/custom-diff"

    def test_launch_external_diff_no_tool_configured(self, tmp_path):
        """Test launching diff when no tool configured."""
        left_file = tmp_path / "left.txt"
        right_file = tmp_path / "right.txt"

        with patch("pygitmerge.utils.external_tools.get_external_diff_tool") as mock_get:
            mock_get.return_value = None

            result = launch_external_diff(left_file, right_file)

            assert result is False

    def test_launch_external_diff_tool_not_found(self, tmp_path):
        """Test launching diff when tool not found."""
        left_file = tmp_path / "left.txt"
        right_file = tmp_path / "right.txt"
        left_file.write_text("content")
        right_file.write_text("content")

        with patch("pygitmerge.utils.external_tools.subprocess.Popen") as mock_popen:
            mock_popen.side_effect = FileNotFoundError("not found")

            result = launch_external_diff(left_file, right_file, "nonexistent")

            assert result is False

    def test_launch_external_merge_known_tool(self, tmp_path):
        """Test launching a known merge tool."""
        left_file = tmp_path / "left.txt"
        right_file = tmp_path / "right.txt"
        base_file = tmp_path / "base.txt"
        merged_file = tmp_path / "merged.txt"

        for f in [left_file, right_file, base_file]:
            f.write_text("content")

        with patch("pygitmerge.utils.external_tools.subprocess.Popen") as mock_popen:
            result = launch_external_merge(left_file, right_file, base_file, merged_file, "meld")

            assert result is True
            mock_popen.assert_called_once()
            args = mock_popen.call_args[0][0]
            assert args[0] == "meld"

    def test_launch_external_merge_no_base(self, tmp_path):
        """Test launching merge without base file."""
        left_file = tmp_path / "left.txt"
        right_file = tmp_path / "right.txt"
        merged_file = tmp_path / "merged.txt"

        left_file.write_text("content")
        right_file.write_text("content")

        with patch("pygitmerge.utils.external_tools.subprocess.Popen"):
            result = launch_external_merge(left_file, right_file, None, merged_file, "kdiff3")

            assert result is True


class TestVSCodeIntegration:
    """Tests for VS Code diff integration."""

    def test_vscode_diff_args(self, tmp_path):
        """Test that VS Code gets correct diff arguments."""
        left_file = tmp_path / "left.txt"
        right_file = tmp_path / "right.txt"
        left_file.write_text("left")
        right_file.write_text("right")

        with patch("pygitmerge.utils.external_tools.subprocess.Popen") as mock_popen:
            result = launch_external_diff(left_file, right_file, "code")

            assert result is True
            args = mock_popen.call_args[0][0]
            assert args[0] == "code"
            assert "--diff" in args
