"""Unit tests for git_events module (pure Python callback pattern)."""

import pytest

from pygitmerge.core.git_events import (
    GitCommandEvent,
    GitEventEmitter,
    emit_git_command,
    get_git_events,
    reset_git_events,
)


class TestGitCommandEvent:
    """Tests for GitCommandEvent dataclass."""

    def test_event_creation(self):
        """Test creating a GitCommandEvent."""
        event = GitCommandEvent(
            command="checkout",
            args={"branch": "main"},
            duration_ms=50.5,
            success=True,
            backend="pygit2",
            stdout="Switched to branch 'main'",
            stderr="",
            source="user",
        )

        assert event.command == "checkout"
        assert event.args == {"branch": "main"}
        assert event.duration_ms == 50.5
        assert event.success is True
        assert event.backend == "pygit2"
        assert event.stdout == "Switched to branch 'main'"
        assert event.stderr == ""
        assert event.source == "user"

    def test_event_with_defaults(self):
        """Test creating event with minimal fields."""
        event = GitCommandEvent(
            command="status",
            args={},
            duration_ms=0,
            success=True,
            backend="cli",
            stdout="",
            stderr="",
            source="internal",
        )

        assert event.command == "status"
        assert event.args == {}


class TestGitEventEmitter:
    """Tests for GitEventEmitter class."""

    @pytest.fixture
    def emitter(self):
        """Create fresh emitter instance."""
        return GitEventEmitter()

    def test_add_listener(self, emitter):
        """Test adding a listener."""
        events = []
        emitter.add_listener(lambda e: events.append(e))

        assert len(emitter._listeners) == 1

    def test_remove_listener(self, emitter):
        """Test removing a listener."""

        def listener(e):
            pass

        emitter.add_listener(listener)
        assert len(emitter._listeners) == 1

        emitter.remove_listener(listener)
        assert len(emitter._listeners) == 0

    def test_remove_nonexistent_listener(self, emitter):
        """Test removing a listener that doesn't exist."""

        def listener(e):
            pass

        # Should not raise, listeners list stays empty
        emitter.remove_listener(listener)
        assert len(emitter._listeners) == 0

    def test_clear_listeners(self, emitter):
        """Test clearing all listeners."""
        emitter.add_listener(lambda e: None)
        emitter.add_listener(lambda e: None)
        assert len(emitter._listeners) == 2

        emitter.clear_listeners()
        assert len(emitter._listeners) == 0

    def test_emit_command_calls_listeners(self, emitter):
        """Test that emit_command calls all listeners."""
        events = []
        emitter.add_listener(lambda e: events.append(e))

        emitter.emit_command(
            command="commit",
            args={"message": "test"},
            duration_ms=100,
            success=True,
        )

        assert len(events) == 1
        assert events[0].command == "commit"
        assert events[0].args == {"message": "test"}
        assert events[0].duration_ms == 100
        assert events[0].success is True

    def test_emit_command_multiple_listeners(self, emitter):
        """Test that multiple listeners all receive events."""
        events1 = []
        events2 = []
        events3 = []

        emitter.add_listener(lambda e: events1.append(e))
        emitter.add_listener(lambda e: events2.append(e))
        emitter.add_listener(lambda e: events3.append(e))

        emitter.emit_command(command="push")

        assert len(events1) == 1
        assert len(events2) == 1
        assert len(events3) == 1

    def test_emit_command_default_values(self, emitter):
        """Test that emit_command uses default values."""
        events = []
        emitter.add_listener(lambda e: events.append(e))

        emitter.emit_command(command="fetch")

        event = events[0]
        assert event.command == "fetch"
        assert event.args == {}
        assert event.duration_ms == 0
        assert event.success is True
        assert event.backend == "pygit2"
        assert event.stdout == ""
        assert event.stderr == ""
        assert event.source == "user"

    def test_emit_command_with_all_args(self, emitter):
        """Test emit_command with all arguments."""
        events = []
        emitter.add_listener(lambda e: events.append(e))

        emitter.emit_command(
            command="merge",
            args={"branch": "feature"},
            duration_ms=250.5,
            success=False,
            backend="cli",
            stdout="Merging...",
            stderr="Conflict detected",
            source="internal",
        )

        event = events[0]
        assert event.command == "merge"
        assert event.args == {"branch": "feature"}
        assert event.duration_ms == 250.5
        assert event.success is False
        assert event.backend == "cli"
        assert event.stdout == "Merging..."
        assert event.stderr == "Conflict detected"
        assert event.source == "internal"

    def test_listener_error_doesnt_stop_other_listeners(self, emitter):
        """Test that an error in one listener doesn't stop others."""
        events = []

        def failing_listener(e):
            raise RuntimeError("Test error")

        def good_listener(e):
            events.append(e)

        emitter.add_listener(failing_listener)
        emitter.add_listener(good_listener)

        # Should not raise, and good_listener should still be called
        emitter.emit_command(command="status")

        assert len(events) == 1

    def test_duplicate_listener_not_added(self, emitter):
        """Test that the same listener isn't added twice."""

        def listener(e):
            pass

        emitter.add_listener(listener)
        emitter.add_listener(listener)

        assert len(emitter._listeners) == 1


class TestGlobalFunctions:
    """Tests for module-level functions."""

    @pytest.fixture(autouse=True)
    def reset_global_emitter(self):
        """Reset global emitter before and after each test."""
        reset_git_events()
        yield
        reset_git_events()

    def test_get_git_events_returns_singleton(self):
        """Test that get_git_events returns the same instance."""
        emitter1 = get_git_events()
        emitter2 = get_git_events()

        assert emitter1 is emitter2

    def test_reset_git_events_creates_new_instance(self):
        """Test that reset creates a new singleton."""
        emitter1 = get_git_events()
        reset_git_events()
        emitter2 = get_git_events()

        assert emitter1 is not emitter2

    def test_emit_git_command_uses_global_emitter(self):
        """Test that emit_git_command uses the global emitter."""
        events = []
        get_git_events().add_listener(lambda e: events.append(e))

        emit_git_command(command="pull", args={"remote": "origin"})

        assert len(events) == 1
        assert events[0].command == "pull"
        assert events[0].args == {"remote": "origin"}

    def test_reset_clears_listeners(self):
        """Test that reset clears all listeners."""
        emitter = get_git_events()
        emitter.add_listener(lambda e: None)
        assert len(emitter._listeners) == 1

        reset_git_events()

        # Old emitter should be cleared
        assert len(emitter._listeners) == 0

        # New emitter should have no listeners
        new_emitter = get_git_events()
        assert len(new_emitter._listeners) == 0


class TestIntegration:
    """Integration tests for git events system."""

    @pytest.fixture(autouse=True)
    def reset_global_emitter(self):
        """Reset global emitter before and after each test."""
        reset_git_events()
        yield
        reset_git_events()

    def test_full_event_flow(self):
        """Test complete event flow from emit to listener."""
        received_events = []

        def listener(event):
            received_events.append(
                {
                    "command": event.command,
                    "success": event.success,
                    "backend": event.backend,
                }
            )

        get_git_events().add_listener(listener)

        # Emit several commands
        emit_git_command(command="fetch", success=True, backend="pygit2")
        emit_git_command(command="merge", success=False, backend="cli")
        emit_git_command(command="push", success=True, backend="pygit2")

        assert len(received_events) == 3
        assert received_events[0] == {"command": "fetch", "success": True, "backend": "pygit2"}
        assert received_events[1] == {"command": "merge", "success": False, "backend": "cli"}
        assert received_events[2] == {"command": "push", "success": True, "backend": "pygit2"}

    def test_listener_removal_during_event_flow(self):
        """Test that removing listeners works correctly during active use."""
        events1 = []
        events2 = []

        def listener1(e):
            events1.append(e)

        def listener2(e):
            events2.append(e)

        emitter = get_git_events()
        emitter.add_listener(listener1)
        emitter.add_listener(listener2)

        emit_git_command(command="status")
        assert len(events1) == 1
        assert len(events2) == 1

        emitter.remove_listener(listener1)

        emit_git_command(command="diff")
        assert len(events1) == 1  # Should not receive second event
        assert len(events2) == 2  # Should receive both events
