"""
Генератор випадкових дорожніх мереж для тестів (Учасник 5).

Створює CSV-файли у тому ж форматі, який читає parser.load_graph:
nodes.csv:  name,type
edges.csv:  node1,node2,length,status

Запуск:
python -m roads.generator --count 50 --centers 2 --nodes-out data/n.csv --edges-out data/e.csv
"""
import argparse
import random


def add_road(edges, used, u, v, rng, blocked_share):
    """
    Додає дорогу між u і v з випадковою довжиною від 1 до 100.
    З імовірністю blocked_share дорога заблокована.
    Запам'ятовує пару в обидва боки у множині used, щоб не було дублів.
    """
    status = "blocked" if rng.random() < blocked_share else "working"
    edges.append([u, v, rng.randint(1, 100), status])
    used.add((u, v))
    used.add((v, u))


def generate_graph(count, centers=1, extra_roads=None, blocked_share=0.3, seed=None):
    """
    Генерує випадковий граф.

    count         - кількість пунктів (>= 1)
    centers       - скільки з них обласні центри
    extra_roads   - скільки додати доріг понад кістяк (за замовчуванням count // 2)
    blocked_share - частка заблокованих доріг (від 0 до 1)
    seed          - зерно, щоб результат повторювався

    Повертає (nodes, edges):
    nodes = {назва: тип}
    edges = [[u, v, довжина, статус], ...]

    Якщо врахувати всі дороги (і робочі, і заблоковані), граф завжди зв'язний,
    бо спочатку будуємо випадкове дерево: кожен новий пункт з'єднуємо
    з одним із попередніх. Потім додаємо випадкові дороги без дублів і петель.
    """
    if count < 1:
        raise ValueError("Кількість пунктів має бути хоча б 1")
    if centers < 0 or centers > count:
        raise ValueError("Неправильна кількість центрів")
    if blocked_share < 0 or blocked_share > 1:
        raise ValueError("blocked_share має бути від 0 до 1")
    if extra_roads is None:
        extra_roads = count // 2

    rng = random.Random(seed)

    nodes = {}
    names = []
    for i in range(count):
        if i < centers:
            name = "Центр" + str(i + 1)
            nodes[name] = "center"
        elif rng.random() < 0.3:
            name = "Місто" + str(i + 1)
            nodes[name] = "city"
        else:
            name = "Село" + str(i + 1)
            nodes[name] = "village"
        names.append(name)

    edges = []
    used = set()

    for i in range(1, count):
        j = rng.randint(0, i - 1)
        add_road(edges, used, names[i], names[j], rng, blocked_share)

    max_roads = count * (count - 1) // 2
    added = 0
    tries = 0
    while added < extra_roads and len(edges) < max_roads and tries < extra_roads * 20:
        tries += 1
        u = rng.choice(names)
        v = rng.choice(names)
        if u == v or (u, v) in used:
            continue
        add_road(edges, used, u, v, rng, blocked_share)
        added += 1

    return nodes, edges


def save_csv(nodes, edges, nodes_path, edges_path):
    """
    Записує граф у два CSV-файли.
    """
    with open(nodes_path, "w", encoding="utf-8") as f:
        f.write("name,type\n")
        for name in nodes:
            f.write(name + "," + nodes[name] + "\n")

    with open(edges_path, "w", encoding="utf-8") as f:
        f.write("node1,node2,length,status\n")
        for edge in edges:
            f.write(edge[0] + "," + edge[1] + "," + str(edge[2]) + "," + edge[3] + "\n")


def main():
    """
    Читає аргументи терміналу, генерує граф і записує його у CSV.
    """
    parser = argparse.ArgumentParser(description="Генератор випадкової дорожньої мережі")
    parser.add_argument("--count", type=int, required=True, help="Кількість пунктів")
    parser.add_argument("--centers", type=int, default=1, help="Кількість обласних центрів")
    parser.add_argument("--extra", type=int, default=None, help="Додаткові дороги")
    parser.add_argument("--blocked", type=float, default=0.3, help="Частка заблокованих доріг")
    parser.add_argument("--seed", type=int, default=None, help="Зерно випадковості")
    parser.add_argument("--nodes-out", required=True, help="Куди записати вершини")
    parser.add_argument("--edges-out", required=True, help="Куди записати ребра")
    args = parser.parse_args()

    nodes, edges = generate_graph(args.count, args.centers, args.extra, args.blocked, args.seed)
    save_csv(nodes, edges, args.nodes_out, args.edges_out)
    print("Згенеровано", len(nodes), "пунктів і", len(edges), "доріг")


if __name__ == "__main__":
    main()
