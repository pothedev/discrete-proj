from typing import Any
from roads.dsu import create_dsu, dsu_union


def _edge_endpoints(edge: Any) -> tuple[str, str]:
    if isinstance(edge, dict):
        return str(edge["u"]), str(edge["v"])
    return str(edge[0]), str(edge[1])


def _edge_length(edge: Any) -> float:
    if isinstance(edge, dict):
        return float(edge["length"])
    return float(edge[2])


def restore_roads_kruskal(
    vertices: list[str],
    working_edges: list[Any],
    blocked_edges: list[Any],
) -> dict[str, Any]:
    """
    Restores connectivity using Kruskal's algorithm over blocked roads.
    Working roads are merged first with cost 0.

    Returns a dict containing:
    - "restored_edges": list of selected blocked edges (same format as input)
    - "total_length": sum of lengths of restored edges
    - "is_fully_connected": bool
    - "unreachable_components": int
    - "message": str

    Time complexity: O(E log E).
    """
    if not vertices:
        return {
            "restored_edges": [],
            "total_length": 0.0,
            "is_fully_connected": True,
            "unreachable_components": 0,
            "message": "",
        }

    dsu = create_dsu(vertices)

    for edge in working_edges:
        u, v = _edge_endpoints(edge)
        if u != v and u in dsu["parent"] and v in dsu["parent"]:
            dsu_union(dsu, u, v)

    sorted_blocked = sorted(blocked_edges, key=_edge_length)

    restored_edges: list[Any] = []
    total_length = 0.0

    for edge in sorted_blocked:
        if dsu["components"] <= 1:
            break
        u, v = _edge_endpoints(edge)
        if u != v and u in dsu["parent"] and v in dsu["parent"] and dsu_union(dsu, u, v):
            restored_edges.append(edge)
            total_length += _edge_length(edge)

    is_fully_connected = dsu["components"] <= 1
    unreachable_components = 0 if is_fully_connected else dsu["components"]
    message = (
        ""
        if is_fully_connected
        else f"Graph cannot be fully connected; {unreachable_components} components remain disconnected."
    )

    return {
        "restored_edges": restored_edges,
        "total_length": total_length,
        "is_fully_connected": is_fully_connected,
        "unreachable_components": unreachable_components,
        "message": message,
    }
