from roads.prim import prim_algorithm, prim_to_centers


def test_prim_algorithm():
    graph = {
        "A": [("B", 5, False), ("C", 2, True)],
        "B": [("A", 5, False), ("C", 3, False), ("D", 4, False)],
        "C": [("A", 2, True), ("B", 3, False), ("D", 6, False)],
        "D": [("B", 4, False), ("C", 6, False)]
    }

    roads, total = prim_algorithm(graph)

    if total == 7 and len(roads) == 2:
        print("Prim algorithm test passed")
    else:
        print("Prim algorithm test failed")


def test_prim_to_centers():
    graph = {
        "A": [("B", 5, False), ("C", 2, True)],
        "B": [("A", 5, False), ("C", 3, False), ("D", 4, False)],
        "C": [("A", 2, True), ("B", 3, False), ("D", 6, False)],
        "D": [("B", 4, False), ("C", 6, False)]
    }

    roads, total, unreachable = prim_to_centers(graph, ["A", "D"])

    if total == 3 and unreachable == set():
        print("Prim to centers test passed")
    else:
        print("Prim to centers test failed")


def test_already_connected_graph():
    graph = {
        "A": [("B", 5, True)],
        "B": [("A", 5, True)]
    }

    roads, total = prim_algorithm(graph)

    if roads == [] and total == 0:
        print("Already connected graph test passed")
    else:
        print("Already connected graph test failed")


def test_empty_graph():
    roads, total = prim_algorithm({})

    if roads == [] and total == 0:
        print("Empty graph test passed")
    else:
        print("Empty graph test failed")


def test_no_centers():
    graph = {
        "A": [("B", 5, False)],
        "B": [("A", 5, False)],
        "C": []
    }

    roads, total, unreachable = prim_to_centers(graph, [])

    if roads == [] and total == 0 and unreachable == {"A", "B", "C"}:
        print("No centers test passed")
    else:
        print("No centers test failed")


def test_unreachable_vertices():
    graph = {
        "A": [("B", 5, False)],
        "B": [("A", 5, False)],
        "C": []
    }

    roads, total, unreachable = prim_to_centers(graph, ["A"])

    if total == 5 and unreachable == {"C"}:
        print("Unreachable vertices test passed")
    else:
        print("Unreachable vertices test failed")


def test_zero_weight_roads():
    graph = {
        "A": [("B", 0, False)],
        "B": [("A", 0, False)]
    }

    roads, total = prim_algorithm(graph)

    if total == 0 and len(roads) == 1:
        print("Zero weight roads test passed")
    else:
        print("Zero weight roads test failed")


test_prim_algorithm()
test_prim_to_centers()
test_already_connected_graph()
test_empty_graph()
test_no_centers()
test_unreachable_vertices()
test_zero_weight_roads()
