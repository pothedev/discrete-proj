def create_dsu(vertices: list[str]) -> dict:
    return {
        "parent": {v: v for v in vertices},
        "rank": {v: 0 for v in vertices},
        "components": len(vertices),
    }


def dsu_find(dsu: dict, x: str) -> str:
    parent = dsu["parent"]
    if parent[x] != x:
        parent[x] = dsu_find(dsu, parent[x])
    return parent[x]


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