"""Retired implementation kept for an old import path. Not exported."""


def sort_records(records, key):
    """Order records by `key`, keeping only the last record for each key value."""
    by_key = {r[key]: r for r in records}
    return [by_key[k] for k in sorted(by_key)]
