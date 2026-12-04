import heapq


def _get_vertices(graph: dict) -> set:
    vertices = set(graph)

    for neighbors in graph.values():
        for neighbor, _, _ in neighbors:
            vertices.add(neighbor)

    return vertices


def _add_edges_to_heap(graph: dict, vertex: str, heap: list) -> None:

    for neighbor, length, working in graph.get(vertex, []):
        weight = 0 if working else length

        heapq.heappush(
            heap,
            (weight, vertex, neighbor, length, working)
        )


def prim_algorithm(graph: dict) -> tuple[list, int]:
    vertices = _get_vertices(graph)

    visited = set()
    restored_roads = []
    total_weight = 0

    for start in vertices:
        if start in visited:
            continue

        visited.add(start)
        heap = []

        _add_edges_to_heap(graph, start, heap)

        while heap:
            weight, u, v, length, working = heapq.heappop(heap)

            if v in visited:
                continue

            visited.add(v)

            if not working:
                restored_roads.append((u, v, length))
                total_weight += length

            _add_edges_to_heap(graph, v, heap)

    return restored_roads, total_weight


def prim_to_centers(
    graph: dict,
    centers: list) -> tuple[list, int, set]:

    vertices = _get_vertices(graph)

    for center in centers:
        if center not in vertices:
            raise ValueError(f"Unknown center: {center}")

    visited = set(centers)
    restored_roads = []
    total_weight = 0
    heap = []

    for center in centers:
        _add_edges_to_heap(graph, center, heap)

    while heap:
        weight, u, v, length, working = heapq.heappop(heap)

        if v in visited:
            continue

        visited.add(v)

        if not working:
            restored_roads.append((u, v, length))
            total_weight += length

        _add_edges_to_heap(graph, v, heap)

    unreachable = vertices - visited

    return restored_roads, total_weight, unreachable
