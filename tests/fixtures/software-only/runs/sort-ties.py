"""Representative input for the ties claim. Run with PYTHONPATH=repo/src."""

from demo_sort import sort_records

rows = [
    {"k": "b", "id": 1},
    {"k": "a", "id": 2},
    {"k": "b", "id": 3},
    {"k": "B", "id": 4},
]
print([r["id"] for r in sort_records(rows, "k")])
