from roads.isolation import analyze


def test_all_connected():
    result = analyze(
        {"A": "center", "B": "village", "C": "city"},
        [("A", "B", 1), ("B", "C", 2)],
    )
    assert result["isolated"] == []
    assert result["components"] == []
    assert result["distances"] == {"A": 0, "B": 1, "C": 2}


def test_isolated_component_between_villages():
    result = analyze(
        {"A": "center", "B": "village", "C": "village"},
        [("B", "C", 2)],
    )
    assert result["isolated"] == ["B", "C"]
    assert result["components"] == [["B", "C"]]
    assert result["distances"] == {"A": 0}


def test_no_centers_all_isolated():
    result = analyze({"B": "city", "C": "village"}, [("B", "C", 3)])
    assert result["isolated"] == ["B", "C"]
    assert result["components"] == [["B", "C"]]
    assert result["distances"] == {}


def test_multiple_centers_shortest_distance():
    result = analyze(
        {"A": "center", "B": "village", "C": "center", "D": "village"},
        [("A", "B", 1), ("B", "C", 1), ("C", "D", 4)],
    )
    assert result["isolated"] == []
    assert result["distances"]["B"] == 1
    assert result["distances"]["D"] == 1


def test_all_blocked():
    result = analyze({"A": "center", "B": "village", "C": "city"}, [])
    assert result["isolated"] == ["B", "C"]
    assert result["components"] == [["B"], ["C"]]
    assert result["distances"] == {"A": 0}


def test_empty_graph():
    result = analyze({}, [])
    assert result["isolated"] == []
    assert result["components"] == []
    assert result["distances"] == {}


def test_large_graph_100k():
    n = 100_000
    vertex_types = {f"V{i}": ("center" if i == 0 else "village") for i in range(n)}
    # Chain 0..99_997 connected to center V0; V99_998 and V99_999 form an isolated pair.
    working = [(f"V{i}", f"V{i + 1}", 1.0) for i in range(n - 3)]
    working.append((f"V{n - 2}", f"V{n - 1}", 1.0))

    result = analyze(vertex_types, working)
    assert result["isolated"] == [f"V{n - 2}", f"V{n - 1}"]
    assert result["components"] == [[f"V{n - 2}", f"V{n - 1}"]]
    assert result["distances"]["V0"] == 0
    assert result["distances"][f"V{n - 3}"] == n - 3


if __name__ == "__main__":
    test_all_connected()
    test_isolated_component_between_villages()
    test_no_centers_all_isolated()
    test_multiple_centers_shortest_distance()
    test_all_blocked()
    test_empty_graph()
    test_large_graph_100k()
    print("Усі тести пройдено")
