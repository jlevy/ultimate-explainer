# Maintainer workflows. GitHub Actions call uv directly with the same settings.
#
#   make install      # one-time: uv sync + git hooks
#   make              # default: install + format + lint + check + test
#   make format       # auto-format Markdown with flowmark-rs (pinned)
#   make lint         # auto-fix Python lint and spelling, then type-check
#   make lint-check   # CI-mode: read-only lint, spelling, types, and Markdown format
#   make check        # package checks on the installable skill bundle
#   make parity       # compare the bundle with the pinned reviewed skill copy
#   make test         # run tests

.DEFAULT_GOAL := default
SHELL := /bin/bash

# Use only the checked-in uv configuration so personal settings cannot leak into uv.lock.
UV_CONFIG_FILE := $(CURDIR)/uv.toml
export UV_CONFIG_FILE
UV_EXCLUDE_NEWER ?= 14 days
export UV_EXCLUDE_NEWER

# flowmark-rs is first-party (github.com/jlevy/flowmark); pinned exactly.
FLOWMARK_VERSION := 0.4.0
FLOWMARK := uvx flowmark-rs@$(FLOWMARK_VERSION)

.PHONY: default install hooks-install format format-check lint lint-check check parity test clean

default: install format lint check test

install:
	uv sync --locked --all-groups

hooks-install: install
	uv run --no-sync lefthook install

# Pass `.` as the sole target so flowmark honors .flowmarkignore and .gitignore.
format:
	$(FLOWMARK) --auto .

format-check:
	$(FLOWMARK) --auto --check .

lint:
	uv run --no-sync python devtools/lint.py

lint-check: format-check
	uv run --no-sync python devtools/lint.py --check

check:
	python3 tests/check_bundle.py

parity:
	uv run --no-sync python tests/tools/reviewed_copy.py --fetch

test:
	uv run --no-sync pytest

clean:
	-rm -rf .pytest_cache/ .ruff_cache/ .venv/ out/
	-find . -type d -name "__pycache__" -exec rm -rf {} +
