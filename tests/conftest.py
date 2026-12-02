"""Shared test setup."""

import sys

# Tests import the packaged records.py script; keep bytecode out of the skill bundle.
sys.dont_write_bytecode = True
