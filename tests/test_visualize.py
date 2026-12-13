import tempfile
from pathlib import Path

from roads.visualize import draw_before_after, draw_network, split_restored, spring_layout


def test_spring_layout_empty_single_and_small():
    assert spring_layout([], []) == {}
    assert spring_layout(["A"], []) == {"A": (0.0, 0.0)}

    pos = spring_layout(["A", "B", "C"], [("A", "B", 1.0), ("B", "C", 2.0)], iterations=20, seed=1)
    assert set(pos.keys()) == {"A", "B", "C"}
    assert all(len(xy) == 2 for xy in pos.values())


def test_split_restored_handles_edges_and_errors():
    blocked = [("A", "B", 5.0), ("B", "C", 3.0), ("C", "D", 4.0)]
    still_blocked, done = split_restored(blocked, [("B", "C", 3.0)])
    assert still_blocked == [("A", "B", 5.0), ("C", "D", 4.0)]
    assert done == [("B", "C", 3.0)]

    try:
        split_restored(blocked, [("X", "Y", 1.0)])
        raise AssertionError("Expected ValueError for missing edge")
    except ValueError:
        pass


def test_draw_network_and_before_after_creates_pngs():
    node_types = {"C": "center", "A": "city", "B": "village", "D": "village"}
    working = [("C", "A", 10.0)]
    blocked = [("A", "B", 5.0), ("B", "D", 3.0)]
    restored = [("A", "B", 5.0)]

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        single = draw_network(out_dir / "single.png", node_types, working, blocked)
        assert single.exists() and single.stat().st_size > 0

        before, after = draw_before_after(
            out_dir, node_types, working, blocked, restored, prefix="demo"
        )
        assert before.exists() and before.stat().st_size > 0
        assert after.exists() and after.stat().st_size > 0
