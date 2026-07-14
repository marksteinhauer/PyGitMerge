# PyGitMerge Makefile
# ===================
#
# Common development tasks for the PyGitMerge project.
#
# Usage:
#   make help          - Show available targets
#   make install-dev   - Install development dependencies
#   make test          - Run tests
#   make lint          - Run linters

.PHONY: help install install-dev test test-fast lint lint-fix format translations clean build

# Default target
help:
	@echo "PyGitMerge Development Tasks"
	@echo "============================"
	@echo ""
	@echo "Setup:"
	@echo "  make install       Install production dependencies"
	@echo "  make install-dev   Install development + dev tooling"
	@echo ""
	@echo "Development:"
	@echo "  make test          Run all tests"
	@echo "  make test-fast     Run tests, stop at first failure"
	@echo "  make lint          Run ruff linter"
	@echo "  make lint-fix      Auto-fix lint issues with ruff"
	@echo "  make format        Format code with black + isort + ruff"
	@echo "  make translations  Compile Qt .ts translations to .qm"
	@echo ""
	@echo "Packaging:"
	@echo "  make clean         Clean build artifacts"
	@echo "  make build         Build a wheel/sdist"

# =============================================================================
# Setup
# =============================================================================

install:
	pip install -e .

install-dev:
	pip install -e ".[dev,keyring]"

# =============================================================================
# Development
# =============================================================================

test:
	pytest tests/ -v

test-fast:
	pytest tests/ -v -x --tb=short

lint:
	ruff check pygitmerge/

lint-fix:
	ruff check pygitmerge/ --fix

format:
	black pygitmerge/ tests/
	isort pygitmerge/ tests/
	ruff check pygitmerge/ --fix

# Compile translation sources (.ts) into runtime catalogs (.qm)
translations:
	@for f in pygitmerge/translations/*.ts; do \
		lrelease "$$f" || lrelease-qt6 "$$f"; \
	done

# =============================================================================
# Packaging
# =============================================================================

clean:
	rm -rf build/ dist/ *.egg-info/ .pytest_cache/ .mypy_cache/ htmlcov/ .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

build:
	python -m build
