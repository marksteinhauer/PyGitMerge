"""Git Aliases Support für die Console."""

import subprocess

from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs


class GitAliases:
    """Load and resolve git aliases from ~/.gitconfig."""

    def __init__(self):
        self._aliases: dict[str, str] = {}
        self._load()

    def _load(self):
        """Load aliases from git config."""
        try:
            result = subprocess.run(
                ["git", "config", "--get-regexp", "^alias\\."],
                capture_output=True,
                text=True,
                timeout=2,
                **get_subprocess_kwargs(),
            )

            for line in result.stdout.strip().split("\n"):
                if line:
                    # Format: "alias.co checkout"
                    match = line.split(" ", 1)
                    if len(match) == 2:
                        alias = match[0].replace("alias.", "")
                        command = match[1]
                        self._aliases[alias] = command
        except Exception:
            pass

    def resolve(self, command: str) -> str:
        """Resolve alias to full command."""
        parts = command.strip().split()
        if not parts:
            return command

        # "git co" → "git checkout"
        if parts[0] == "git" and len(parts) > 1:
            if parts[1] in self._aliases:
                parts[1] = self._aliases[parts[1]]
                return " ".join(parts)

        # "co" → "checkout"
        if parts[0] in self._aliases:
            parts[0] = self._aliases[parts[0]]
            return " ".join(parts)

        return command

    def get_all(self) -> dict[str, str]:
        """Get all aliases."""
        return dict(self._aliases)
