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


def _style(text: str, code: str) -> str:
    if not sys.stdout.isatty():
        return text
    if os.name == "nt":
        os.system("")
    return f"\033[{code}m{text}\033[0m"


def _header(title: str) -> None:
    print(_style(f"\n=== {title} ===", "1;36"))


def _print_analyze(result: dict) -> None:
    _header("Аналіз зв'язності (BFS)")
    isolated = result["isolated"]
    if not isolated:
        print(_style("Усі населені пункти мають зв'язок з обласним центром.", "32"))
    else:
        print(_style(f"Ізольовані пункти ({len(isolated)}): ", "1;31") + ", ".join(isolated))
        print(_style("Компоненти ізольованих:", "33"))
        for comp in result["components"]:
            print(f"  - {', '.join(comp)}")

    if result["distances"]:
        print(_style("Відстані до найближчого центру (у дорогах):", "1;34"))
        for node, dist in result["distances"].items():
            print(f"  {node}: {dist}")


def _print_restore(result: dict, algorithm: str) -> None:
    _header(f"Відновлення доріг ({algorithm.upper()})")
    edges = result["restored_edges"]
    if not edges:
        print(_style("Відновлення не потрібне — мережа вже зв'язна.", "32"))
    else:
        print(_style(f"Дороги для відновлення ({len(edges)}):", "1;32"))
        for u, v, length in edges:
            print(f"  + {u} — {v} ({length:g})")
    print(_style(f"Сумарна довжина: {result['total_length']:g}", "1;37"))

    if result["is_fully_connected"]:
        print(_style("Статус: граф повністю зв'язний.", "32"))
    else:
        print(_style(f"Увага: {result['message']}", "33"))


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
        print(_style(f"Помилка: {e}", "1;31"), file=sys.stderr)
        sys.exit(1)

    vertices = list(graph["nodes"])
    working = working_edges(graph)
    blocked = blocked_edges(graph)

    if args.command == "analyze":
        result = analyze(graph["nodes"], working)
        _print_analyze(result)
        if args.output:
            save_result(args.output, result)
            print(_style(f"Збережено у {args.output}", "32"))

    elif args.command == "restore":
        if args.algorithm == "prim":
            result = restore_roads_prim(vertices, working, blocked)
        else:
            result = restore_roads_kruskal(vertices, working, blocked)
        _print_restore(result, args.algorithm)
        if args.output:
            save_result(args.output, result)
            print(_style(f"Збережено у {args.output}", "32"))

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

        _header("Візуалізація та аналіз вразливості")
        report = analyze_vulnerability(graph["nodes"], working)
        print(format_report(report, graph["nodes"]))
        print(_style(f"Збережено: {before_path}, {after_path}", "32"))


if __name__ == "__main__":
    main()
