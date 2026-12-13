"""
Візуалізація дорожньої мережі до і після відновлення (Учасник 5).

Малюємо через matplotlib. Пункти ставимо по колу, щоб не залежати
від координат (у CSV їх немає).

Кольори:
- обласний центр - червоний (великий кружок)
- місто - помаранчевий
- село - зелений
- робоча дорога - сіра суцільна лінія
- заблокована дорога - червона пунктирна лінія
- відновлена дорога - синя товста лінія
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # малюємо у файл, без вікна
import matplotlib.pyplot as plt


NODE_COLORS = {"center": "red", "city": "orange", "village": "green"}
NODE_SIZES = {"center": 300, "city": 150, "village": 80}


def circle_positions(nodes):
    """
    Розставляє пункти рівномірно по колу.
    Повертає {назва: (x, y)}.
    """
    positions = {}
    names = list(nodes)
    count = len(names)
    for i in range(count):
        angle = 2 * math.pi * i / count
        positions[names[i]] = (math.cos(angle), math.sin(angle))
    return positions


def draw_edges(ax, positions, edges, color, style, width):
    """
    Малює список доріг однаковим стилем.
    """
    for edge in edges:
        x1, y1 = positions[edge[0]]
        x2, y2 = positions[edge[1]]
        ax.plot([x1, x2], [y1, y2], color=color, linestyle=style,
                linewidth=width, zorder=1)


def draw_graph(nodes, working, blocked, restored, title, filename):
    """
    Малює один граф і зберігає його у PNG.

    restored - дороги, які відновили (малюються синім).
    Заблоковані дороги, які відновили, не малюються як заблоковані.
    """
    positions = circle_positions(nodes)

    # прибираємо з заблокованих ті, що вже відновлені
    restored_pairs = []
    for edge in restored:
        restored_pairs.append((edge[0], edge[1]))
        restored_pairs.append((edge[1], edge[0]))
    still_blocked = []
    for edge in blocked:
        if (edge[0], edge[1]) not in restored_pairs:
            still_blocked.append(edge)

    fig, ax = plt.subplots(figsize=(8, 8))

    draw_edges(ax, positions, working, "gray", "-", 1.5)
    draw_edges(ax, positions, still_blocked, "red", "--", 1.0)
    draw_edges(ax, positions, restored, "blue", "-", 3.0)

    for name in nodes:
        x, y = positions[name]
        node_type = nodes[name]
        ax.scatter(x, y, s=NODE_SIZES[node_type], c=NODE_COLORS[node_type],
                   edgecolors="black", zorder=2)
        # на великому графі підписи злипаються, тому підписуємо тільки малі
        if len(nodes) <= 60:
            ax.text(x, y + 0.06, name, fontsize=8, ha="center", zorder=3)

    # легенда
    ax.plot([], [], color="gray", linestyle="-", label="робоча дорога")
    ax.plot([], [], color="red", linestyle="--", label="заблокована дорога")
    ax.plot([], [], color="blue", linewidth=3, label="відновлена дорога")
    ax.scatter([], [], c="red", s=100, edgecolors="black", label="обласний центр")
    ax.scatter([], [], c="orange", s=100, edgecolors="black", label="місто")
    ax.scatter([], [], c="green", s=100, edgecolors="black", label="село")
    # легенду ставимо під малюнком, щоб вона не закривала пункти
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3, fontsize=8)

    ax.set_title(title)
    ax.set_aspect("equal")
    ax.axis("off")

    fig.savefig(filename, dpi=100, bbox_inches="tight")
    plt.close(fig)


def draw_before_after(folder, nodes, working, blocked, restored, prefix="graph"):
    """
    Зберігає два малюнки у папку folder:
    <prefix>_before.png - мережа зараз;
    <prefix>_after.png  - мережа після відновлення доріг restored.

    Повертає список шляхів до двох файлів.
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)

    before_path = folder / (prefix + "_before.png")
    after_path = folder / (prefix + "_after.png")

    draw_graph(nodes, working, blocked, [], "До відновлення", before_path)
    draw_graph(nodes, working, blocked, restored, "Після відновлення", after_path)

    return [before_path, after_path]
