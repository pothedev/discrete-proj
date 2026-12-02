"""
Граф дорожньої мережі
"""
def create_graph():
    """
    Створює порожній граф дорожньої мережі.

    >>> create_graph()
    {'nodes': {}, 'edges': {}}
    """
    return {
        "nodes": {},
        "edges": {}
    }


def add_node(g, name, node_type):
    """
    Додає населений пункт до графа.

    >>> g = create_graph()
    >>> add_node(g, "Львів", "center")
    >>> g["nodes"]["Львів"]
    'center'
    >>> add_node(g, "Львів", "center")
    Traceback (most recent call last):
        ...
    ValueError: Така вершина вже є
    >>> add_node(g, "Стрий", "town")
    Traceback (most recent call last):
        ...
    ValueError: Неправильний тип вершини
    """
    if node_type != "village" and node_type != "city" and node_type != "center":
        raise ValueError("Неправильний тип вершини")
    if name in g["nodes"]:
        raise ValueError("Така вершина вже є")

    g["nodes"][name] = node_type
    g["edges"][name] = []


def add_edge(g, u, v, length, status="working"):
    """
    Додає двосторонню дорогу між двома вершинами.

    >>> g = create_graph()
    >>> add_node(g, "Львів", "center")
    >>> add_node(g, "Стрий", "city")
    >>> add_edge(g, "Львів", "Стрий", 67, "working")
    >>> neighbors(g, "Львів")
    [['Стрий', 67, 'working']]
    >>> add_edge(g, "Львів", "Київ", 500, "working")
    Traceback (most recent call last):
        ...
    ValueError: Такої вершини не існує
    >>> add_edge(g, "Львів", "Львів", 10, "working")
    Traceback (most recent call last):
        ...
    ValueError: Не можна з'єднати вершину саму з собою
    """
    if u not in g["nodes"] or v not in g["nodes"]:
        raise ValueError("Такої вершини не існує")
    if u == v:
        raise ValueError("Не можна з'єднати вершину саму з собою")
    if length <= 0:
        raise ValueError("Довжина має бути більша за нуль")
    if status != "working" and status != "blocked":
        raise ValueError("Неправильний статус дороги")

    for edge in g["edges"][u]:
        if edge[0] == v:
            raise ValueError("Така дорога вже є")

    g["edges"][u].append([v, length, status])
    g["edges"][v].append([u, length, status])


def working_edges(g):
    """
    Повертає список усіх відкритих (working) доріг без дублювання.

    >>> g = create_graph()
    >>> add_node(g, "Львів", "center")
    >>> add_node(g, "Стрий", "city")
    >>> add_node(g, "Сколе", "city")
    >>> add_edge(g, "Львів", "Стрий", 67, "working")
    >>> add_edge(g, "Стрий", "Сколе", 40, "blocked")
    >>> working_edges(g)
    [['Львів', 'Стрий', 67]]
    """
    res = []
    for u in g["edges"]:
        for edge in g["edges"][u]:
            if edge[2] == "working" and u < edge[0]:
                res.append([u, edge[0], edge[1]])
    return res


def blocked_edges(g):
    """
    Повертає список усіх заблокованих (blocked) доріг без дублювання.

    >>> g = create_graph()
    >>> add_node(g, "Стрий", "city")
    >>> add_node(g, "Сколе", "city")
    >>> add_edge(g, "Стрий", "Сколе", 40, "blocked")
    >>> blocked_edges(g)
    [['Сколе', 'Стрий', 40]]
    """
    res = []
    for u in g["edges"]:
        for edge in g["edges"][u]:
            if edge[2] == "blocked" and u < edge[0]:
                res.append([u, edge[0], edge[1]])
    return res


def neighbors(g, v):
    """
    Повертає список сусідів вершини v.

    >>> g = create_graph()
    >>> add_node(g, "Львів", "center")
    >>> neighbors(g, "Львів")
    []
    >>> neighbors(g, "Київ")
    Traceback (most recent call last):
        ...
    ValueError: Такої вершини не існує
    """
    if v not in g["edges"]:
        raise ValueError("Такої вершини не існує")
    return g["edges"][v]


if __name__ == "__main__":
    import doctest
    doctest.testmod(verbose=True)
