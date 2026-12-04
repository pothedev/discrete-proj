from roads.dsu import create_dsu, dsu_find, dsu_union
from roads.kruskal import restore_roads_kruskal


def test_dsu_basic():
    dsu = create_dsu(["A", "B", "C"])
    assert dsu_union(dsu, "A", "B") is True
    assert dsu_union(dsu, "A", "B") is False
    assert dsu_find(dsu, "A") == dsu_find(dsu, "B")
    assert dsu_find(dsu, "C") != dsu_find(dsu, "A")


def test_already_connected_returns_empty():
    vertices = ["A", "B", "C"]
    working = [("A", "B", 5.0), ("B", "C", 3.0)]
    blocked = [("A", "C", 1.0)]

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["restored_edges"] == []
    assert res["total_length"] == 0.0
    assert res["is_fully_connected"] is True


def test_restores_minimum_blocked_roads():
    vertices = ["A", "B", "C", "D"]
    working = [("A", "B", 2.0)]
    blocked = [("B", "C", 10.0), ("C", "D", 4.0), ("B", "D", 7.0)]

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["is_fully_connected"] is True
    assert res["total_length"] == 11.0
    assert len(res["restored_edges"]) == 2


def test_equal_weights_and_self_loop():
    vertices = ["A", "B", "C"]
    working = []
    blocked = [("A", "A", 1.0), ("A", "B", 5.0), ("B", "C", 5.0), ("A", "C", 5.0)]

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["is_fully_connected"] is True
    assert res["total_length"] == 10.0
    assert len(res["restored_edges"]) == 2


def test_empty_vertices():
    res = restore_roads_kruskal([], [], [])
    assert res["restored_edges"] == []
    assert res["total_length"] == 0.0
    assert res["is_fully_connected"] is True


def test_unconnectable_graph_reports_remaining_components():
    vertices = ["A", "B", "C", "D"]
    working = []
    blocked = [("A", "B", 3.0), ("C", "D", 5.0)]

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["is_fully_connected"] is False
    assert res["unreachable_components"] == 2
    assert res["total_length"] == 8.0
    assert res["message"] != ""