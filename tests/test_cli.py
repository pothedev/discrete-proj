import os
import sys

sys.path.append("..")

from roads.cli import main


def test_cli_analyze_and_restore():
    """
    Перевіряє команди analyze та restore через CLI із записом у файл.
    """
    nodes_file = "temp_cli_nodes.csv"
    edges_file = "temp_cli_edges.csv"
    out_file = "temp_cli_out.txt"

    with open(nodes_file, "w", encoding="utf-8") as f:
        f.write("name,type\n")
        f.write("Львів,center\n")
        f.write("Стрий,city\n")

    with open(edges_file, "w", encoding="utf-8") as f:
        f.write("u,v,length,status\n")
        f.write("Львів,Стрий,67,working\n")

    old_argv = sys.argv

    try:
        sys.argv = [
            "cli.py",
            "analyze",
            "--nodes", nodes_file,
            "--edges", edges_file,
            "--output", out_file,
        ]
        main()
        assert os.path.exists(out_file)

        os.remove(out_file)

        sys.argv = [
            "cli.py",
            "restore",
            "--nodes", nodes_file,
            "--edges", edges_file,
            "--output", out_file,
        ]
        main()
        assert os.path.exists(out_file)

        sys.argv = [
            "cli.py",
            "visualize",
            "--nodes", nodes_file,
            "--edges", edges_file,
            "--output", "temp_graph.png",
            "--no-show",
        ]
        main()
        assert os.path.exists("temp_graph_before.png")
        assert os.path.exists("temp_graph_after.png")

    finally:
        sys.argv = old_argv
        for path in [
            nodes_file,
            edges_file,
            out_file,
            "temp_graph.png",
            "temp_graph_before.png",
            "temp_graph_after.png",
        ]:
            if os.path.exists(path):
                os.remove(path)


def test_cli_invalid_args():
    """
    Перевіряє, що CLI падає з SystemExit, якщо не передали обов'язкові прапорці.
    """
    old_argv = sys.argv

    try:
        sys.argv = ["cli.py", "analyze"]
        try:
            main()
            assert False, "CLI мав впасти з помилкою"
        except SystemExit:
            pass
    finally:
        sys.argv = old_argv


if __name__ == "__main__":
    test_cli_analyze_and_restore()
    test_cli_invalid_args()
    print("Всі тести для CLI пройшли")