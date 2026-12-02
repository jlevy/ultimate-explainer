# Source Map: demo-sort at fixture-0001

| Qualified name | Path | Role |
| --- | --- | --- |
| `demo_sort.sort_records` | `repo/src/demo_sort/__init__.py#L1` | Public entry point; re-exports `demo_sort.api.sort_records` |
| `demo_sort.api.sort_records` | `repo/src/demo_sort/api.py#L4-L6` | Implementation the entry point calls |
| `demo_sort.legacy.sort_records` | `repo/src/demo_sort/legacy.py#L4-L7` | Same name, not exported; drops records with duplicate keys |
| `test_sorts_by_key` | `repo/tests/test_api.py#L4-L6` | Only project test; distinct keys |
| Guide, Ordering | `repo/docs/guide.md#L3-L6` | Intended behavior; out of date |

Trace for `runs/sort-ties.py`: `demo_sort.sort_records` → `demo_sort.api.sort_records` →
`sorted(records, key=...)`, which is stable. Observed output: `[4, 2, 1, 3]`.
