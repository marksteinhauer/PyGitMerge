"""Tests for lazy tree loading manager."""

import tempfile
from pathlib import Path

import pytest

from pygitmerge.models.changes import FileStatus
from pygitmerge.ui.lazy_tree_manager import (
    BackgroundTreeWalker,
    FileTreeCache,
    LazyFileTreeManager,
    LazyTreeNode,
)


class TestLazyTreeNode:
    """Tests for LazyTreeNode dataclass."""

    def test_create_file_node(self):
        """Test creating a file node."""
        node = LazyTreeNode(
            path=Path("src/main.py"),
            name="main.py",
            is_dir=False,
        )
        assert node.path == Path("src/main.py")
        assert node.name == "main.py"
        assert node.is_dir is False
        assert node.is_loaded is False
        assert node.children is None
        assert node.status is None

    def test_create_directory_node(self):
        """Test creating a directory node."""
        node = LazyTreeNode(
            path=Path("src"),
            name="src",
            is_dir=True,
            has_children=True,
        )
        assert node.is_dir is True
        assert node.has_children is True

    def test_node_with_status(self):
        """Test node with git status."""
        node = LazyTreeNode(
            path=Path("changed.py"),
            name="changed.py",
            is_dir=False,
            status=FileStatus.MODIFIED,
        )
        assert node.status == FileStatus.MODIFIED

    def test_node_hashable(self):
        """Test that nodes are hashable (can be used in sets/dicts)."""
        node1 = LazyTreeNode(path=Path("test.py"), name="test.py", is_dir=False)
        node2 = LazyTreeNode(path=Path("test.py"), name="test.py", is_dir=False)
        node3 = LazyTreeNode(path=Path("other.py"), name="other.py", is_dir=False)

        # Same path = same hash
        assert hash(node1) == hash(node2)
        # Different path = different hash
        assert hash(node1) != hash(node3)

        # Can be used in set
        node_set = {node1, node3}
        assert len(node_set) == 2


class TestFileTreeCache:
    """Tests for FileTreeCache."""

    def test_get_set_node(self):
        """Test getting and setting nodes."""
        cache = FileTreeCache()
        node = LazyTreeNode(path=Path("test.py"), name="test.py", is_dir=False)

        cache.set_node(node)
        retrieved = cache.get_node(Path("test.py"))

        assert retrieved is node

    def test_get_nonexistent_node(self):
        """Test getting a node that doesn't exist."""
        cache = FileTreeCache()
        assert cache.get_node(Path("nonexistent.py")) is None

    def test_get_set_children(self):
        """Test getting and setting children."""
        cache = FileTreeCache()

        # Create parent node
        parent = LazyTreeNode(path=Path("src"), name="src", is_dir=True)
        cache.set_node(parent)

        # Children not loaded yet
        assert cache.get_children(Path("src")) is None

        # Set children
        children = [
            LazyTreeNode(path=Path("src/a.py"), name="a.py", is_dir=False),
            LazyTreeNode(path=Path("src/b.py"), name="b.py", is_dir=False),
        ]
        cache.set_children(Path("src"), children)

        # Now children are available
        retrieved = cache.get_children(Path("src"))
        assert retrieved == children
        assert parent.is_loaded is True

    def test_set_status(self):
        """Test setting git status."""
        cache = FileTreeCache()
        node = LazyTreeNode(path=Path("test.py"), name="test.py", is_dir=False)
        cache.set_node(node)

        cache.set_status(Path("test.py"), FileStatus.MODIFIED)

        assert cache.get_status(Path("test.py")) == FileStatus.MODIFIED
        assert node.status == FileStatus.MODIFIED

    def test_invalidate_all(self):
        """Test invalidating entire cache."""
        cache = FileTreeCache()
        cache.set_node(LazyTreeNode(path=Path("a.py"), name="a.py", is_dir=False))
        cache.set_node(LazyTreeNode(path=Path("b.py"), name="b.py", is_dir=False))
        cache.set_status(Path("a.py"), FileStatus.MODIFIED)

        cache.invalidate()

        assert cache.get_node(Path("a.py")) is None
        assert cache.get_node(Path("b.py")) is None
        assert cache.get_status(Path("a.py")) is None

    def test_clear(self):
        """Test clearing cache."""
        cache = FileTreeCache()
        cache.set_node(LazyTreeNode(path=Path("test.py"), name="test.py", is_dir=False))

        cache.clear()

        assert cache.get_node(Path("test.py")) is None


class TestLazyFileTreeManager:
    """Tests for LazyFileTreeManager."""

    @pytest.fixture
    def temp_repo(self):
        """Create a temporary directory structure for testing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)

            # Create directory structure
            (root / "src").mkdir()
            (root / "src" / "main.py").touch()
            (root / "src" / "utils.py").touch()
            (root / "src" / "subdir").mkdir()
            (root / "src" / "subdir" / "helper.py").touch()
            (root / "tests").mkdir()
            (root / "tests" / "test_main.py").touch()
            (root / "README.md").touch()
            (root / ".git").mkdir()  # Should be ignored
            (root / ".git" / "config").touch()

            yield root

    def test_load_root(self, temp_repo):
        """Test loading root level items."""
        manager = LazyFileTreeManager(temp_repo)
        nodes = manager.load_root()

        names = {n.name for n in nodes}
        assert "src" in names
        assert "tests" in names
        assert "README.md" in names
        assert ".git" not in names  # Should be excluded

    def test_load_root_directories_first(self, temp_repo):
        """Test that directories come before files."""
        manager = LazyFileTreeManager(temp_repo)
        nodes = manager.load_root()

        # Find transition point from dirs to files
        found_file = False
        for node in nodes:
            if not node.is_dir:
                found_file = True
            elif found_file:
                pytest.fail("Directory found after file - sorting is wrong")
        assert found_file  # Verify we actually found files to validate ordering

    def test_load_children(self, temp_repo):
        """Test loading children of a directory."""
        manager = LazyFileTreeManager(temp_repo)
        manager.load_root()  # Need to load root first

        children = manager.load_children(Path("src"))

        names = {n.name for n in children}
        assert "main.py" in names
        assert "utils.py" in names
        assert "subdir" in names

    def test_children_cached(self, temp_repo):
        """Test that children are cached after loading."""
        manager = LazyFileTreeManager(temp_repo)
        manager.load_root()

        # First load
        children1 = manager.load_children(Path("src"))
        # Second load should return same list
        children2 = manager.request_children(Path("src"))

        assert children1 is children2

    def test_status_map(self, temp_repo):
        """Test setting and using status map."""
        manager = LazyFileTreeManager(temp_repo)

        status_map = {
            Path("src/main.py"): FileStatus.MODIFIED,
            Path("README.md"): FileStatus.ADDED,
        }
        manager.set_status_map(status_map)

        nodes = manager.load_root()

        readme_node = next(n for n in nodes if n.name == "README.md")
        assert readme_node.status == FileStatus.ADDED

    def test_invalidate(self, temp_repo):
        """Test cache invalidation."""
        manager = LazyFileTreeManager(temp_repo)
        manager.load_root()
        manager.load_children(Path("src"))

        manager.invalidate()

        # Cache should be empty
        assert manager.cache.get_node(Path("src")) is None

    def test_dir_has_visible_children(self, temp_repo):
        """Test detection of directories with children."""
        manager = LazyFileTreeManager(temp_repo)
        nodes = manager.load_root()

        src_node = next(n for n in nodes if n.name == "src")
        assert src_node.has_children is True

    def test_empty_directory(self, temp_repo):
        """Test handling of empty directories."""
        # Create empty directory
        (temp_repo / "empty_dir").mkdir()

        manager = LazyFileTreeManager(temp_repo)
        nodes = manager.load_root()

        empty_node = next(n for n in nodes if n.name == "empty_dir")
        assert empty_node.has_children is False


class TestBackgroundTreeWalker:
    """Tests for BackgroundTreeWalker."""

    @pytest.fixture
    def temp_repo(self):
        """Create a temporary directory structure for testing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)

            # Create directory structure
            (root / "src").mkdir()
            (root / "src" / "main.py").touch()
            (root / "src" / "utils.py").touch()
            (root / "tests").mkdir()
            (root / "tests" / "test_main.py").touch()
            (root / ".git").mkdir()

            yield root

    def test_walker_finds_all_files(self, temp_repo, qtbot):
        """Test that walker finds all files."""
        from PyQt6.QtCore import Qt

        cache = FileTreeCache()
        walker = BackgroundTreeWalker(temp_repo, cache)

        batches = []
        # Use QueuedConnection to ensure signal is processed in main thread event loop
        walker.batch_ready.connect(lambda b: batches.append(b), Qt.ConnectionType.QueuedConnection)

        with qtbot.waitSignal(walker.finished_walking, timeout=5000):
            walker.start()

        # Process any pending events to ensure all signals are delivered
        from PyQt6.QtWidgets import QApplication

        QApplication.processEvents()

        # Flatten batches
        all_nodes = [node for batch in batches for node in batch]
        names = {n.name for n in all_nodes}

        assert "src" in names
        assert "main.py" in names
        assert "utils.py" in names
        assert "tests" in names
        assert "test_main.py" in names
        assert ".git" not in names

    def test_walker_can_be_stopped(self, temp_repo, qtbot):
        """Test that walker can be stopped."""
        cache = FileTreeCache()
        walker = BackgroundTreeWalker(temp_repo, cache)

        walker.start()
        walker.stop()
        walker.wait(1000)

        assert not walker.isRunning()

    def test_walker_emits_finished(self, temp_repo, qtbot):
        """Test that walker emits finished signal."""
        cache = FileTreeCache()
        walker = BackgroundTreeWalker(temp_repo, cache)

        finished_count = [0]  # Use list to allow mutation in lambda

        def on_finished():
            finished_count[0] += 1

        walker.finished_walking.connect(on_finished)

        # Start and wait for the thread to complete
        walker.start()
        walker.wait(5000)

        # Process pending Qt events to ensure signal delivery
        from PyQt6.QtWidgets import QApplication

        QApplication.processEvents()

        # Signal should have been emitted
        assert finished_count[0] == 1, f"Expected 1 finished signal, got {finished_count[0]}"
