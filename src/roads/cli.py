import argparse
import os
import sys
from pathlib import Path

from roads.parser import load_graph, save_result
from roads.graph import working_edges, blocked_edges
from roads.isolation import analyze
from roads.kruskal import restore_roads_kruskal
from roads.prim import restore_roads_prim
from roads.visualize import draw_before_after
from roads.vulnerability import analyze_vulnerability, format_report


def style(text: str, code: str) -> str:
    if not sys.stdout.isatty():
        return text
    if os.name == "nt":
        os.system("")
    return f"\033[{code}m{text}\033[0m"


def header(title: str) -> None:
    print(style(f"\n=== {title} ===", "1;36"))


def print_analyze(result: dict) -> None:
    header("Аналіз зв'язності (BFS)")
    isolated = result["isolated"]
    if not isolated:
        print(style("Усі населені пункти мають зв'язок з обласним центром.", "32"))
    else:
        print(style(f"Ізольовані пункти ({len(isolated)}): ", "1;31") + ", ".join(isolated))
        print(style("Компоненти ізольованих:", "33"))
        for comp in result["components"]:
            print(f"  - {', '.join(comp)}")

    if result["distances"]:
        print(style("Відстані до найближчого центру (у дорогах):", "1;34"))
        for node, dist in result["distances"].items():
            print(f"  {node}: {dist}")


def print_restore(result: dict, algorithm: str) -> None:
    header(f"Відновлення доріг ({algorithm.upper()})")
    edges = result["restored_edges"]
    if not edges:
        print(style("Відновлення не потрібне — мережа вже зв'язна.", "32"))
    else:
        print(style(f"Дороги для відновлення ({len(edges)}):", "1;32"))
        for u, v, length in edges:
            print(f"  + {u} — {v} ({length:g})")
    print(style(f"Сумарна довжина: {result['total_length']:g}", "1;37"))

    if result["is_fully_connected"]:
        print(style("Статус: граф повністю зв'язний.", "32"))
    else:
        print(style(f"Увага: {result['message']}", "33"))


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

    map_parser = subparsers.add_parser("map", help="Інтерактивна карта на PyQt6 + Mapbox")
    map_parser.add_argument("--nodes", required=True, help="Шлях до файлу вершин (CSV)")
    map_parser.add_argument("--edges", required=True, help="Шлях до файлу ребер (CSV)")
    map_parser.add_argument("--algorithm", choices=["kruskal", "prim"], default="kruskal",
                            help="Алгоритм відновлення (за замовчуванням kruskal)")
    map_parser.add_argument("--token", help="Mapbox access token (або MAPBOX_TOKEN у .env)")

    args = parser.parse_args()

    try:
        graph = load_graph(args.nodes, args.edges)
    except (ValueError, FileNotFoundError) as e:
        print(style(f"Помилка: {e}", "1;31"), file=sys.stderr)
        sys.exit(1)

    vertices = list(graph["nodes"])
    working = working_edges(graph)
    blocked = blocked_edges(graph)

    if args.command == "analyze":
        result = analyze(graph["nodes"], working)
        print_analyze(result)
        if args.output:
            save_result(args.output, result)
            print(style(f"Збережено у {args.output}", "32"))

    elif args.command == "restore":
        if args.algorithm == "prim":
            result = restore_roads_prim(vertices, working, blocked)
        else:
            result = restore_roads_kruskal(vertices, working, blocked)
        print_restore(result, args.algorithm)
        if args.output:
            save_result(args.output, result)
            print(style(f"Збережено у {args.output}", "32"))

    elif args.command == "visualize":
        if args.algorithm == "prim":
            result = restore_roads_prim(vertices, working, blocked)
        else:
            result = restore_roads_kruskal(vertices, working, blocked)

        out = Path(args.output)
        before_path, after_path = draw_before_after(
            out.parent, graph["nodes"], working, blocked,
            result["restored_edges"], prefix=out.stem,
            show=not args.no_show,
        )

        header("Візуалізація та аналіз вразливості")
        report = analyze_vulnerability(graph["nodes"], working)
        print(format_report(report, graph["nodes"]))
        print(style(f"Збережено: {before_path}, {after_path}", "32"))

    elif args.command == "map":
        from roads.map_view import launch_map_window, load_node_coords

        if args.algorithm == "prim":
            result = restore_roads_prim(vertices, working, blocked)
        else:
            result = restore_roads_kruskal(vertices, working, blocked)

        print_restore(result, args.algorithm)
        launch_map_window(
            graph["nodes"], working, blocked, result["restored_edges"],
            token=args.token, algorithm=args.algorithm,
            coords=load_node_coords(args.nodes),
        )


if __name__ == "__main__":
    main()
