# Quick Start Guide

Welcome to PyGitMerge development! This guide will get you up and running quickly.

## Current Status

**Version**: v1.0.35+ - **Production Ready** ✅

**What's implemented**:
- ✅ Full PyQt6 GUI with Main Window
- ✅ 3-Way Merge Editor with Word-Level Merge
- ✅ Complete Git Operations (pygit2 + CLI Fallback)
- ✅ Remote Operations (Push, Pull, Fetch, Clone)
- ✅ Branch Management, Commit History, Stash, Tags
- ✅ Built-in Assistant for Git Help
- ✅ Comprehensive Test Suite (1089 tests - Unit, Integration, E2E)
- ✅ Multi-platform Support (Windows, Linux, macOS)
- ✅ PyInstaller Deployment

**Latest**: See [CHANGELOG.md](../CHANGELOG.md) for recent updates

---

## Setup Development Environment

### Prerequisites

- Python 3.10 or higher
- Git installed on your system
- libgit2 (pygit2 dependency)

#### Installing libgit2

**Ubuntu/Debian**:
```bash
sudo apt-get update
sudo apt-get install libgit2-dev
```

**Fedora/RHEL**:
```bash
sudo dnf install libgit2-devel
```

**Arch Linux**:
```bash
sudo pacman -S libgit2
```

**macOS** (via Homebrew):
```bash
brew install libgit2
```

**Windows**:
libgit2 will be installed automatically with pygit2 wheel

---

### Installation Steps

1. **Clone the repository**:
   ```bash
   git clone https://github.com/andreasfreyer/PyGitMerge.git
   cd PyGitMerge
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements-dev.txt
   ```

4. **Verify installation**:
   ```bash
   python -m pytest tests/ -v
   ```

   All tests should pass! ✅

---

## Project Structure

```
PyGitMerge/
├── docs/                      # Documentation
│   ├── ARCHITECTURE.md        # System architecture & design decisions
│   └── TECHNICAL_SPEC.md      # Detailed API specifications
│
├── pygitmerge/                # Main application code
│   ├── __init__.py
│   ├── main.py                # Application entry point
│   │
│   ├── core/                  # Core business logic
│   │   ├── git_wrapper.py     # Git operations (pygit2)
│   │   └── exceptions.py      # Custom exceptions
│   │
│   ├── models/                # Data models (Pydantic)
│   │   ├── repository.py      # Repository, Branch, Commit
│   │   └── conflict.py        # Conflict, MergeState, RebaseState
│   │
│   ├── ui/                    # PyQt6 UI components (Week 2+)
│   ├── commands/              # Command pattern implementations (Week 3+)
│   └── utils/                 # Utility functions
│
├── tests/                     # Test suite
│   ├── conftest.py            # Pytest fixtures
│   └── test_git_wrapper.py    # Git wrapper tests
│
├── requirements.txt           # Production dependencies
├── requirements-dev.txt       # Development dependencies
├── pyproject.toml             # Project configuration
└── README.md                  # Project overview
```

---

## Running the Application

Currently, the application shows a status message:

```bash
python -m pygitmerge

# Or with a specific repository:
python -m pygitmerge /path/to/repo
```

**Output**:
```
PyGitMerge v0.1.0
Repository: /path/to/repo
Main window not yet implemented (Phase 1, Week 2)
Current status: Foundation and core modules complete
```

The GUI will be implemented in Week 2!

---

## Running Tests

### Run all tests:
```bash
pytest
```

### Run with coverage:
```bash
pytest --cov=pygitmerge --cov-report=html --cov-report=term
```

### Run specific test file:
```bash
pytest tests/test_git_wrapper.py -v
```

### Run specific test:
```bash
pytest tests/test_git_wrapper.py::test_create_branch -v
```

---

## Code Quality

### Format code:
```bash
black pygitmerge/ tests/
isort pygitmerge/ tests/
```

### Lint code:
```bash
flake8 pygitmerge/ tests/
pylint pygitmerge/
```

### Type checking:
```bash
mypy pygitmerge/
```

---

## Interactive Development

### Python REPL with IPython:
```bash
ipython
```

```python
from pathlib import Path
from pygitmerge.core.git_wrapper import GitWrapper

# Open a repository
wrapper = GitWrapper(Path("/path/to/your/repo"))

# Explore the API
repo_info = wrapper.get_repository_info()
print(f"Current branch: {repo_info.current_branch.name}")

# List branches
branches = wrapper.list_branches()
for branch in branches:
    print(f"  {branch.name} - {branch.commit.message_short}")

# List commits
commits = wrapper.list_commits(limit=5)
for commit in commits:
    print(f"{commit.short_sha} - {commit.message_short}")
```

---

## Documentation

### Read the Docs

1. **[ARCHITECTURE.md](docs/ARCHITECTURE.md)**
   - System design overview
   - Component architecture
   - Technology decisions (ADRs)
   - Data flow diagrams

2. **[TECHNICAL_SPEC.md](TECHNICAL_SPEC.md)**
   - Detailed API specifications
   - Implementation examples
   - Merge algorithm details
   - Configuration system

3. **[../CONTRIBUTING.md](../CONTRIBUTING.md)**
   - Development workflow and conventions
   - Testing patterns
   - Commit message format

---

## Next Steps

- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
- [../CONTRIBUTING.md](../CONTRIBUTING.md) - How to contribute
- [FEATURE_MATRIX.md](FEATURE_MATRIX.md) - Complete feature list

---

## Contributing

Currently in initial development phase. Once foundation is complete, we'll open for contributions.

**Areas where help will be welcome**:
- Testing with various repositories
- Documentation improvements
- UI/UX design feedback
- Feature suggestions

---

## Troubleshooting

### Import errors with pygit2

**Error**: `ImportError: cannot import name 'Repository' from 'pygit2'`

**Solution**: Ensure libgit2 is installed (see Prerequisites) and reinstall pygit2:
```bash
pip uninstall pygit2
pip install pygit2
```

### Tests fail with "Repository not found"

**Issue**: Test fixtures aren't creating repositories properly

**Solution**: Check that libgit2 is correctly installed and pytest fixtures are working:
```bash
pytest tests/conftest.py::test_mock_repo -v
```

### PyQt6 import errors

**Error**: `ModuleNotFoundError: No module named 'PyQt6'`

**Solution**: Reinstall PyQt6:
```bash
pip install --upgrade PyQt6
```

---

## Getting Help

- **Architecture questions**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **API details**: See [TECHNICAL_SPEC.md](TECHNICAL_SPEC.md)
- **Contributing**: See [../CONTRIBUTING.md](../CONTRIBUTING.md)

**Git-Operations debuggen?** → `pygitmerge/core/git_wrapper.py` ist die zentrale Facade.
