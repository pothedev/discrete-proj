import argparse
from roads.parser import load_graph, save_result
from roads.graph import working_edges, blocked_edges
from roads.kruskal import restore_roads_kruskal
from roads.prim import restore_roads_prim, prim_to_centers, compare_prim_kruskal


def _unpack(graph):
    """Дістає з графа дані у форматі, який чекають алгоритми Прима/Крускала."""
    vertices = list(graph["nodes"])
    working = working_edges(graph)
    blocked = blocked_edges(graph)
    centers = [name for name, t in graph["nodes"].items() if t == "center"]
    return vertices, working, blocked, centers


def main():
    parser = argparse.ArgumentParser(description="Аналіз та відновлення дорожньої мережі")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="Пошук населених пунктів без зв'язку")
    analyze_parser.add_argument("--nodes", required=True, help="Шлях до файлу вершин (CSV)")
    analyze_parser.add_argument("--edges", required=True, help="Шлях до файлу ребер (CSV)")
    analyze_parser.add_argument("--output", help="Файл для збереження результату")

    restore_parser = subparsers.add_parser("restore", help="Пошук доріг для відновлення")
    restore_parser.add_argument("--nodes", required=True, help="Шлях до файлу вершин (CSV)")
    restore_parser.add_argument("--edges", required=True, help="Шлях до файлу ребер (CSV)")
    restore_parser.add_argument("--output", help="Файл для збереження результату")
    restore_parser.add_argument("--algorithm", choices=["kruskal", "prim", "both"],
                                default="both", help="Алгоритм відновлення")
    restore_parser.add_argument("--centers-only", action="store_true",
                                help="Відновити мінімум доріг лише до обласних центрів (Прим)")

    vis_parser = subparsers.add_parser("visualize", help="Візуалізація графа")
    vis_parser.add_argument("--nodes", required=True, help="Шлях до файлу вершин (CSV)")
    vis_parser.add_argument("--edges", required=True, help="Шлях до файлу ребер (CSV)")
    vis_parser.add_argument("--output", required=True, help="Шлях до вихідного PNG файлу")

    args = parser.parse_args()

    graph = load_graph(args.nodes, args.edges)

    if args.command == "analyze":
        # єва:
        result = {"status": "analyze виконано", "nodes_count": len(graph["nodes"])}
        print(result)
        if args.output:
            save_result(args.output, result)

    elif args.command == "restore":
        vertices, working, blocked, centers = _unpack(graph)

        if args.centers_only:
            # діана: Прим до центрів
            res = prim_to_centers(vertices, working, blocked, centers)
            res["unreachable_vertices"] = sorted(res["unreachable_vertices"])
            result = {"prim_to_centers": res}
        else:
            result = {}
            if args.algorithm in ("kruskal", "both"):
                # мілана: Крускал
                result["kruskal"] = restore_roads_kruskal(vertices, working, blocked)
            if args.algorithm in ("prim", "both"):
                # діана: Прим
                result["prim"] = restore_roads_prim(vertices, working, blocked)
            if args.algorithm == "both":
                result["comparison"] = compare_prim_kruskal(vertices, working, blocked)

        print(result)
        if args.output:
            save_result(args.output, result)

    elif args.command == "visualize":
        # захар:
        print(f"Граф збережено у {args.output}")


if __name__ == "__main__":
    main()
