"""
Git Test Repository Helper.

Provides a simple interface for creating and manipulating test Git repositories.
"""

from pathlib import Path
import pygit2


class GitTestRepo:
    """Helper class for creating and manipulating test Git repositories."""

    def __init__(self, path: Path):
        """
        Initialize test repository.

        Args:
            path: Path where the repository will be created
        """
        self.path = path
        self._repo = None

    def init(self) -> None:
        """Initialize the Git repository."""
        self.path.mkdir(parents=True, exist_ok=True)
        self._repo = pygit2.init_repository(str(self.path), bare=False)

        # Set default configuration
        config = self._repo.config
        config["user.name"] = "Test User"
        config["user.email"] = "test@example.com"
        config["init.defaultBranch"] = "main"

    def commit(
        self,
        message: str,
        author_name: str = "Test User",
        author_email: str = "test@example.com",
    ) -> str:
        """
        Create a commit with a test file.

        Args:
            message: Commit message
            author_name: Author name
            author_email: Author email

        Returns:
            Commit SHA
        """
        # Create a unique file for this commit
        import time

        filename = f"file_{int(time.time() * 1000000)}.txt"
        filepath = self.path / filename
        filepath.write_text(f"{message}\n")

        # Stage the file
        index = self._repo.index
        index.add(filename)
        index.write()

        # Create commit
        tree = index.write_tree()
        author = pygit2.Signature(author_name, author_email)
        committer = author

        # Get parent commit
        try:
            parent = self._repo.revparse_single("HEAD")
            parents = [parent.id]
            is_first_commit = False
        except KeyError:
            parents = []
            is_first_commit = True

        # Create commit
        commit_id = self._repo.create_commit("HEAD", author, committer, message, tree, parents)

        # If this is the first commit, ensure main branch exists and HEAD points to it
        if is_first_commit:
            commit = self._repo.get(commit_id)
            if self._repo.branches.get("main") is None:
                self._repo.branches.local.create("main", commit)
            self._repo.set_head("refs/heads/main")

        return str(commit_id)

    def create_branch(self, name: str) -> None:
        """
        Create a new branch.

        Args:
            name: Branch name
        """
        # Get current commit
        head_commit = self._repo.revparse_single("HEAD")

        # Create branch
        self._repo.branches.local.create(name, head_commit)

    def checkout(self, branch: str) -> None:
        """
        Checkout a branch.

        Args:
            branch: Branch name
        """
        # Use git checkout via CLI for reliability
        self.run_git("checkout", branch)

    def run_git(self, *args) -> str:
        """
        Run a Git command.

        Args:
            *args: Git command arguments

        Returns:
            Command output
        """
        import subprocess

        cmd = ["git", "-C", str(self.path)] + list(args)
        # Set GIT_EDITOR to true to auto-accept merge messages
        env = {"GIT_EDITOR": "true"}
        result = subprocess.run(cmd, capture_output=True, text=True, check=False, env=env)
        if result.returncode != 0:
            print(f"Git command failed: {' '.join(cmd)}")
            print(f"stdout: {result.stdout}")
            print(f"stderr: {result.stderr}")
            raise subprocess.CalledProcessError(
                result.returncode, cmd, result.stdout, result.stderr
            )
        return result.stdout

    @property
    def repo(self) -> pygit2.Repository:
        """Get the underlying pygit2 Repository object."""
        return self._repo
