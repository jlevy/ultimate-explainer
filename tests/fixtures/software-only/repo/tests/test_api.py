from demo_sort import sort_records


def test_sorts_by_key():
    rows = [{"k": "b"}, {"k": "a"}, {"k": "c"}]
    assert [r["k"] for r in sort_records(rows, "k")] == ["a", "b", "c"]
