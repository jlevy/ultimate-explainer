"""Public sorting API."""


def sort_records(records, key):
    """Return records ordered by the value under `key`."""
    return sorted(records, key=lambda r: r[key])
