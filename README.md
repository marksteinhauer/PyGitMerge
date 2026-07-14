<div align="center">

<img src="assets/icon_128.png" alt="PyGitMerge" width="96" height="96">

# PyGitMerge

**A professional desktop Git client with an advanced 3-way merge editor and visual rebase.**

[![CI](https://github.com/andreasfreyer/PyGitMerge/actions/workflows/ci.yml/badge.svg)](https://github.com/andreasfreyer/PyGitMerge/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey.svg)](#installation)

</div>

---

PyGitMerge is a graphical Git client built with PyQt6. Its focus is the part of Git
that hurts the most: **merge conflicts and history rewriting**. It pairs a full-featured
repository UI with an intelligent 3-way merge editor and an interactive, drag-and-drop
rebase — with guardrails and explanations that make Git approachable for newcomers
without getting in the way of experts.

> **Note:** A hero screenshot / short demo GIF will be added here. Contributions welcome —
> see [docs/media/README.md](docs/media/README.md).

## Features

- **3-Way Merge Editor** — Left/Base/Right panels with synchronized scrolling, word-level
  diffs, block- and line-level conflict resolution, and suggestions for trivial conflicts.
- **Visual Interactive Rebase** — Reorder, squash, edit and drop commits via drag-and-drop.
- **Full Git Workflow** — Branches, staging, commits, push/pull, stash, cherry-pick, tags,
  remotes, and a commit graph view.
- **Command Explainer** — See the exact Git command behind each action, so you learn Git
  while you use it.
- **Multi-Language UI** — English, German, Spanish, and French.
- **Themeable** — Five built-in themes (System, Light, Warm Light, Dark, Midnight).
- **Cross-Platform** — Linux, Windows, and macOS.

See [docs/FEATURE_MATRIX.md](docs/FEATURE_MATRIX.md) for the full feature list.

## Installation

### Pre-built releases

Download the latest build from the [Releases](https://github.com/andreasfreyer/PyGitMerge/releases) page:

- **Windows** — `PyGitMerge-Windows.zip` (portable, embedded Python — no installation required)
- **Linux** — `.deb` (Debian/Ubuntu) or `.rpm` (Fedora/RHEL)

### From source

**Requirements:** Python 3.10+ and Git. `pygit2` needs `libgit2` (bundled with most
`pygit2` wheels; on Linux you may need the system `libgit2` package).

```bash
# Clone
git clone https://github.com/andreasfreyer/PyGitMerge.git
cd PyGitMerge

# Virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

# Install (runtime + dev tooling)
pip install -e ".[dev,keyring]"

# Run
python -m pygitmerge.main
# or: ./run.sh
```

## Usage

```bash
python -m pygitmerge.main                    # start
python -m pygitmerge.main /path/to/repo      # open a specific repository
```

New to Git? Start with the tutorials in [docs/wiki/](docs/wiki/).

## Development

```bash
make install-dev     # install with dev dependencies
make test            # run the test suite
make lint            # ruff
make format          # black + isort + ruff
```

Or directly:

```bash
pytest tests/ -v --tb=short          # all tests
pytest tests/unit tests/core -v      # fast subset
ruff check pygitmerge/               # lint
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Tech Stack

| Area      | Technology |
|-----------|------------|
| GUI       | PyQt6, QScintilla |
| Git       | pygit2 (libgit2) with a Git CLI fallback |
| Data      | Pydantic |
| Charts    | pyqtgraph |
| Testing   | pytest, pytest-qt |
| Packaging | Native `.deb` / `.rpm` / embedded-Python Windows build |

## License

PyGitMerge is licensed under the **Apache License 2.0** — see [LICENSE](LICENSE).

**Dependency licensing note:** PyGitMerge depends on **PyQt6**, which is distributed under the
**GPL v3** (or a commercial Riverbank license). While PyGitMerge's own source is Apache-2.0,
binary distributions that bundle PyQt6 (e.g. the Windows ZIP and Linux packages) are subject
to PyQt6's GPL v3 terms. If you redistribute built binaries, review Riverbank's licensing.

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md) before opening a pull request. Security issues:
see [SECURITY.md](SECURITY.md).

---

<div align="center"><em>PyGitMerge — making Git merges less painful.</em></div>
