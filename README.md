# discrete-proj

## Візуалізація, вразливість мережі, генератор (Учасник 5)

### Файли

- `src/roads/vulnerability.py` — пошук критичних доріг і пунктів (`graph_to_data`, `analyze_vulnerability`, `format_report`).
- `src/roads/visualization.py` — малюнки «до» і «після» відновлення (`draw_before_after`).
- `src/roads/generator.py` — генератор випадкових мереж у CSV.
- `tests/test_vulnerability.py`, `tests/test_generator.py`, `tests/test_visualize.py`, `tests/conftest.py` — тести.
- `data/example_small_nodes.csv`, `data/example_small_edges.csv` — невелика мережа Львівщини.
- `data/example_random_nodes.csv`, `data/example_random_edges.csv` — згенерована мережа на 30 пунктів.
- `docs/part5_visualization_vulnerability.md` — детальний опис алгоритмів і складності.

### Коротко про алгоритми

- **Вразливість:** по черзі прибираємо кожну робочу дорогу (і кожен пункт) та запускаємо BFS від усіх обласних центрів. Якщо хтось втратив зв'язок із центром, дорога (пункт) критична. Складність O(E·(V+E)).
- **Візуалізація:** пункти по колу, кольори за типом; заблоковані дороги пунктиром, відновлені синім.
- **Генератор:** випадкове дерево (щоб усе можна було з'єднати) + додаткові випадкові дороги; частина з них заблокована.

### Використання

```bash
# згенерувати мережу
PYTHONPATH=src python -m roads.generator --count 50 --centers 2 --seed 1 \
    --nodes-out data/n.csv --edges-out data/e.csv

# намалювати до/після і вивести звіт про вразливість (після злиття всіх гілок)
PYTHONPATH=src python -m roads.cli visualize \
    --nodes data/example_small_nodes.csv --edges data/example_small_edges.csv \
    --output out/small.png
```

```python
from roads.parser import load_graph
from roads.vulnerability import graph_to_data, analyze_vulnerability, format_report

graph = load_graph("data/example_small_nodes.csv", "data/example_small_edges.csv")
nodes, working, blocked = graph_to_data(graph)
print(format_report(analyze_vulnerability(nodes, working), nodes))
```

### Тестування

```bash
pytest tests/test_vulnerability.py tests/test_generator.py tests/test_visualize.py
```

Потрібні бібліотеки: `matplotlib`, `pytest`.
