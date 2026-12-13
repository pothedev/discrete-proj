def create_dsu(vertices: list[str]) -> dict:
    parent = {v: v for v in vertices}
    rank = {v: 0 for v in parent}
    return {
        "parent": parent,
        "rank": rank,
        "components": len(parent),
    }


def dsu_find(dsu: dict, x: str) -> str:
    parent = dsu["parent"]
    root = x
    while parent[root] != root:
        root = parent[root]
    while parent[x] != root:
        next_node = parent[x]
        parent[x] = root
        x = next_node
    return root


def dsu_union(dsu: dict, x: str, y: str) -> bool:
    root_x = dsu_find(dsu, x)
    root_y = dsu_find(dsu, y)
    if root_x == root_y:
        return False

    rank = dsu["rank"]
    parent = dsu["parent"]

    if rank[root_x] < rank[root_y]:
        root_x, root_y = root_y, root_x

    parent[root_y] = root_x
    if rank[root_x] == rank[root_y]:
        rank[root_x] += 1

    dsu["components"] -= 1
    return True