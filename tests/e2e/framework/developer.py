"""
Developer - Simulated Developer Personas.

Provides pre-defined developer personas for multi-developer E2E testing:
- Toni Schmidt (Senior Developer)
- Peter Müller (Junior Developer)
- Maria Weber (DevOps Engineer)
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Developer:
    """Represents a simulated developer."""

    name: str
    email: str
    role: str
    work_dir: Path

    @property
    def short_name(self) -> str:
        """Short name for logging (e.g., 'Toni')."""
        return self.name.split()[0]

    def get_repo_path(self) -> Path:
        """
        Get path to the developer's repository.

        Returns:
            Path to the repository (may be in work_dir or a subdirectory)
        """
        # Repository might be directly in work_dir
        if (self.work_dir / ".git").exists():
            return self.work_dir

        # Or in first subdirectory
        for subdir in self.work_dir.iterdir():
            if subdir.is_dir() and (subdir / ".git").exists():
                return subdir

        return self.work_dir

    def clean_workspace(self) -> None:
        """Delete the developer's workspace completely."""
        if self.work_dir.exists():
            shutil.rmtree(self.work_dir)
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def clone_remote(self, remote_url: str, project_name: str | None = None) -> Path:
        """
        Clone the remote repository.

        Args:
            remote_url: URL of the remote repo
            project_name: Name of the target directory (optional)

        Returns:
            Path to the cloned repository
        """
        self.clean_workspace()

        target = self.work_dir
        if project_name:
            target = self.work_dir / project_name

        subprocess.run(["git", "clone", remote_url, str(target)], check=True)

        # Set Git identity
        subprocess.run(["git", "config", "user.name", self.name], cwd=target, check=True)
        subprocess.run(["git", "config", "user.email", self.email], cwd=target, check=True)

        return target

    def init_local_repo(self, project_name: str | None = None) -> Path:
        """
        Initialize a new local repository.

        Args:
            project_name: Name of the project directory (optional)

        Returns:
            Path to the initialized repository
        """
        self.clean_workspace()

        target = self.work_dir
        if project_name:
            target = self.work_dir / project_name
            target.mkdir(parents=True, exist_ok=True)

        subprocess.run(["git", "init", "-b", "main"], cwd=target, check=True)
        subprocess.run(["git", "config", "user.name", self.name], cwd=target, check=True)
        subprocess.run(["git", "config", "user.email", self.email], cwd=target, check=True)

        return target

    def log_step(self, message: str) -> None:
        """
        Log a step in the test execution.

        Args:
            message: Step description to log
        """
        print(f"[{self.short_name}] {message}")

    def execute_console_command(self, console_widget, command: str) -> None:
        """
        Execute a command in the console widget.

        Args:
            console_widget: ConsoleWidget instance
            command: Command to execute
        """
        console_widget._set_current_input(command)
        console_widget._execute_current_command()


# Base path for all test repositories.
# Override with the PYGITMERGE_E2E_BASE_PATH environment variable.
BASE_PATH = Path(
    os.environ.get(
        "PYGITMERGE_E2E_BASE_PATH",
        str(Path(tempfile.gettempdir()) / "pygitmerge-e2e-repos"),
    )
)

# Screenshot storage path
SCREENSHOTS_PATH = BASE_PATH / "_screenshots"

# Remote repository URL used by remote-interaction E2E tests.
# Override with the PYGITMERGE_E2E_REMOTE_URL environment variable.
REMOTE_URL = os.environ.get("PYGITMERGE_E2E_REMOTE_URL", "")


# Pre-defined developers
DEVELOPERS = {
    "toni": Developer(
        name="Toni Schmidt",
        email="toni.schmidt@example.com",
        role="Senior Developer",
        work_dir=BASE_PATH / "Dev1Toni",
    ),
    "peter": Developer(
        name="Peter Müller",
        email="peter.mueller@example.com",
        role="Junior Developer",
        work_dir=BASE_PATH / "Dev2Peter",
    ),
    "maria": Developer(
        name="Maria Weber",
        email="maria.weber@example.com",
        role="DevOps Engineer",
        work_dir=BASE_PATH / "Dev3Maria",
    ),
}


def get_developer(name: str) -> Developer:
    """
    Get a developer by name.

    Args:
        name: Developer name (toni, peter, maria)

    Returns:
        Developer instance

    Raises:
        KeyError: If developer not found
    """
    return DEVELOPERS[name.lower()]
