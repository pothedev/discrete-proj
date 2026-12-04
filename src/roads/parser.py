from roads.graph import (create_graph, add_node, add_edge)


def load_graph(nodes_path, edges_path):
    """
    Робить граф із двох CSV-файлів.
    """
    g = create_graph()

    with open(nodes_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if len(lines) <= 1:
        raise ValueError("Файл вершин порожній")

    for line in lines[1:]:
        line = line.strip()
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) < 2:
            raise ValueError("Помилка в рядку вершин")
        add_node(g, parts[0].strip(), parts[1].strip())

    with open(edges_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if len(lines) <= 1:
        raise ValueError("Файл ребер порожній")

    for line in lines[1:]:
        line = line.strip()
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) < 4:
            raise ValueError("Помилка в рядку ребер")
        try:
            length = float(parts[2].strip())
        except ValueError:
            raise ValueError("Довжина має бути числом")

        add_edge(g, parts[0].strip(), parts[1].strip(), length, parts[3].strip())

    return g


def save_result(output_path, data):
    """
    Зберігає результат роботи програми у текстовий файл.
    """
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(str(data) + "\n")


if __name__ == "__main__":
    import doctest
    doctest.testmod(verbose=True)
