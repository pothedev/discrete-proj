# Аналіз та відновлення дорожньої мережі

Комп'ютерний проєкт з курсу «Дискретна математика» (APPS @ UCU).

Програма моделює дорожню мережу після пошкодження частини доріг: знаходить населені пункти без сполучення з обласними центрами, обирає найдешевший набір доріг для відновлення зв'язності, визначає вразливі місця мережі та візуалізує результат.

---

## Структура проєкту

* `data/` — приклади CSV (`nodes.csv`, `edges.csv`, `ukraine_cities.csv` на 100 міст, `ukraine_nodes.csv`, `ukraine_edges.csv`).
* `src/roads/` — основні модулі: `graph.py`, `parser.py`, `cli.py`, `isolation.py`, `dsu.py`, `kruskal.py`, `prim.py`, `vulnerability.py`, `visualize.py`, `map_view.py`, `generator.py`, `test_prim.py`.
* `tests/` — юніт- та інтеграційні тести (`test_graph.py`, `test_parser.py`, `test_cli.py`, `test_isolation.py`, `test_kruskal.py`, `test_vulnerability.py`, `test_generator.py`, `test_visualize.py`, `test_map_view.py`).
* `Makefile` — швидкі команди для запуску та тестування.

**Формат CSV:**
* Вершини: `name,type` (або `id,type,x,y`), де `type ∈ {village, city, center}`.
* Ребра: `node1,node2,length,status`, де `length > 0`, `status ∈ {working, blocked}`.

---

## Алгоритми та дискретна математика

* **Із курсу дискретної математики:** використали **BFS** (пошук ізольованих пунктів, відстаней та критичних елементів мережі).
* **Додатково вивчили поза курсом:** алгоритми **Крускала**, **Прима** та структуру **DSU**.

1. **Граф і парсер (`graph.py`, `parser.py`)** — неорієнтований зважений граф у вигляді списку суміжності. Парсер перевіряє дублікати, неіснуючі вершини, петлі, некоректні довжини й порожні файли.
2. **Пошук ізольованих пунктів (`isolation.py`, BFS)** — multi-source BFS стартує одночасно з усіх центрів по робочих дорогах. Недосяжні вершини групуються в ізольовані компоненти зв'язності, а для досяжних рахується відстань у ребрах до найближчого центру. Складність: $O(V + E)$.
3. **Алгоритм Крускала + DSU (`dsu.py`, `kruskal.py`)** — у DSU (зі стисненням шляхів і об'єднанням за рангом) спершу об'єднуються всі робочі дороги, далі заблоковані сортуються за довжиною й додаються без утворення циклів (Cut Property). Складність: $O(E \log E)$.
4. **Алгоритм Прима (`prim.py`)** — реалізація на бінарній купі `heapq` ($O((V + E)\log E)$), порівняння результатів із Крускалом (`compare_prim_kruskal`) та варіант `prim_to_centers` (підключення сіл лише до центрів без з'єднання центрів між собою).
5. **Аналіз вразливості (`vulnerability.py`, BFS)** — по черзі виключає кожну робочу дорогу й нецентральний пункт і перевіряє через BFS від центрів, хто втратить зв'язок. Складність: $O((V + E)^2)$.
6. **Візуалізація і генератор (`visualize.py`, `map_view.py`, `generator.py`)** — PNG-графіки до/після (`matplotlib`), інтерактивна карта `PyQt6 + Mapbox` у 4 етапи та генератор мереж до $10^5$ вершин (включно з режимом `--real` для реальних міст України).

---

## Встановлення та запуск

```bash
pip install matplotlib numpy PyQt6 PyQt6-WebEngine
```

### Варіант 1. Через `Makefile`
Якщо встановлено `make` (на Linux/macOS є одразу; на Windows — `winget install GnuWin32.Make` або `choco install make`):

```bash
make test           # запустити всі 60 тестів
make analyze        # пошук ізольованих пунктів (BFS)
make restore        # пошук доріг для відновлення (ALGO=kruskal або prim)
make visualize      # PNG до/після + графіки matplotlib
make map            # інтерактивна карта PyQt6 + Mapbox
make generate       # випадкова мережа (N=100, BLOCKED=0.25, SEED=7)
make generate-real  # мережа з реальних міст України (N=100, BLOCKED=0.25, SEED=7)
make clean          # видалити папку out/
```
Параметри: `NODES`, `EDGES`, `ALGO=kruskal|prim`, `OUT`, `N`, `BLOCKED`, `SEED` (якщо `out/` існує, команди автоматично беруть файли звідти, інакше з `data/`).

### Варіант 2. Напряму через Python CLI
```powershell
$env:PYTHONPATH="src"

python -m roads.cli analyze --nodes data/ukraine_nodes.csv --edges data/ukraine_edges.csv
python -m roads.cli restore --nodes data/ukraine_nodes.csv --edges data/ukraine_edges.csv --algorithm kruskal
python -m roads.cli visualize --nodes data/nodes.csv --edges data/edges.csv --output out/graph.png
python -m roads.cli map --nodes data/ukraine_nodes.csv --edges data/ukraine_edges.csv
python -m roads.generator --real -n 35 --blocked 0.4 --seed 7 --nodes out/nodes.csv --edges out/edges.csv
```
Прапорці: `--nodes`, `--edges`, `--output`, `--algorithm kruskal|prim`, `--no-show` (у `visualize`), `--token` (у `map`), `-n`, `--blocked`, `--extra`, `--centers`, `--cities`, `--seed`, `--real` (у `generator`).

---

## Приклади роботи

### Візуалізація (`matplotlib`: `data/nodes.csv`, `data/edges.csv`)

| До відновлення | Після відновлення |
|---|---|
| ![До відновлення](docs/images/graph_before.png) | ![Після відновлення](docs/images/graph_after.png) |

### Інтерактивна карта (`PyQt6 + Mapbox`, `make generate-real`)

**Етап аналізу вразливості та ізольованих компонент:**
![Карта вразливості](docs/images/map_vuln.jpg)

**Етап відновлення доріг (алгоритм Крускала):**
![Карта після відновлення](docs/images/map_restored.jpg)

### Робота CLI (`make analyze`, `make restore`)

| Пошук ізольованих пунктів (`analyze`) | Відновлення доріг (`restore`) |
|---|---|
| ![CLI analyze](docs/images/cli_analyze.jpg) | ![CLI restore](docs/images/cli_restore.jpg) |

---

## Тестування

Реалізовано **60 тестів** у 10 модулях: базові та граничні випадки (порожній граф, без центрів, некоректні CSV), порівняння Крускала з brute force, збіг Прима й Крускала на 600 випадкових графах, критичні дороги й пункти (ланцюг, цикл, дерево) та тести на 20 000 – 100 000 вершин.

---

## Розподіл роботи в команді

* **Шайдарова Аліса (shaidarovapn) (`feature/graph`):** структура графа (`graph.py`), CSV-парсер із валідацією (`parser.py`), CLI-інтерфейс на `argparse` (`cli.py`) та юніт-тести для валідації і команд.
* **Цивелюк Єва (ytsyveliuk) (`isolation`):** пошук ізольованих пунктів через multi-source BFS, групування компонент і розрахунок відстаней (`isolation.py`), тестування до 100 000 вершин.
* **Порошинська Мілана (pothedev) (`feature/kruskal`):** DSU (`dsu.py`), алгоритм Крускала (`kruskal.py`), тести (brute force і великі графи), інтерактивна карта (`map_view.py`), інтеграція та `Makefile`.
* **Мовчанюк Діана (dianamov8) (`feature/prim`):** алгоритм Прима на бінарній купі (`prim.py`), задача `prim_to_centers`, порівняння з Крускалом на 600 графах та юніт-тести.
* **Угрин Захарій (zahariy-uhryn) (`feature/generator`):** пошук мостів і точок зчеплення (`vulnerability.py`), візуалізація у PNG (`visualize.py`), генератор мереж (`generator.py`) та тести.

---

## Враження та фідбек

Проєкт дав хороший практичний досвід поєднання теорії графів (BFS, DSU, MST, мости й точки зчеплення) та командної роботи під час його розробки на гітхабі: узгодженням форматів даних між модулями, написанням юніт-тестів і створенням зрозумілого CLI та візуалізації. Найбільше часу зайняла саме інтеграція та merge окремих гілок, щоб проєкт повноцінно працював у фінальній гілці `main`. Дуже дякуємо найкращій менторці Лещук Соломії за допомогу та підтримку, а також неперевершеним викладачам пані Юлії та пану Андрію за надані знання, потрібні для цього проєкту 🔥🔥
