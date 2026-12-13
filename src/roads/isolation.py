"""Пошук населених пунктів без сполучення з обласним центром."""

CENTER = "center"


def build_adjacency(vertices, edges):
    """Будує список суміжності з робочих доріг.

    vertices: назви населених пунктів.
    edges: робочі дороги (u, v, довжина).
    """
    adjacency = {v: [] for v in vertices}
    for u, v, _ in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    return adjacency


def distances_to_centers(adjacency, centers):
    """Multi-source BFS.

    Повертає {пункт: кількість доріг до найближчого центру}.
    Недосяжних пунктів у словнику немає.
    """
    distances = {center: 0 for center in centers}
    queue = list(distances)

    for current in queue:
        for neighbor in adjacency[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)

    return distances


def group_components(adjacency, isolated):
    """Групує ізольовані пункти за компонентами зв'язності."""
    visited = set()
    components = []

    for start in isolated:
        if start in visited:
            continue
        visited.add(start)
        component = [start]

        for current in component:
            for neighbor in adjacency[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    component.append(neighbor)

        components.append(sorted(component))

    return components


def analyze(vertex_types, working_edges):
    """Аналізує сполучення з обласними центрами.

    vertex_types: {назва: тип}.
    working_edges: робочі дороги (u, v, довжина).
    """
    adjacency = build_adjacency(vertex_types, working_edges)
    centers = [v for v, kind in vertex_types.items() if kind == CENTER]
    distances = distances_to_centers(adjacency, centers)
    isolated = [v for v in vertex_types if v not in distances]

    return {
        "isolated": sorted(isolated),
        "components": group_components(adjacency, isolated),
        "distances": distances,
    }
