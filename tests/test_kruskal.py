import itertools
import math
import random

from roads.dsu import create_dsu, dsu_find, dsu_union
from roads.kruskal import restore_roads_kruskal, restore_roads_kruskal_from_graph


def _brute_force_min_restore(
    vertices: list[str],
    working_edges: list[tuple[str, str, float]],
    blocked_edges: list[tuple[str, str, float]],
) -> tuple[int, float]:
    """
    Exhaustively checks all subsets of blocked_edges to find:
    (minimum achievable number of components, minimum total length to achieve it).
    """
    best_components = len(set(vertices))
    best_length = math.inf

    for r in range(len(blocked_edges) + 1):
        for subset in itertools.combinations(blocked_edges, r):
            dsu = create_dsu(vertices)
            for u, v, _ in working_edges:
                if u != v and u in dsu["parent"] and v in dsu["parent"]:
                    dsu_union(dsu, u, v)
            length = 0.0
            for u, v, w in subset:
                length += w
                if u != v and u in dsu["parent"] and v in dsu["parent"]:
                    dsu_union(dsu, u, v)

            comps = dsu["components"]
            if comps < best_components or (comps == best_components and length < best_length):
                best_components = comps
                best_length = length

    return best_components, best_length


def test_dsu_basic():
    dsu = create_dsu(["A", "B", "C"])
    assert dsu_union(dsu, "A", "B") is True
    assert dsu_union(dsu, "A", "B") is False
    assert dsu_find(dsu, "A") == dsu_find(dsu, "B")
    assert dsu_find(dsu, "C") != dsu_find(dsu, "A")
    assert dsu["components"] == 2


def test_dsu_duplicate_vertices_and_path_compression():
    dsu = create_dsu(["A", "A", "B", "C", "D"])
    assert dsu["components"] == 4

    dsu_union(dsu, "A", "B")
    dsu_union(dsu, "C", "D")
    dsu_union(dsu, "B", "D")
    assert dsu["components"] == 1

    root = dsu_find(dsu, "D")
    for v in ["A", "B", "C", "D"]:
        assert dsu_find(dsu, v) == root
        assert dsu["parent"][v] == root


def test_already_connected_returns_empty():
    vertices = ["A", "B", "C"]
    working = [("A", "B", 5.0), ("B", "C", 3.0)]
    blocked = [("A", "C", 1.0)]

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["restored_edges"] == []
    assert res["total_length"] == 0.0
    assert res["is_fully_connected"] is True
    assert res["unreachable_components"] == 0
    assert res["components"] == [["A", "B", "C"]]
    assert res["message"] == ""


def test_restores_minimum_blocked_roads():
    vertices = ["A", "B", "C", "D"]
    working = [("A", "B", 2.0)]
    blocked = [("B", "C", 10.0), ("C", "D", 4.0), ("B", "D", 7.0)]

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["is_fully_connected"] is True
    assert res["total_length"] == 11.0
    assert len(res["restored_edges"]) == 2
    assert res["components"] == [["A", "B", "C", "D"]]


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
    assert res["unreachable_components"] == 0
    assert res["components"] == []
    assert res["message"] == ""


def test_single_vertex():
    res = restore_roads_kruskal(["Lviv"], [], [])
    assert res["restored_edges"] == []
    assert res["total_length"] == 0.0
    assert res["is_fully_connected"] is True
    assert res["unreachable_components"] == 0
    assert res["components"] == [["Lviv"]]


def test_multiple_working_components_with_redundant_blocked_edges():
    vertices = ["A1", "A2", "B1", "B2", "C1", "C2"]
    working = [("A1", "A2", 1.0), ("B1", "B2", 1.0), ("C1", "C2", 1.0)]
    blocked = [
        ("A1", "A2", 0.5),  # intra-component, must be ignored
        ("A1", "B1", 6.0),
        ("A2", "B2", 4.0),  # best link A-B
        ("B1", "C1", 5.0),  # best link B-C
        ("A1", "C2", 7.0),  # redundant cycle
    ]

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["is_fully_connected"] is True
    assert res["total_length"] == 9.0
    assert res["restored_edges"] == [("A2", "B2", 4.0), ("B1", "C1", 5.0)]


def test_unconnectable_graph_reports_remaining_components():
    vertices = ["A", "B", "C", "D", "E"]
    working = []
    blocked = [("A", "B", 3.0), ("C", "D", 5.0)]

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["is_fully_connected"] is False
    assert res["unreachable_components"] == 3
    assert res["total_length"] == 8.0
    assert res["components"] == [["A", "B"], ["C", "D"], ["E"]]
    assert "{A, B}" in res["message"]
    assert "{C, D}" in res["message"]
    assert "{E}" in res["message"]


def test_kruskal_matches_brute_force_small_graphs():
    rng = random.Random(42)

    for trial in range(25):
        n = rng.randint(3, 6)
        vertices = [f"V{i}" for i in range(n)]
        all_pairs = [(vertices[i], vertices[j]) for i in range(n) for j in range(i + 1, n)]
        rng.shuffle(all_pairs)

        working = []
        blocked = []
        for u, v in all_pairs[: rng.randint(0, min(len(all_pairs), 10))]:
            weight = float(rng.choice([1, 2, 2, 3, 5, 7, 10]))
            if rng.random() < 0.3:
                working.append((u, v, weight))
            else:
                blocked.append((u, v, weight))

        res = restore_roads_kruskal(vertices, working, blocked)
        bf_components, bf_length = _brute_force_min_restore(vertices, working, blocked)

        actual_components = len(res["components"])
        assert actual_components == bf_components, f"Trial {trial}: component count mismatch"
        assert math.isclose(res["total_length"], bf_length), (
            f"Trial {trial}: expected {bf_length}, got {res['total_length']}"
        )


def test_restore_from_graph_dict():
    graph = {
        "nodes": {"Львів": "center", "Стрий": "city", "Сколе": "city", "Дрогобич": "city"},
        "edges": {
            "Львів": [["Стрий", 67.0, "working"], ["Дрогобич", 85.0, "blocked"]],
            "Стрий": [
                ["Львів", 67.0, "working"],
                ["Сколе", 40.0, "blocked"],
                ["Дрогобич", 30.0, "blocked"],
            ],
            "Сколе": [["Стрий", 40.0, "blocked"]],
            "Дрогобич": [["Львів", 85.0, "blocked"], ["Стрий", 30.0, "blocked"]],
        },
    }

    res = restore_roads_kruskal_from_graph(graph)
    assert res["is_fully_connected"] is True
    assert res["total_length"] == 70.0
    assert len(res["restored_edges"]) == 2


def test_large_graph_scalability():
    n = 20_000
    vertices = [f"N{i}" for i in range(n)]
    # Even-odd pairs are already working (10,000 working components of size 2)
    working = [(vertices[i], vertices[i + 1], 1.0) for i in range(0, n, 2)]
    # Chain of cheap blocked roads connects all working components (cost 2.0 each)
    blocked = [(vertices[i + 1], vertices[i + 2], 2.0) for i in range(0, n - 2, 2)]
    # Add extra expensive chords that should never be picked
    blocked.extend((vertices[i], vertices[(i + 7) % n], 100.0) for i in range(0, n, 2))

    res = restore_roads_kruskal(vertices, working, blocked)
    assert res["is_fully_connected"] is True
    assert len(res["restored_edges"]) == (n // 2) - 1
    assert res["total_length"] == 2.0 * ((n // 2) - 1)
