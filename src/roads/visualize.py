"""Візуалізація дорожньої мережі (Учасник 5).

Малює два зображення:
  * "до відновлення": робочі дороги, заблоковані дороги, ізольовані пункти,
    критичні дороги (мости) і критичні пункти (точки зчеплення);
  * "після відновлення": ті самі координати, відновлені дороги зеленим,
    критичні елементи перераховані для нової мережі.

Позначення:
  село            - синє коло
  місто           - бірюзовий квадрат
  обласний центр  - жовта зірка з темним контуром
  робоча дорога   - сіра суцільна лінія
  заблокована     - червоний пунктир
  відновлена      - зелена товста лінія
  критична дорога (міст, без якого пункти втрачають центр) - помаранчева товста
  критичний пункт (точка зчеплення)                        - помаранчевий ромб-ореол
  пункт без зв'язку з центром                              - червоне кільце

Форма маркера дублює колір, тож тип пункту читається і без кольору.

Координати: якщо в CSV є x, y - беремо їх; інакше будуємо розкладку
силовим алгоритмом Фрюхтермана-Рейнгольда (реалізовано тут на numpy,
O(V^2) на ітерацію, тому лише для V <= LAYOUT_LIMIT).
"""

from collections import Counter
from pathlib import Path

import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure      # без pyplot: працює без дисплея
from matplotlib.lines import Line2D
from matplotlib.path import Path as MplPath

from roads.vulnerability import (CENTER, CITY, VILLAGE, analyze_vulnerability,
                                 edge_ends, edge_length, is_center)

LAYOUT_LIMIT = 1000
LABEL_LIMIT = 40          # підписувати назви пунктів, якщо їх не більше

# Кольори: категорійні - перші три слоти перевіреної палітри (розрізнювані
# і при дальтонізмі); статусні - червоний / зелений / помаранчевий.
HOUSE_ICON = MplPath(
    [
        (0.0, 1.0), (1.0, 0.1), (0.72, 0.1), (0.72, -0.9),
        (-0.72, -0.9), (-0.72, 0.1), (-1.0, 0.1), (0.0, 1.0),
    ],
    [
        MplPath.MOVETO, MplPath.LINETO, MplPath.LINETO, MplPath.LINETO,
        MplPath.LINETO, MplPath.LINETO, MplPath.LINETO, MplPath.CLOSEPOLY,
    ],
)

CITY_ICON = MplPath(
    [
        (-0.95, -0.9), (-0.95, 0.35), (-0.28, 0.35), (-0.28, 0.95),
        (0.32, 0.95), (0.32, 0.1), (0.95, 0.1), (0.95, -0.9), (-0.95, -0.9),
    ],
    [
        MplPath.MOVETO, MplPath.LINETO, MplPath.LINETO, MplPath.LINETO,
        MplPath.LINETO, MplPath.LINETO, MplPath.LINETO, MplPath.LINETO,
        MplPath.CLOSEPOLY,
    ],
)

STYLE = {
    VILLAGE: dict(color="#3b82f6", marker=HOUSE_ICON, size=110, label="Село"),
    CITY:    dict(color="#10b981", marker=CITY_ICON, size=140, label="Місто"),
    CENTER:  dict(color="#f59e0b", marker="*", size=260, label="Обласний центр"),
}
WORKING_COLOR = "#94a3b8"
BLOCKED_COLOR = "#ef4444"
RESTORED_COLOR = "#22c55e"
CRITICAL_COLOR = "#f97316"
ISOLATED_COLOR = "#ef4444"
TEXT_COLOR = "#191919"


# ---------------------------------------------------------------------------
# Розкладка вершин
# ---------------------------------------------------------------------------

def spring_layout(nodes, edges, iterations=150, seed=0):
    """Силова розкладка Фрюхтермана-Рейнгольда.

    Усі вершини відштовхуються (сила k^2 / d), кінці ребер притягуються
    (сила d^2 / k), де k = 1/sqrt(n) - "ідеальна" довжина ребра. Крок
    обмежено "температурою", яка лінійно спадає, тож картинка стабілізується.
    Слабка гравітація до центру не дає окремим компонентам розлетітися.
    """
    nodes = list(nodes)
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        return {nodes[0]: (0.0, 0.0)}
    index = {v: i for i, v in enumerate(nodes)}
    pairs = [(index[u], index[v]) for u, v in map(edge_ends, edges)
             if u != v and u in index and v in index]
    pairs = np.array(pairs, dtype=int).reshape(-1, 2)

    rng = np.random.default_rng(seed)
    pos = rng.random((n, 2))
    k = 1.0 / np.sqrt(n)
    temperature = 0.1
    cooling = temperature / (iterations + 1)

    for _ in range(iterations):
        delta = pos[:, None, :] - pos[None, :, :]                 # n x n x 2
        dist = np.maximum(np.linalg.norm(delta, axis=2), 0.01)
        disp = np.einsum("ijk,ij->ik", delta, (k * k) / dist ** 2)  # відштовхування
        if len(pairs):
            d = pos[pairs[:, 0]] - pos[pairs[:, 1]]
            length = np.maximum(np.linalg.norm(d, axis=1), 0.01)
            force = d * (length / k)[:, None]                      # притягування
            np.add.at(disp, pairs[:, 0], -force)
            np.add.at(disp, pairs[:, 1], force)
        disp -= (pos - pos.mean(axis=0)) * (2.0 * k)               # гравітація
        step = np.maximum(np.linalg.norm(disp, axis=1), 1e-9)
        pos += disp / step[:, None] * np.minimum(step, temperature)[:, None]
        temperature -= cooling

    return {v: (float(pos[i, 0]), float(pos[i, 1])) for v, i in index.items()}


def compute_layout(node_types, edges, coords=None, seed=0):
    """Координати для всіх вершин: з файлу, силова розкладка або випадкові."""
    if coords and all(v in coords for v in node_types):
        return {v: tuple(map(float, coords[v])) for v in node_types}
    if len(node_types) <= LAYOUT_LIMIT:
        return spring_layout(node_types, edges, seed=seed)
    rng = np.random.default_rng(seed)        # великий граф без координат
    return {v: tuple(rng.random(2)) for v in node_types}


# ---------------------------------------------------------------------------
# Малювання
# ---------------------------------------------------------------------------

def segments(edges, pos):
    return [(pos[u], pos[v]) for u, v in map(edge_ends, edges)]


def scale(n):
    """Множник розміру маркерів і ліній: великі графи малюємо дрібніше."""
    return float(min(1.0, max(0.12, 6.0 / np.sqrt(max(n, 1)))))


def type_key(node_type):
    if is_center(node_type):
        return CENTER
    t = str(node_type).strip().lower()
    return CITY if t in ("city", "town", "місто") else VILLAGE


def draw_network(path, node_types, working, blocked=(), *, coords=None,
                 restored=(), isolated=None, report=None, title=None,
                 highlight_critical=True, use_pyplot=False):
    """Намалювати мережу у PNG і повернути шлях до файлу.

    node_types - {пункт: тип}; working / blocked / restored - списки доріг.
    report     - VulnerabilityReport; якщо None, рахується для working + restored.
    isolated   - множина пунктів без зв'язку з центром (наприклад, з BFS
                 Учасника 2); якщо None, береться з report.
    coords     - готові координати {пункт: (x, y)}; інакше розкладка.
    """
    working, blocked, restored = list(working), list(blocked), list(restored)
    if coords is None or not all(v in coords for v in node_types):
        coords = compute_layout(node_types, working + blocked + restored, coords)
    if report is None:
        report = analyze_vulnerability(node_types, working + restored)
    if isolated is None:
        isolated = report["isolated"]
    crit_roads = [(r[0], r[1]) for r in report["critical_roads"]]
    crit_nodes = [n[0] for n in report["critical_nodes"]]

    n = len(node_types)
    s = scale(n)
    if use_pyplot:
        import matplotlib.pyplot as plt
        fig = plt.figure(figsize=(8.0, 5.8), dpi=100, facecolor="#ffffff")
        if fig.canvas.manager is not None:
            fig.canvas.manager.set_window_title(Path(path).stem)
    else:
        fig = Figure(figsize=(12, 9), dpi=150, facecolor="#ffffff")
    ax = fig.add_subplot(facecolor="#f8fafc")
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#e2e8f0")
        spine.set_linewidth(1.0)

    # Дороги: спершу фонові, зверху - важливіші
    ax.add_collection(LineCollection(segments(working, coords), colors=WORKING_COLOR,
                                     linewidths=1.6 * s, zorder=1))
    ax.add_collection(LineCollection(segments(blocked, coords), colors=BLOCKED_COLOR,
                                     linewidths=1.6 * s, linestyles=(0, (4, 3)), zorder=2))
    # Критичні дороги - широкою помаранчевою смугою; відновлені - зеленою
    # лінією поверх неї. Відновлена дорога, що лишилася мостом, виглядає
    # як зелена лінія з помаранчевим контуром.
    if highlight_critical and crit_roads:
        ax.add_collection(LineCollection(segments(crit_roads, coords),
                                         colors=CRITICAL_COLOR, linewidths=4.8 * s,
                                         alpha=0.55, capstyle="round", zorder=3))
    ax.add_collection(LineCollection(segments(restored, coords), colors=RESTORED_COLOR,
                                     linewidths=2.4 * s, zorder=4))

    # Ореоли під маркерами: критичні пункти та ізольовані пункти
    def ring(vertices, **style):
        vertices = [v for v in vertices if v in coords]
        if vertices:
            xy = np.array([coords[v] for v in vertices])
            ax.scatter(xy[:, 0], xy[:, 1], facecolors="none", **style)

    if highlight_critical:
        ring(crit_nodes, marker="D", s=330 * s, edgecolors=CRITICAL_COLOR,
             linewidths=2.2 * s, zorder=5)
    ring(isolated, marker="o", s=200 * s, edgecolors=ISOLATED_COLOR,
         linewidths=2.0 * s, zorder=5)

    # Пункти за типами
    groups = {}
    for v, t in node_types.items():
        groups.setdefault(type_key(t), []).append(v)
    for t in (VILLAGE, CITY, CENTER):
        if t in groups:
            st = STYLE[t]
            xy = np.array([coords[v] for v in groups[t]])
            ax.scatter(xy[:, 0], xy[:, 1], c=st["color"], marker=st["marker"],
                       s=st["size"] * s, edgecolors="#333333" if t == CENTER else "white",
                       linewidths=0.8 * s, zorder=6 if t != CENTER else 7)

    if n <= LABEL_LIMIT:
        for v, (x, y) in coords.items():
            ax.annotate(
                str(v), (x, y), textcoords="offset points", xytext=(7, 6),
                fontsize=8.5, fontweight="medium", color=TEXT_COLOR, zorder=8,
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.82),
            )

    ax.autoscale_view()
    ax.margins(0.08)
    ax.legend(handles=legend_handles(groups, blocked, restored, report, isolated,
                                      highlight_critical),
              loc="upper left", bbox_to_anchor=(1.02, 1.0), frameon=True,
              facecolor="#f8fafc", edgecolor="#e2e8f0", borderpad=0.8, fontsize=9)
    if title is None:
        title = summary_line(n, isolated, report)
    ax.set_title(title, fontsize=10.5, fontweight="semibold", color=TEXT_COLOR, loc="left", pad=10)
    fig.subplots_adjust(left=0.03, right=0.73, top=0.85, bottom=0.04)

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    return path


def summary_line(n, isolated, report):
    return (f"{n} пунктів · без зв'язку з центром: {len(isolated)} · "
            f"критичних доріг: {len(report['critical_roads'])} · "
            f"критичних пунктів: {len(report['critical_nodes'])}")


def legend_handles(groups, blocked, restored, report, isolated, highlight_critical):
    handles = []
    for t in (VILLAGE, CITY, CENTER):
        if t in groups:
            st = STYLE[t]
            handles.append(Line2D([], [], linestyle="none", marker=st["marker"],
                                  markersize=13 if t == CENTER else 8,
                                  markerfacecolor=st["color"],
                                  markeredgecolor="#333333" if t == CENTER else "white",
                                  label=st["label"]))
    handles.append(Line2D([], [], color=WORKING_COLOR, lw=1.6, label="Робоча дорога"))
    if blocked:
        handles.append(Line2D([], [], color=BLOCKED_COLOR, lw=1.6, ls=(0, (4, 3)),
                              label="Заблокована дорога"))
    if restored:
        handles.append(Line2D([], [], color=RESTORED_COLOR, lw=2.4, label="Відновлена дорога"))
    if highlight_critical and report["critical_roads"]:
        handles.append(Line2D([], [], color=CRITICAL_COLOR, lw=4.5,
                              label="Критична дорога (міст)"))
    if highlight_critical and report["critical_nodes"]:
        handles.append(Line2D([], [], linestyle="none", marker="D", markersize=11,
                              markerfacecolor="none", markeredgecolor=CRITICAL_COLOR,
                              markeredgewidth=2, label="Критичний пункт"))
    if isolated:
        handles.append(Line2D([], [], linestyle="none", marker="o", markersize=11,
                              markerfacecolor="none", markeredgecolor=ISOLATED_COLOR,
                              markeredgewidth=2, label="Без зв'язку з центром"))
    return handles


def split_restored(blocked, restored):
    """Прибрати відновлені дороги зі списку заблокованих.

    Дорогу шукаємо за невпорядкованою парою кінців (з урахуванням
    кратності, якщо між двома пунктами кілька доріг).
    Повертає (ще заблоковані, відновлені у форматі з довжинами)."""
    wanted = Counter(frozenset(edge_ends(e)) for e in restored)
    still_blocked, done = [], []
    for e in blocked:
        key = frozenset(edge_ends(e))
        if wanted[key] > 0:
            wanted[key] -= 1
            done.append(e)
        else:
            still_blocked.append(e)
    missing = [tuple(k) for k, c in wanted.items() for _ in range(c)]
    if missing:
        raise ValueError(f"Цих доріг немає серед заблокованих: {missing}")
    return still_blocked, done


def draw_before_after(out_dir, node_types, working, blocked, restored, *,
                      coords=None, prefix="network", show=False):
    """Два PNG з однаковими координатами: до і після відновлення доріг.

    restored - список доріг з результату Крускала / Пріма (Учасники 3, 4).
    Повертає (шлях_до, шлях_після)."""
    working, blocked = list(working), list(blocked)
    still_blocked, restored = split_restored(blocked, restored)
    coords = compute_layout(node_types, working + blocked, coords)
    out_dir = Path(out_dir)

    before_report = analyze_vulnerability(node_types, working)
    before = draw_network(out_dir / f"{prefix}_before.png", node_types, working, blocked,
                          coords=coords, report=before_report,
                          title="До відновлення\n" + summary_line(len(node_types),
                                                                   before_report["isolated"],
                                                                   before_report),
                          use_pyplot=show)
    after_report = analyze_vulnerability(node_types, working + restored)
    total = sum(edge_length(e, default=0.0) for e in restored)
    title = ("Після відновлення\n"
             + summary_line(len(node_types), after_report["isolated"], after_report)
             + f"\nВідновлено доріг: {len(restored)}, сумарна довжина {total:g}")
    after = draw_network(out_dir / f"{prefix}_after.png", node_types, working,
                         still_blocked, coords=coords, restored=restored,
                         report=after_report, title=title, use_pyplot=show)
    if show:
        import matplotlib.pyplot as plt
        plt.show()
    return before, after