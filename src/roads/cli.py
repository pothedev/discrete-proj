import argparse
from roads.parser import load_graph, save_result
from isolation import analyze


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

    vis_parser = subparsers.add_parser("visualize", help="Візуалізація графа")
    vis_parser.add_argument("--nodes", required=True, help="Шлях до файлу вершин (CSV)")
    vis_parser.add_argument("--edges", required=True, help="Шлях до файлу ребер (CSV)")
    vis_parser.add_argument("--output", required=True, help="Шлях до вихідного PNG файлу")

    args = parser.parse_args()


    graph = load_graph(args.nodes, args.edges)

    if args.command == "analyze":
        working_edges = [(u, v, length) for u, v, length, status in graph["edges"]
                         if status == "working"]
        result = {"status": "analyze виконано", "nodes_count": len(graph["nodes"])}
        print(result)
        if args.output:
            save_result(args.output, result)

    elif args.command == "restore":
        # мілана/діана алгоритми:
        result = {"status": "restore виконано", "nodes_count": len(graph["nodes"])}
        print(result)
        if args.output:
            save_result(args.output, result)

    elif args.command == "visualize":
        #захар:
        print(f"Граф збережено у {args.output}")


if __name__ == "__main__":
    main()
