import heapq
import math
from itertools import count
from typing import Any

from roads.kruskal import restore_roads_kruskal


def _edge_endpoints(edge: Any) -> tuple[str, str]:
    """Get the endpoints of an edge."""
    if isinstance(edge, dict):
        return str(edge["u"]), str(edge["v"])

    return str(edge[0]), str(edge[1])


def _edge_length(edge: Any) -> float:
    """Get the length of an edge."""
    if isinstance(edge, dict):
        return float(edge["length"])

    return float(edge[2])


def _create_graph(
    vertices: list[str],
    working_edges: list[Any],
    blocked_edges: list[Any]
) -> dict:
    """Create an adjacency list."""

    graph = {}

    for vertex in vertices:
        graph[vertex] = []

    for edge in working_edges:
        u, v = _edge_endpoints(edge)

        if u in graph and v in graph and u != v:
            graph[u].append((v, edge, 0, True))
            graph[v].append((u, edge, 0, True))

    for edge in blocked_edges:
        u, v = _edge_endpoints(edge)
        length = _edge_length(edge)

        if u in graph and v in graph and u != v:
            graph[u].append((v, edge, length, False))
            graph[v].append((u, edge, length, False))

    return graph


def _add_edges(graph: dict, vertex: str, heap: list, counter) -> None:
    """Add neighboring edges to the priority queue."""

    for neighbor, edge, weight, working in graph[vertex]:
        heapq.heappush(
            heap,
            (weight, next(counter), neighbor, edge, working)
        )


def restore_roads_prim(
    vertices: list[str],
    working_edges: list[Any],
    blocked_edges: list[Any]
) -> dict[str, Any]:
    """
    Find the minimum spanning forest using Prim's algorithm.

    Working roads have weight 0.
    Blocked roads have weight equal to their length.

    Returns a dictionary with:
    - restored_edges
    - total_length
    - is_fully_connected
    - unreachable_components
    - message

    Time complexity: O((V + E) log E).
    """

    if not vertices:
        return {
            "restored_edges": [],
            "total_length": 0.0,
            "is_fully_connected": True,
            "unreachable_components": 0,
            "message": "",
        }

    graph = _create_graph(
        vertices,
        working_edges,
        blocked_edges
    )

    visited = set()
    restored_edges = []
    total_length = 0.0
    components = 0

    counter = count()

    for vertex in vertices:

        if vertex in visited:
            continue

        components += 1
        visited.add(vertex)

        heap = []
        _add_edges(graph, vertex, heap, counter)

        while heap:
            weight, _, neighbor, edge, working = heapq.heappop(heap)

            if neighbor in visited:
                continue

            visited.add(neighbor)

            if not working:
                restored_edges.append(edge)
                total_length += weight

            _add_edges(graph, neighbor, heap, counter)

    is_fully_connected = components == 1

    if is_fully_connected:
        message = ""
    else:
        message = (
            f"Graph cannot be fully connected; "
            f"{components} components remain disconnected."
        )

    return {
        "restored_edges": restored_edges,
        "total_length": total_length,
        "is_fully_connected": is_fully_connected,
        "unreachable_components": 0 if is_fully_connected else components,
        "message": message,
    }


def prim_to_centers(
    vertices: list[str],
    working_edges: list[Any],
    blocked_edges: list[Any],
    centers: list[str]
) -> dict[str, Any]:
    """
    Connect every reachable settlement to at least one regional center.

    Uses multi-source Prim's algorithm.

    Returns a dictionary with:
    - restored_edges
    - total_length
    - unreachable_vertices
    """

    graph = _create_graph(
        vertices,
        working_edges,
        blocked_edges
    )

    for center in centers:
        if center not in graph:
            raise ValueError(f"Unknown center: {center}")

    visited = set(centers)
    restored_edges = []
    total_length = 0.0

    heap = []
    counter = count()

    # Add edges from all regional centers.
    for center in centers:
        _add_edges(graph, center, heap, counter)

    while heap:
        weight, _, neighbor, edge, working = heapq.heappop(heap)

        if neighbor in visited:
            continue

        visited.add(neighbor)

        if not working:
            restored_edges.append(edge)
            total_length += weight

        _add_edges(graph, neighbor, heap, counter)

    unreachable_vertices = set(vertices) - visited

    return {
        "restored_edges": restored_edges,
        "total_length": total_length,
        "unreachable_vertices": unreachable_vertices,
    }


def compare_prim_kruskal(
    vertices: list[str],
    working_edges: list[Any],
    blocked_edges: list[Any]
) -> dict[str, Any]:
    """
    Compare Prim's and Kruskal's algorithms.

    Both algorithms should find the same minimum restoration cost.
    Totals are compared with math.isclose, because the two algorithms
    add floating-point lengths in a different order.
    """

    prim_result = restore_roads_prim(
        vertices,
        working_edges,
        blocked_edges
    )

    kruskal_result = restore_roads_kruskal(
        vertices,
        working_edges,
        blocked_edges
    )

    prim_total = prim_result["total_length"]
    kruskal_total = kruskal_result["total_length"]

    results_match = (
        math.isclose(prim_total, kruskal_total, rel_tol=1e-9, abs_tol=1e-9)
        and prim_result["is_fully_connected"]
        == kruskal_result["is_fully_connected"]
        and prim_result["unreachable_components"]
        == kruskal_result["unreachable_components"]
    )

    if results_match:
        message = "Prim and Kruskal give the same result."
    else:
        message = "Prim and Kruskal give different results."

    return {
        "prim_total": prim_total,
        "kruskal_total": kruskal_total,
        "results_match": results_match,
        "message": message,
    }
