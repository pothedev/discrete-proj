from roads.generator import generate_graph, save_csv
from roads.parser import load_graph
from roads.graph import working_edges, blocked_edges


def count_components(nodes, edges):
    """Рахує компоненти зв'язності простим BFS (для перевірки)."""
    adjacency = {}
    for name in nodes:
        adjacency[name] = []
    for edge in edges:
        adjacency[edge[0]].append(edge[1])
        adjacency[edge[1]].append(edge[0])

    visited = set()
    components = 0
    for start in nodes:
        if start in visited:
            continue
        components += 1
        visited.add(start)
        queue = [start]
        i = 0
        while i < len(queue):
            current = queue[i]
            i += 1
            for neighbor in adjacency[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
    return components


def test_sizes_and_types():
    nodes, edges = generate_graph(50, centers=3, extra_roads=20, seed=1)

    assert len(nodes) == 50
    assert len(edges) == 49 + 20  # дерево + додаткові

    centers = [name for name in nodes if nodes[name] == "center"]
    assert len(centers) == 3
    for name in nodes:
        assert nodes[name] in ["center", "city", "village"]


def test_edges_are_valid():
    nodes, edges = generate_graph(40, centers=2, extra_roads=60, seed=2)
    seen = set()
    for u, v, length, status in edges:
        assert u in nodes and v in nodes
        assert u != v
        assert length > 0
        assert status in ["working", "blocked"]
        assert (u, v) not in seen and (v, u) not in seen
        seen.add((u, v))


def test_full_graph_is_connected():
    """Якщо врахувати всі дороги, граф має бути зв'язним."""
    nodes, edges = generate_graph(100, centers=2, seed=3)
    assert count_components(nodes, edges) == 1


def test_same_seed_same_graph():
    first = generate_graph(30, centers=1, seed=42)
    second = generate_graph(30, centers=1, seed=42)
    assert first == second


def test_blocked_share_extremes():
    nodes, edges = generate_graph(20, seed=5, blocked_share=0)
    for edge in edges:
        assert edge[3] == "working"

    nodes, edges = generate_graph(20, seed=5, blocked_share=1)
    for edge in edges:
        assert edge[3] == "blocked"


def test_small_graphs():
    nodes, edges = generate_graph(1, centers=1)
    assert len(nodes) == 1
    assert edges == []

    # для 3 пунктів максимум 3 дороги, навіть якщо просимо більше
    nodes, edges = generate_graph(3, centers=1, extra_roads=100, seed=7)
    assert len(edges) == 3


def test_bad_arguments():
    bad_calls = [
        {"count": 0},
        {"count": 5, "centers": 6},
        {"count": 5, "centers": -1},
        {"count": 5, "blocked_share": 1.5},
    ]
    for kwargs in bad_calls:
        try:
            generate_graph(**kwargs)
            assert False, "Мала бути помилка ValueError"
        except ValueError:
            pass


def test_csv_is_readable_by_parser(tmp_path):
    """Згенеровані файли має читати парсер Учасника 1."""
    nodes, edges = generate_graph(60, centers=2, seed=9)
    nodes_file = tmp_path / "nodes.csv"
    edges_file = tmp_path / "edges.csv"
    save_csv(nodes, edges, nodes_file, edges_file)

    g = load_graph(nodes_file, edges_file)
    assert g["nodes"] == nodes
    assert len(working_edges(g)) + len(blocked_edges(g)) == len(edges)
