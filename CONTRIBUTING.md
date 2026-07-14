# Contributing to PyGitMerge

Thanks for your interest in contributing! PyGitMerge is a desktop Git client whose
signature feature is a first-class 3-way merge editor. This guide covers how to get
set up and the conventions we follow.

By participating, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).

## Getting Started

**Prerequisites:** Python 3.10+, Git, and `libgit2` (for `pygit2`).

```bash
git clone https://github.com/andreasfreyer/PyGitMerge.git
cd PyGitMerge
python -m venv .venv
source .venv/bin/activate         # Linux/macOS  (Windows: .venv\Scripts\activate)
pip install -e ".[dev,keyring]"
pre-commit install                # optional but recommended
pytest tests/unit tests/core -v   # verify your setup
```

## Development Workflow

1. Create a feature branch from `main`.
2. Make your change, **with tests** (TDD is encouraged).
3. Run the linter and the tests locally.
4. Commit using [Conventional Commits](#commit-messages).
5. Open a pull request against `main` with a clear description.

```bash
make test        # run the suite
make lint        # ruff
make format      # black + isort + ruff
```

## Code Style

- **Type hints** on all public functions and methods.
- **Google-style docstrings** on public APIs.
- **Line length 100**, enforced by `ruff` and `black`.
- Prefer existing data models (`pygitmerge/models`) and custom exceptions
  (`pygitmerge/core/exceptions.py`) over ad-hoc structures.

### Architecture rules (see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md))

- `GitWrapper` and `MainWindow` are **facades** — new logic belongs in the
  relevant Manager (`pygitmerge/core/git/`) or Controller (`pygitmerge/ui/controllers/`),
  not in the facade.
- Keep classes focused; extract when they grow large.
- Avoid long `if/elif` chains over types — prefer a Strategy or Registry pattern.

## Testing

| Category      | Location             | Purpose                       |
|---------------|----------------------|-------------------------------|
| Core          | `tests/core/`        | Git operations, business logic |
| UI            | `tests/ui/`          | Widget behavior, dialogs       |
| Utils         | `tests/utils/`       | Utility functions              |
| Integration   | `tests/integration/` | Cross-component tests          |
| E2E           | `tests/e2e/`         | End-to-end GUI workflows       |

```bash
pytest tests/core/test_git_wrapper.py            # a single file
pytest tests/ --cov=pygitmerge --cov-report=html # with coverage
QT_QPA_PLATFORM=offscreen pytest tests/ui        # headless GUI tests
```

Please keep all tests green before opening a PR. New code should come with tests.

## User-facing strings & translations

All user-visible strings must be wrapped in `self.tr(...)`. PyGitMerge ships UI
translations for **English, German, Spanish, and French**
(`pygitmerge/translations/pygitmerge_{de,es,fr}.ts`). After adding strings, compile
the catalogs:

```bash
make translations   # runs lrelease on the .ts files
```

See [docs/ADDING_NEW_LANGUAGE.md](docs/ADDING_NEW_LANGUAGE.md) to add a language.

## UI / UX conventions

- No hardcoded colors — use the Qt palette / stylesheet classes.
- Test changes against all five themes (System, Light, Warm Light, Dark, Midnight).
- See [docs/THEME_GUIDELINES.md](docs/THEME_GUIDELINES.md).

## Commit Messages

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>: <short description>

<optional body explaining what and why>
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `perf`, `chore`.

## Pull Requests

- Keep PRs focused and reasonably small.
- Describe **what** changed and **why**.
- Ensure CI (tests + lint) passes.
- Update documentation when behavior changes.

## Reporting Bugs & Requesting Features

Use the [issue templates](https://github.com/andreasfreyer/PyGitMerge/issues/new/choose).
For security issues, follow [SECURITY.md](SECURITY.md) instead of opening a public issue.

Thank you for contributing! 🎉
