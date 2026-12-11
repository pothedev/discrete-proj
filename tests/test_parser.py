import os
import sys

sys.path.append("..")

from roads.parser import load_graph, save_result
from roads.graph import working_edges, blocked_edges


def test_load_graph_valid():
    """
    Перевіряє функцію load_graph на валідних даних.
    """
    nodes_file = "temp_nodes.csv"
    edges_file = "temp_edges.csv"

    with open(nodes_file, "w", encoding="utf-8") as f:
        f.write("name,type\n")
        f.write("Львів,center\n")
        f.write("Стрий,city\n")
        f.write("Сколе,city\n")
        f.write("\n")

    with open(edges_file, "w", encoding="utf-8") as f:
        f.write("u,v,length,status\n")
        f.write("Львів,Стрий,67,working\n")
        f.write("Стрий,Сколе,40,blocked\n")

    try:
        g = load_graph(nodes_file, edges_file)
        assert len(g["nodes"]) == 3
        assert g["nodes"]["Львів"] == "center"
        assert working_edges(g) == [["Львів", "Стрий", 67.0]]
        assert blocked_edges(g) == [["Сколе", "Стрий", 40.0]]
    finally:
        if os.path.exists(nodes_file):
            os.remove(nodes_file)
        if os.path.exists(edges_file):
            os.remove(edges_file)


def test_load_graph_errors():
    """
    Перевіряє функцію load_graph на обробку помилок.
    """
    nodes_file = "temp_nodes_err.csv"
    edges_file = "temp_edges_err.csv"

    try:
        with open(nodes_file, "w", encoding="utf-8") as f:
            f.write("name,type\n")
        with open(edges_file, "w", encoding="utf-8") as f:
            f.write("u,v,length,status\nЛьвів,Стрий,67,working\n")

        try:
            load_graph(nodes_file, edges_file)
            assert False, "Мала вилетіти помилка через порожній файл вершин"
        except ValueError:
            pass

        with open(nodes_file, "w", encoding="utf-8") as f:
            f.write("name,type\nЛьвів\n")

        try:
            load_graph(nodes_file, edges_file)
            assert False, "Мала вилетіти помилка через кривий рядок вершин"
        except ValueError:
            pass

        with open(nodes_file, "w", encoding="utf-8") as f:
            f.write("name,type\nЛьвів,center\nСтрий,city\n")
        with open(edges_file, "w", encoding="utf-8") as f:
            f.write("u,v,length,status\n")

        try:
            load_graph(nodes_file, edges_file)
            assert False, "Мала вилетіти помилка через порожній файл ребер"
        except ValueError:
            pass

        with open(edges_file, "w", encoding="utf-8") as f:
            f.write("u,v,length,status\nЛьвів,Стрий,67\n")

        try:
            load_graph(nodes_file, edges_file)
            assert False, "Мала вилетіти помилка через кривий рядок ребер"
        except ValueError:
            pass


        with open(edges_file, "w", encoding="utf-8") as f:
            f.write("u,v,length,status\nЛьвів,Стрий,багато,working\n")

        try:
            load_graph(nodes_file, edges_file)
            assert False, "Мала вилетіти помилка через нечислову довжину"
        except ValueError:
            pass

        try:
            load_graph("no_such_file.csv", edges_file)
            assert False
        except FileNotFoundError:
            pass

    finally:
        if os.path.exists(nodes_file):
            os.remove(nodes_file)
        if os.path.exists(edges_file):
            os.remove(edges_file)


def test_save_result():
    """
    Перевіряє функцію save_result.
    """
    out_file = "temp_output.txt"
    data = {"path": ["Львів", "Стрий"], "distance": 67.0}

    try:
        save_result(out_file, data)
        assert os.path.exists(out_file)

        with open(out_file, "r", encoding="utf-8") as f:
            content = f.read()

        assert content == str(data) + "\n"
    finally:
        if os.path.exists(out_file):
            os.remove(out_file)


if __name__ == "__main__":
    test_load_graph_valid()
    test_load_graph_errors()
    test_save_result()
    print("Всі тести для файлів пройшли успішно!")