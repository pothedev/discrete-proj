import argparse
import sys
from pathlib import Path
from pprint import pprint

from roads.parser import load_graph, save_result
from roads.graph import working_edges, blocked_edges
from roads.isolation import analyze
from roads.kruskal import restore_roads_kruskal
from roads.prim import restore_roads_prim
from roads.visualize import draw_before_after
from roads.vulnerability import analyze_vulnerability, format_report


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
    restore_parser.add_argument("--algorithm", choices=["kruskal", "prim"], default="kruskal",
                                help="Алгоритм відновлення (за замовчуванням kruskal)")

    vis_parser = subparsers.add_parser("visualize", help="Візуалізація графа")
    vis_parser.add_argument("--nodes", required=True, help="Шлях до файлу вершин (CSV)")
    vis_parser.add_argument("--edges", required=True, help="Шлях до файлу ребер (CSV)")
    vis_parser.add_argument("--output", required=True,
                            help="Шлях до PNG (буде створено *_before.png і *_after.png)")
    vis_parser.add_argument("--algorithm", choices=["kruskal", "prim"], default="kruskal",
                            help="Алгоритм відновлення (за замовчуванням kruskal)")
    vis_parser.add_argument("--no-show", action="store_true",
                            help="Не відкривати вікна графіків після збереження")

    args = parser.parse_args()

    try:
        graph = load_graph(args.nodes, args.edges)
    except (ValueError, FileNotFoundError) as e:
        print(f"Помилка: {e}", file=sys.stderr)
        sys.exit(1)

    vertices = list(graph["nodes"])
    working = working_edges(graph)
    blocked = blocked_edges(graph)

    if args.command == "analyze":
        result = analyze(graph["nodes"], working)
        pprint(result, sort_dicts=False, width=60)
        if args.output:
            save_result(args.output, result)

    elif args.command == "restore":
        if args.algorithm == "prim":
            result = restore_roads_prim(vertices, working, blocked)
        else:
            result = restore_roads_kruskal(vertices, working, blocked)
        pprint(result, sort_dicts=False, width=60)
        if args.output:
            save_result(args.output, result)

    elif args.command == "visualize":
        if args.algorithm == "prim":
            result = restore_roads_prim(vertices, working, blocked)
        else:
            result = restore_roads_kruskal(vertices, working, blocked)

        out = Path(args.output)
        draw_before_after(out.parent, graph["nodes"], working, blocked,
                          result["restored_edges"], prefix=out.stem,
                          show=not args.no_show)

        report = analyze_vulnerability(graph["nodes"], working)
        print(format_report(report, graph["nodes"]))
        print(f"Збережено у {out.parent}")


if __name__ == "__main__":
    main()
