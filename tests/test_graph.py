from roads.graph import (
    create_graph,
    add_node,
    add_edge,
    working_edges,
    blocked_edges,
    neighbors,
)


def test_add_node():
    """
    Перевіряє функцію add_node.
    """
    g = create_graph()
    add_node(g, "Львів", "center")
    add_node(g, "Стрий", "city")
    add_node(g, "Славське", "village")

    assert g["nodes"]["Львів"] == "center"
    assert g["nodes"]["Стрий"] == "city"
    assert g["nodes"]["Славське"] == "village"
    assert g["edges"]["Львів"] == []

    try:
        add_node(g, "Львів", "city")
        assert False, "Мала вилетіти помилка ValueError (дублікат)"
    except ValueError:
        pass

    # Перевірка на неправильний тип
    try:
        add_node(g, "Дрогобич", "town")
        assert False, "Мала вилетіти помилка ValueError (неправильний тип)"
    except ValueError:
        pass


def test_add_edge():
    """
    Перевіряє функцію add_edge.
    """
    g = create_graph()
    add_node(g, "Львів", "center")
    add_node(g, "Стрий", "city")
    add_edge(g, "Львів", "Стрий", 67, "working")

    assert g["edges"]["Львів"] == [["Стрий", 67, "working"]]
    assert g["edges"]["Стрий"] == [["Львів", 67, "working"]]

    # Неіснуюча вершина
    try:
        add_edge(g, "Львів", "Київ", 500, "working")
        assert False
    except ValueError:
        pass


    try:
        add_edge(g, "Львів", "Львів", 10, "working")
        assert False
    except ValueError:
        pass

    try:
        add_edge(g, "Львів", "Стрий", 0, "working")
        assert False
    except ValueError:
        pass

    try:
        add_edge(g, "Львів", "Стрий", -5, "working")
        assert False
    except ValueError:
        pass


    try:
        add_edge(g, "Львів", "Стрий", 67, "closed")
        assert False
    except ValueError:
        pass


    try:
        add_edge(g, "Стрий", "Львів", 67, "working")
        assert False
    except ValueError:
        pass


def test_working_and_blocked_edges():
    """
    Перевіряє функції working_edges та blocked_edges.
    """
    g = create_graph()
    assert working_edges(g) == []
    assert blocked_edges(g) == []

    add_node(g, "Львів", "center")
    add_node(g, "Стрий", "city")
    add_node(g, "Сколе", "city")
    add_node(g, "Славське", "village")

    add_edge(g, "Львів", "Стрий", 67, "working")
    add_edge(g, "Стрий", "Сколе", 40, "blocked")
    add_edge(g, "Сколе", "Славське", 28, "working")

    assert working_edges(g) == [["Львів", "Стрий", 67], ["Сколе", "Славське", 28]]
    assert blocked_edges(g) == [["Сколе", "Стрий", 40]]


def test_neighbors():
    """
    Перевіряє функцію neighbors.
    """
    g = create_graph()
    add_node(g, "Львів", "center")
    add_node(g, "Стрий", "city")
    add_node(g, "Сколе", "city")

    assert neighbors(g, "Львів") == []

    add_edge(g, "Львів", "Стрий", 67, "working")
    add_edge(g, "Львів", "Сколе", 107, "blocked")

    assert neighbors(g, "Львів") == [
        ["Стрий", 67, "working"],
        ["Сколе", 107, "blocked"],
    ]

    try:
        neighbors(g, "Тернопіль")
        assert False
    except ValueError:
        pass


if __name__ == "__main__":
    test_add_node()
    test_add_edge()
    test_working_and_blocked_edges()
    test_neighbors()
    print("Усі тести пройшли")