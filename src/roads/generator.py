"""Генератор випадкових дорожніх мереж (Учасник 5).

Будує правдоподібну "карту": населені пункти розкидані по площині,
дороги з'єднують переважно близькі пункти, довжина дороги - евклідова
відстань. Частина доріг позначається заблокованою.

Як будується мережа:
1. Остовне дерево. Додаємо пункти "змійкою" по горизонтальних смугах;
   кожен новий з'єднуємо з НАЙБЛИЖЧИМ серед уже доданих. До катастрофи вся мережа
   зв'язна - як і в реальній області.
2. Додаткові дороги (extra_ratio * V штук): випадковий пункт з'єднуємо
   з найближчим сусідом, з яким дороги ще немає. Так з'являються цикли,
   отже не кожна дорога - міст.
3. Типи: частка center_ratio - обласні центри, city_ratio - міста,
   решта - села.
4. Рівно round(blocked_ratio * E) випадкових доріг стають заблокованими.

Щоб шукати найближчих сусідів швидко (V до 10^5), площина ділиться на
квадратні клітинки, і ми переглядаємо лише сусідні клітинки, розширюючи
"кільце" пошуку, доки щось не знайдемо. Час ~ O(V log V).

Формат CSV (узгоджено з парсером):
    nodes.csv: id,type,x,y          type ∈ {village, city, center}
    edges.csv: from,to,length,status    status ∈ {working, blocked}

Запуск:
    python -m roads.generator -n 1000 --blocked 0.25 --seed 7 \\
        --nodes data/nodes.csv --edges data/edges.csv
"""

import argparse
import csv
import math
import random
from dataclasses import dataclass, field
from pathlib import Path

from roads.vulnerability import CENTER, CITY, VILLAGE

NODE_FIELDS = ["id", "type", "x", "y"]
EDGE_FIELDS = ["from", "to", "length", "status"]
WORKING, BLOCKED = "working", "blocked"
_PREFIX = {CENTER: "C", CITY: "T", VILLAGE: "V"}   # C1 - центр, T1 - місто, V1 - село


@dataclass
class RoadNetwork:
    """Згенерована мережа в тому ж простому форматі, що й решта модулів."""
    node_types: dict = field(default_factory=dict)   # id -> тип
    coords: dict = field(default_factory=dict)       # id -> (x, y)
    working: list = field(default_factory=list)      # [(u, v, довжина)]
    blocked: list = field(default_factory=list)      # [(u, v, довжина)]


class _Grid:
    """Сітка клітинок для швидкого пошуку найближчих точок."""

    def __init__(self, cell):
        self.cell = cell
        self.cells = {}

    def key(self, p):
        return int(p[0] // self.cell), int(p[1] // self.cell)

    def add(self, idx, p):
        self.cells.setdefault(self.key(p), []).append(idx)

    def ring(self, center, r):
        """Індекси точок у клітинках на відстані рівно r (квадратне кільце)."""
        cx, cy = center
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if max(abs(dx), abs(dy)) == r:
                    yield from self.cells.get((cx + dx, cy + dy), ())

    def nearest(self, p, points, max_ring, accept=lambda i: True):
        """Найближча прийнятна точка (наближено, для генератора цього досить).
        Після першої знахідки дивимося ще одне кільце, бо ближча точка
        могла лежати в сусідній клітинці."""
        center = self.key(p)
        best, best_d, found_at = None, math.inf, None
        for r in range(max_ring + 1):
            for i in self.ring(center, r):
                if accept(i):
                    d = math.dist(p, points[i])
                    if d < best_d:
                        best, best_d = i, d
            if best is not None and found_at is None:
                found_at = r
            if found_at is not None and r >= found_at + 1:
                break
        return best


def generate_network(n, blocked_ratio=0.2, extra_ratio=0.3, center_ratio=0.01,
                     city_ratio=0.1, seed=None):
    """Згенерувати мережу з n населених пунктів.

    blocked_ratio - частка заблокованих доріг (0..1);
    extra_ratio   - скільки доріг додати понад дерево (у частках від n);
    center_ratio, city_ratio - частки центрів і міст (центрів завжди >= 1).
    """
    if n < 1:
        raise ValueError("Кількість вершин має бути >= 1")
    if not 0 <= blocked_ratio <= 1:
        raise ValueError("Частка заблокованих доріг має бути від 0 до 1")
    rng = random.Random(seed)

    side = 10.0 * math.sqrt(n)                     # щільність не залежить від n
    points = [(rng.uniform(0, side), rng.uniform(0, side)) for _ in range(n)]
    grid = _Grid(cell=10.0)
    max_ring = int(side // 10) + 2

    # Типи вершин
    n_centers = max(1, round(n * center_ratio))
    n_cities = min(n - n_centers, round(n * city_ratio))
    types = [CENTER] * n_centers + [CITY] * n_cities + [VILLAGE] * (n - n_centers - n_cities)
    rng.shuffle(types)
    counters = {CENTER: 0, CITY: 0, VILLAGE: 0}
    names = []
    for t in types:
        counters[t] += 1
        names.append(f"{_PREFIX[t]}{counters[t]}")

    pairs = set()          # пари індексів, між якими вже є дорога
    edges = []

    def connect(a, b):
        pairs.add((min(a, b), max(a, b)))
        length = max(0.1, round(math.dist(points[a], points[b]), 1))
        edges.append((names[a], names[b], length))

    # 1. Остовне дерево: кожна нова вершина - до найближчої з уже доданих.
    # Додаємо пункти "змійкою" по смугах висотою в одну клітинку, тож уже
    # додані пункти завжди поруч і дороги виходять локальними, без
    # нереалістичних доріг через усю область.
    def snake(i):
        x, y = points[i]
        band = -int(y // grid.cell)
        return band, x if band % 2 == 0 else -x
    order = sorted(range(n), key=snake)
    for idx in order:
        if grid.cells:
            connect(idx, grid.nearest(points[idx], points, max_ring))
        grid.add(idx, points[idx])

    # 2. Додаткові дороги до найближчого ще не з'єднаного сусіда
    for _ in range(int(extra_ratio * n)):
        a = rng.randrange(n)
        b = grid.nearest(points[a], points, max_ring=3,
                         accept=lambda i: i != a and (min(a, i), max(a, i)) not in pairs)
        if b is not None:
            connect(a, b)

    # 3. Блокуємо рівно потрібну частку доріг
    blocked_ids = set(rng.sample(range(len(edges)), round(blocked_ratio * len(edges))))
    net = RoadNetwork(
        node_types=dict(zip(names, types)),
        coords={names[i]: (round(points[i][0], 2), round(points[i][1], 2)) for i in range(n)},
    )
    for i, e in enumerate(edges):
        (net.blocked if i in blocked_ids else net.working).append(e)
    return net


def _haversine_km(p1, p2):
    """Відстань у кілометрах між (lon1, lat1) і (lon2, lat2)."""
    lon1, lat1 = map(math.radians, p1)
    lon2, lat2 = map(math.radians, p2)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2.0 * 6371.0 * math.asin(min(1.0, math.sqrt(a)))


def _crosses_sea(p1, p2):
    """Перевіряє, чи пряма між двома містами не проходить через Чорне або Азовське море."""
    for t in (0.25, 0.4, 0.5, 0.6, 0.75):
        lon = p1[0] + (p2[0] - p1[0]) * t
        lat = p1[1] + (p2[1] - p1[1]) * t
        # Чорне море (між Одесою/Буджаком і Кримом)
        if 30.8 < lon < 33.5 and lat < 46.45:
            return True
        # Азовське море (між Кримом і Бердянськом/Маріуполем)
        if 34.7 < lon < 37.3 and lat < 46.45:
            return True
    return False


def generate_real_network(
    n,
    blocked_ratio=0.2,
    extra_ratio=0.3,
    cities_path="data/ukraine_cities.csv",
    seed=None,
):
    """Згенерувати мережу з n випадкових реальних міст України (із реальними км)."""
    if n < 1:
        raise ValueError("Кількість вершин має бути >= 1")
    if not 0 <= blocked_ratio <= 1:
        raise ValueError("Частка заблокованих доріг має бути від 0 до 1")

    with open(cities_path, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if n > len(rows):
        raise ValueError(f"У каталозі лише {len(rows)} міст, запитано {n}")

    rng = random.Random(seed)
    chosen = rng.sample(rows, n)
    # Гарантуємо принаймні 1 обласний центр
    if not any(r["type"].strip() == CENTER for r in chosen):
        centers_pool = [r for r in rows if r["type"].strip() == CENTER]
        if centers_pool:
            chosen[0] = rng.choice(centers_pool)

    names = [r["name"].strip() for r in chosen]
    types = [r["type"].strip() for r in chosen]
    points = [(float(r["x"]), float(r["y"])) for r in chosen]

    grid = _Grid(cell=0.6)
    max_ring = 40
    pairs = set()
    edges = []

    def connect(a, b):
        pairs.add((min(a, b), max(a, b)))
        length = max(1.0, round(_haversine_km(points[a], points[b]), 1))
        edges.append((names[a], names[b], length))

    def snake(i):
        x, y = points[i]
        band = -int(y // grid.cell)
        return band, x if band % 2 == 0 else -x

    for idx in sorted(range(n), key=snake):
        if grid.cells:
            target = grid.nearest(
                points[idx],
                points,
                max_ring,
                accept=lambda i: not _crosses_sea(points[idx], points[i]),
            )
            if target is None:
                target = grid.nearest(points[idx], points, max_ring)
            connect(idx, target)
        grid.add(idx, points[idx])

    for _ in range(int(extra_ratio * n)):
        a = rng.randrange(n)
        b = grid.nearest(
            points[a],
            points,
            max_ring=6,
            accept=lambda i: (
                i != a
                and (min(a, i), max(a, i)) not in pairs
                and not _crosses_sea(points[a], points[i])
            ),
        )
        if b is not None:
            connect(a, b)

    blocked_ids = set(rng.sample(range(len(edges)), round(blocked_ratio * len(edges))))
    net = RoadNetwork(
        node_types=dict(zip(names, types)),
        coords={names[i]: (round(points[i][0], 5), round(points[i][1], 5)) for i in range(n)},
    )
    for i, e in enumerate(edges):
        (net.blocked if i in blocked_ids else net.working).append(e)
    return net


def write_csv(net, nodes_path, edges_path):
    """Записати мережу у два CSV-файли (формат описано вгорі модуля)."""
    for path in (nodes_path, edges_path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(nodes_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(NODE_FIELDS)
        for v, t in net.node_types.items():
            x, y = net.coords[v]
            writer.writerow([v, t, x, y])
    with open(edges_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(EDGE_FIELDS)
        for status, group in ((WORKING, net.working), (BLOCKED, net.blocked)):
            for u, v, length in group:
                writer.writerow([u, v, length, status])


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python -m roads.generator",
        description="Генератор випадкової дорожньої мережі після катастрофи.")
    parser.add_argument("-n", "--vertices", type=int, default=50,
                        help="кількість населених пунктів (до 10^5 і більше)")
    parser.add_argument("--blocked", type=float, default=0.2,
                        help="частка заблокованих доріг, 0..1 (типово 0.2)")
    parser.add_argument("--extra", type=float, default=0.3,
                        help="додаткові дороги понад дерево, частка від n (типово 0.3)")
    parser.add_argument("--centers", type=float, default=0.01,
                        help="частка обласних центрів (типово 0.01, мінімум 1 центр)")
    parser.add_argument("--cities", type=float, default=0.1,
                        help="частка міст (типово 0.1)")
    parser.add_argument("--seed", type=int, default=None, help="зерно для відтворюваності")
    parser.add_argument("--real", action="store_true",
                        help="вибрати реальні міста України з каталогу замість випадкових точок")
    parser.add_argument("--cities-file", default="data/ukraine_cities.csv",
                        help="CSV-каталог реальних міст з координатами (типово data/ukraine_cities.csv)")
    parser.add_argument("--nodes", default="nodes.csv", help="куди записати вершини")
    parser.add_argument("--edges", default="edges.csv", help="куди записати дороги")
    args = parser.parse_args(argv)

    if args.real:
        net = generate_real_network(
            args.vertices, args.blocked, args.extra, args.cities_file, args.seed
        )
    else:
        net = generate_network(args.vertices, args.blocked, args.extra,
                               args.centers, args.cities, args.seed)
    write_csv(net, args.nodes, args.edges)
    print(f"Згенеровано {len(net.node_types)} пунктів, "
          f"{len(net.working)} робочих і {len(net.blocked)} заблокованих доріг.")
    print(f"Вершини: {args.nodes}\nДороги:  {args.edges}")


if __name__ == "__main__":
    main()