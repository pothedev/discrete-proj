from roads.visualization import circle_positions, draw_graph, draw_before_after
from roads.generator import generate_graph


def is_png(path):
    """PNG-файл завжди починається з цих 8 байтів."""
    with open(path, "rb") as f:
        return f.read(8) == b"\x89PNG\r\n\x1a\n"


def test_circle_positions():
    nodes = {"A": "center", "B": "city", "C": "village", "D": "village"}
    positions = circle_positions(nodes)

    assert len(positions) == 4
    for name in positions:
        x, y = positions[name]
        # усі точки лежать на колі радіуса 1
        assert abs(x * x + y * y - 1) < 1e-9


def test_draw_graph_creates_png(tmp_path):
    nodes = {"Львів": "center", "Стрий": "city", "Сколе": "village"}
    working = [["Львів", "Стрий", 67]]
    blocked = [["Сколе", "Стрий", 40]]
    out = tmp_path / "one.png"

    draw_graph(nodes, working, blocked, [], "Тест", out)
    assert out.exists()
    assert is_png(out)


def test_draw_before_after(tmp_path):
    nodes = {"Львів": "center", "Стрий": "city", "Сколе": "village"}
    working = [["Львів", "Стрий", 67]]
    blocked = [["Сколе", "Стрий", 40]]
    restored = [["Сколе", "Стрий", 40]]

    paths = draw_before_after(tmp_path / "pics", nodes, working, blocked,
                              restored, prefix="lviv")

    assert paths[0].name == "lviv_before.png"
    assert paths[1].name == "lviv_after.png"
    for path in paths:
        assert path.exists()
        assert is_png(path)


def test_big_graph_without_labels(tmp_path):
    """На великому графі підписів немає, але малюнок все одно створюється."""
    nodes, edges = generate_graph(200, centers=3, seed=1)
    working = []
    blocked = []
    for u, v, length, status in edges:
        if status == "working":
            working.append([u, v, length])
        else:
            blocked.append([u, v, length])

    paths = draw_before_after(tmp_path, nodes, working, blocked, blocked[:5])
    assert is_png(paths[0])
    assert is_png(paths[1])


def test_single_node(tmp_path):
    out = tmp_path / "single.png"
    draw_graph({"Львів": "center"}, [], [], [], "Один пункт", out)
    assert is_png(out)
