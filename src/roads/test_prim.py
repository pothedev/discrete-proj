
from roads.prim import (
    restore_roads_prim,
    prim_to_centers,
    compare_prim_kruskal
)


def test_prim_algorithm():
    vertices = ["A", "B", "C", "D"]
    working_edges = [("A", "C", 2)]
    blocked_edges = [
        ("A", "B", 5),
        ("B", "C", 3),
        ("B", "D", 4),
        ("C", "D", 6)
    ]

    result = restore_roads_prim(vertices, working_edges, blocked_edges)

    if result["total_length"] != 9:
        raise Exception("Incorrect total length")

    if len(result["restored_edges"]) != 2:
        raise Exception("Incorrect number of restored edges")

    if not result["is_fully_connected"]:
        raise Exception("Graph should be fully connected")


def test_prim_to_centers():
    vertices = ["A", "B", "C", "D"]
    working_edges = [("A", "C", 2)]
    blocked_edges = [
        ("A", "B", 5),
        ("B", "C", 3),
        ("B", "D", 4),
        ("C", "D", 6)
    ]

    result = prim_to_centers(
        vertices, working_edges, blocked_edges, ["A", "D"]
    )

    if result["total_length"] != 3:
        raise Exception("Incorrect total length")

    if result["unreachable_vertices"] != set():
        raise Exception("All vertices should be reachable")


def test_already_connected_graph():
    result = restore_roads_prim(
        ["A", "B"],
        [("A", "B", 5)],
        []
    )

    if result["restored_edges"] != []:
        raise Exception("No roads should be restored")

    if result["total_length"] != 0:
        raise Exception("Total length should be zero")

    if not result["is_fully_connected"]:
        raise Exception("Graph should be connected")


def test_empty_graph():
    result = restore_roads_prim([], [], [])

    if result["restored_edges"] != []:
        raise Exception("Restored edges should be empty")

    if result["total_length"] != 0:
        raise Exception("Total length should be zero")

    if not result["is_fully_connected"]:
        raise Exception("Empty graph should be considered connected")


def test_no_centers():
    vertices = ["A", "B", "C", "D"]

    result = prim_to_centers(
        vertices,
        [("A", "C", 2)],
        [("A", "B", 5), ("B", "C", 3)],
        []
    )

    if result["total_length"] != 0:
        raise Exception("No roads should be restored")

    if result["unreachable_vertices"] != set(vertices):
        raise Exception("All vertices should be unreachable")


def test_unreachable_vertices():
    result = prim_to_centers(
        ["A", "B", "C"],
        [],
        [("A", "B", 5)],
        ["A"]
    )

    if result["total_length"] != 5:
        raise Exception("Incorrect total length")

    if result["unreachable_vertices"] != {"C"}:
        raise Exception("Vertex C should be unreachable")


def test_zero_weight_roads():
    result = restore_roads_prim(
        ["A", "B"],
        [],
        [("A", "B", 0)]
    )

    if result["total_length"] != 0:
        raise Exception("Total length should be zero")

    if len(result["restored_edges"]) != 1:
        raise Exception("Zero-weight road should still be restored")


def test_disconnected_graph():
    result = restore_roads_prim(
        ["A", "B", "C"],
        [],
        [("A", "B", 5)]
    )

    if result["total_length"] != 5:
        raise Exception("Incorrect total length")

    if result["is_fully_connected"]:
        raise Exception("Graph should not be fully connected")

    if result["unreachable_components"] != 2:
        raise Exception("There should be two components")


def test_compare_prim_and_kruskal():
    result = compare_prim_kruskal(
        ["A", "B", "C", "D"],
        [("A", "C", 2)],
        [
            ("A", "B", 5),
            ("B", "C", 3),
            ("B", "D", 4),
            ("C", "D", 6)
        ]
    )

    if not result["results_match"]:
        raise Exception("Prim and Kruskal results should match")

    if result["prim_total"] != 7 or result["kruskal_total"] != 7:
        raise Exception("Incorrect total length")


def test_unknown_center():
    try:
        prim_to_centers(
            ["A", "B"],
            [],
            [],
            ["X"]
        )
    except ValueError:
        return

    raise Exception("ValueError should be raised for unknown center")


def run_tests():
    tests = [
        test_prim_algorithm,
        test_prim_to_centers,
        test_already_connected_graph,
        test_empty_graph,
        test_no_centers,
        test_unreachable_vertices,
        test_zero_weight_roads,
        test_disconnected_graph,
        test_compare_prim_and_kruskal,
        test_unknown_center
    ]

    for test in tests:
        test()
        print(f"{test.__name__}: PASSED")

    print(f"\nAll {len(tests)} tests passed!")


if __name__ == "__main__":
    run_tests()
