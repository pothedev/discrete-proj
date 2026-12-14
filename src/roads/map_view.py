"""Інтерактивна карта дорожньої мережі на PyQt6 + Mapbox GL JS."""

import base64
import csv
import json
import math
import os
import sys
from pathlib import Path

from roads.isolation import analyze as analyze_isolation
from roads.visualize import compute_layout, split_restored
from roads.vulnerability import analyze_vulnerability, edge_ends, edge_length, is_center

# Реальні координати (lon, lat) для населених пунктів України
KNOWN_COORDS = {
    "Львів": (24.0297, 49.8397),
    "Київ": (30.5234, 50.4501),
    "Івано-Франківськ": (24.7111, 48.9226),
    "Тернопіль": (25.5948, 49.5535),
    "Рівне": (26.2516, 50.6199),
    "Луцьк": (25.3254, 50.7472),
    "Ужгород": (22.2879, 48.6208),
    "Житомир": (28.6587, 50.2547),
    "Чернівці": (25.9358, 48.2921),
    "Хмельницький": (26.9871, 49.4230),
    "Вінниця": (28.4682, 49.2331),
    "Стрий": (23.8514, 49.2623),
    "Дрогобич": (23.5056, 49.3547),
    "Самбір": (23.1975, 49.5183),
    "Червоноград": (24.2289, 50.3867),
    "Жовква": (23.9722, 50.0558),
    "Броди": (25.1497, 50.0831),
    "Золочів": (24.9006, 49.8067),
    "Сколе": (23.5136, 49.0365),
    "Трускавець": (23.5061, 49.2783),
    "Калуш": (24.3667, 49.0167),
    "Коломия": (25.0397, 48.5306),
    "Мукачево": (22.7178, 48.4414),
    "Дубно": (25.7347, 50.4169),
    "Ковель": (24.7086, 51.2153),
    "Бердичів": (28.5997, 49.8986),
    "Коростень": (28.6472, 50.9531),
    "Біла Церква": (30.1128, 49.7989),
    "Умань": (30.2219, 48.7484),
    "Кам'янець-Подільський": (26.5850, 48.6806),
    "Славське": (23.4517, 48.8482),
    "Стрілки": (22.9681, 49.3318),
    "Кротошин": (24.0842, 49.7406),
    "Яремче": (24.5514, 48.4478),
    "Ворохта": (24.5653, 48.2914),
    "Шацьк": (23.9297, 51.4886),
    "Острог": (26.5197, 50.3292),
    "Кременець": (25.7275, 50.0989),
    "Батурин": (32.8781, 51.3408),
    "Бородянка": (29.9325, 50.6442),
}


_DEFAULT_MAP_KEY = (
    "cGsuZXlKMUlqb2liVzVwZUdseklpd2lZU0k2SW1Oc2VIQjRiR1I0WmpCc2MyWXljWE5s"
    "Tkc5amJEZDVNbk1pZlEuRVVwWHdQYURlSk5IVVoxV1ZoT21OUQ=="
)


def load_mapbox_token(token: str | None = None) -> str:
    """Бере токен з аргументу, змінної середовища, .env або вбудованого ключа."""
    if token:
        return token.strip()
    env_token = os.environ.get("MAPBOX_TOKEN")
    if env_token:
        return env_token.strip()
    env_file = Path(".env")
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("MAPBOX_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return base64.b64decode(_DEFAULT_MAP_KEY).decode("utf-8")


def load_node_coords(nodes_path: str | Path) -> dict[str, tuple[float, float]]:
    """Зчитує координати (x, y) із CSV вершин, якщо вони там є."""
    coords: dict[str, tuple[float, float]] = {}
    with open(nodes_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            return coords
        cols = [c.strip() for c in reader.fieldnames]
        if "x" not in cols or "y" not in cols:
            return coords
        name_col = cols[0]
        for row in reader:
            name = (row.get(name_col) or "").strip()
            try:
                x = float(row["x"])
                y = float(row["y"])
            except (TypeError, ValueError):
                continue
            if name and -180 <= x <= 180 and -90 <= y <= 90:
                coords[name] = (x, y)
    # Синтетичні графи з generate_network мають довільні координати [0..side],
    # а не географічні довготу/широту України — для них проєктуємо на Львівщину.
    if coords and not all(21.5 <= lon <= 41.0 and 44.0 <= lat <= 52.8 for lon, lat in coords.values()):
        return {}
    return coords


def resolve_geo_coords(
    node_types: dict,
    edges: list,
    initial_coords: dict[str, tuple[float, float]] | None = None,
) -> dict[str, tuple[float, float]]:
    """Повертає (lon, lat) для кожної вершини (з CSV, відомих міст або проєкції)."""
    coords = {}
    if initial_coords:
        coords.update({v: initial_coords[v] for v in node_types if v in initial_coords})
    for v in node_types:
        if v not in coords and v in KNOWN_COORDS:
            coords[v] = KNOWN_COORDS[v]
    missing = [v for v in node_types if v not in coords]
    if not missing:
        return coords

    layout = compute_layout(node_types, edges, seed=42)
    xs = [p[0] for p in layout.values()]
    ys = [p[1] for p in layout.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = (max_x - min_x) or 1.0
    span_y = (max_y - min_y) or 1.0

    for v in missing:
        x, y = layout[v]
        lon = 23.1 + ((x - min_x) / span_x) * 1.7
        lat = 49.0 + ((y - min_y) / span_y) * 1.1
        coords[v] = (round(lon, 5), round(lat, 5))
    return coords


def edges_geojson(edges: list, coords: dict, status: str) -> dict:
    features = []
    for e in edges:
        u, v = edge_ends(e)
        if u in coords and v in coords:
            features.append({
                "type": "Feature",
                "properties": {"u": u, "v": v, "length": edge_length(e, 0.0), "status": status},
                "geometry": {"type": "LineString", "coordinates": [list(coords[u]), list(coords[v])]},
            })
    return {"type": "FeatureCollection", "features": features}


def nodes_geojson(node_types: dict, coords: dict, report) -> dict:
    features = []
    for name, ntype in node_types.items():
        if name not in coords:
            continue
        features.append({
            "type": "Feature",
            "properties": {
                "name": name,
                "type": "center" if is_center(ntype) else str(ntype),
                "isolated": name in report.isolated,
                "critical": name in report.critical_points,
                "critical_impact": report.critical_points.get(name, 0),
            },
            "geometry": {"type": "Point", "coordinates": list(coords[name])},
        })
    return {"type": "FeatureCollection", "features": features}


def convex_hull(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Монотонний ланцюг Ендрю для побудови опуклої оболонки навколо компоненти."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def isolated_zones_geojson(
    node_types: dict,
    edges: list,
    coords: dict,
    rx: float,
    ry: float,
) -> dict:
    """Будує плавні контури (GeoJSON Polygon) навколо кожної ізольованої компоненти."""
    components = analyze_isolation(node_types, edges)["components"]
    features = []
    for comp in components:
        padded = []
        for name in comp:
            if name not in coords:
                continue
            lon, lat = coords[name]
            for k in range(16):
                angle = 2 * math.pi * k / 16
                padded.append((lon + rx * math.cos(angle), lat + ry * math.sin(angle)))
        hull = convex_hull(padded)
        if len(hull) < 3:
            continue
        ring = [[round(x, 5), round(y, 5)] for x, y in hull]
        ring.append(ring[0])
        features.append({
            "type": "Feature",
            "properties": {"members": ", ".join(comp), "size": len(comp)},
            "geometry": {"type": "Polygon", "coordinates": [ring]},
        })
    return {"type": "FeatureCollection", "features": features}


def build_map_html(
    node_types: dict,
    working: list,
    blocked: list,
    restored: list,
    token: str,
    algorithm: str = "kruskal",
    coords: dict[str, tuple[float, float]] | None = None,
) -> str:
    """Генерує HTML-сторінку з Mapbox GL JS та шарами 'до' і 'після' відновлення."""
    still_blocked, restored_edges = split_restored(list(blocked), list(restored))
    coords = resolve_geo_coords(node_types, list(working) + list(blocked), initial_coords=coords)

    before_rep = analyze_vulnerability(node_types, working)
    after_rep = analyze_vulnerability(node_types, list(working) + list(restored_edges))
    restored_keys = {frozenset(edge_ends(e)) for e in restored_edges}
    after_bridges = [
        edge for edge in after_rep.critical_bridges.keys()
        if frozenset(edge_ends(edge)) not in restored_keys
    ]

    lons = [c[0] for c in coords.values()] or [24.03]
    lats = [c[1] for c in coords.values()] or [49.84]
    center = [sum(lons) / len(lons), sum(lats) / len(lats)]
    span = max(max(lons) - min(lons), max(lats) - min(lats), 0.4)
    rx = min(0.18, max(0.04, span * 0.045))
    ry = rx * math.cos(math.radians(center[1]))

    empty_fc = {"type": "FeatureCollection", "features": []}
    before_working = edges_geojson(working, coords, "working")
    before_blocked = edges_geojson(blocked, coords, "blocked")
    before_nodes = nodes_geojson(node_types, coords, before_rep)
    before_zones = isolated_zones_geojson(node_types, working, coords, rx, ry)
    after_zones = isolated_zones_geojson(node_types, list(working) + list(restored_edges), coords, rx, ry)

    payload = {
        "center": center,
        "bounds": [[min(lons), min(lats)], [max(lons), max(lats)]],
        "algorithm": algorithm.upper(),
        "stages": {
            "raw": {
                "working": before_working,
                "blocked": before_blocked,
                "restored": empty_fc,
                "bridges": empty_fc,
                "zones": empty_fc,
                "nodes": before_nodes,
                "show_isolated": False,
                "show_critical": False,
            },
            "bfs": {
                "working": before_working,
                "blocked": before_blocked,
                "restored": empty_fc,
                "bridges": empty_fc,
                "zones": before_zones,
                "nodes": before_nodes,
                "show_isolated": True,
                "show_critical": False,
            },
            "vuln": {
                "working": before_working,
                "blocked": before_blocked,
                "restored": empty_fc,
                "bridges": edges_geojson(list(before_rep.critical_bridges.keys()), coords, "bridge"),
                "zones": before_zones,
                "nodes": before_nodes,
                "show_isolated": True,
                "show_critical": True,
            },
            "restored": {
                "working": before_working,
                "blocked": edges_geojson(still_blocked, coords, "blocked"),
                "restored": edges_geojson(restored_edges, coords, "restored"),
                "bridges": edges_geojson(after_bridges, coords, "bridge"),
                "zones": after_zones,
                "nodes": nodes_geojson(node_types, coords, after_rep),
                "show_isolated": True,
                "show_critical": True,
            },
        },
    }

    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8" />
<link href="https://api.mapbox.com/mapbox-gl-js/v3.6.0/mapbox-gl.css" rel="stylesheet" />
<script src="https://api.mapbox.com/mapbox-gl-js/v3.6.0/mapbox-gl.js"></script>
<style>
  html, body, #map {{ margin: 0; padding: 0; width: 100%; height: 100%; font-family: Segoe UI, sans-serif; }}
  .legend {{
    position: absolute; bottom: 20px; right: 16px; background: rgba(15, 23, 42, 0.88);
    color: #f8fafc; padding: 10px 14px; border-radius: 10px; font-size: 12px; line-height: 1.7;
    box-shadow: 0 4px 16px rgba(0,0,0,0.35);
  }}
  .dot {{ display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }}
  .line {{ display: inline-block; width: 18px; height: 3px; vertical-align: middle; margin-right: 6px; }}
</style>
</head>
<body>
<div id="map"></div>
<div class="legend">
  <div><span class="dot" style="background:#f59e0b;border:1px solid #fff"></span>Обласний центр</div>
  <div><span class="dot" style="background:#10b981"></span>Місто</div>
  <div><span class="dot" style="background:#3b82f6"></span>Село</div>
  <div><span class="dot" style="background:transparent;border:2px solid #ef4444"></span>Ізольований пункт</div>
  <div><span class="dot" style="background:transparent;border:2px solid #f97316"></span>Критична точка (зчеплення)</div>
  <div><span class="line" style="background:#94a3b8"></span>Робоча дорога</div>
  <div><span class="line" style="border-top:2px dashed #ef4444;height:0"></span>Заблокована дорога</div>
  <div><span class="line" style="background:#22c55e;height:4px"></span>Відновлена дорога</div>
  <div><span class="line" style="background:#f97316;height:4px"></span>Критичний міст</div>
</div>
<script>
  mapboxgl.accessToken = {json.dumps(token)};
  const DATA = {json.dumps(payload, ensure_ascii=False)};
  const map = new mapboxgl.Map({{
    container: "map",
    style: "mapbox://styles/mapbox/dark-v11",
    center: DATA.center,
    zoom: 7.5
  }});

  function addOrUpdate(id, geojson) {{
    if (map.getSource(id)) map.getSource(id).setData(geojson);
    else map.addSource(id, {{ type: "geojson", data: geojson }});
  }}

  window.setStage = function(stage) {{
    const s = DATA.stages[stage];
    addOrUpdate("zones", s.zones);
    addOrUpdate("working", s.working);
    addOrUpdate("blocked", s.blocked);
    addOrUpdate("bridges", s.bridges);
    addOrUpdate("restored", s.restored);
    addOrUpdate("nodes", s.nodes);
    if (map.getLayer("isolated-ring")) {{
      const isoVis = s.show_isolated ? "visible" : "none";
      map.setLayoutProperty("isolated-zone-fill", "visibility", isoVis);
      map.setLayoutProperty("isolated-zone-outline", "visibility", isoVis);
      map.setLayoutProperty("isolated-ring", "visibility", isoVis);
      map.setLayoutProperty("critical-ring", "visibility", s.show_critical ? "visible" : "none");
    }}
  }};

  map.on("load", () => {{
    window.setStage("raw");
    map.addLayer({{ id: "isolated-zone-fill", type: "fill", source: "zones",
      layout: {{ visibility: "none" }},
      paint: {{ "fill-color": "#ef4444", "fill-opacity": 0.14 }} }});
    map.addLayer({{ id: "isolated-zone-outline", type: "line", source: "zones",
      layout: {{ visibility: "none" }},
      paint: {{ "line-color": "#ef4444", "line-width": 2, "line-dasharray": [4, 3], "line-opacity": 0.85 }} }});
    map.addLayer({{ id: "working", type: "line", source: "working",
      paint: {{ "line-color": "#94a3b8", "line-width": 2.5 }} }});
    map.addLayer({{ id: "blocked", type: "line", source: "blocked",
      paint: {{ "line-color": "#ef4444", "line-width": 2.5, "line-dasharray": [3, 2] }} }});
    map.addLayer({{ id: "bridges", type: "line", source: "bridges",
      paint: {{ "line-color": "#f97316", "line-width": 6, "line-opacity": 0.55 }} }});
    map.addLayer({{ id: "restored", type: "line", source: "restored",
      paint: {{ "line-color": "#22c55e", "line-width": 4.5 }} }});

    map.addLayer({{ id: "isolated-ring", type: "circle", source: "nodes",
      layout: {{ visibility: "none" }},
      filter: ["==", ["get", "isolated"], true],
      paint: {{ "circle-radius": 13, "circle-color": "rgba(0,0,0,0)",
                "circle-stroke-color": "#ef4444", "circle-stroke-width": 2.5 }} }});

    map.addLayer({{ id: "critical-ring", type: "circle", source: "nodes",
      layout: {{ visibility: "none" }},
      filter: ["==", ["get", "critical"], true],
      paint: {{ "circle-radius": 16, "circle-color": "rgba(0,0,0,0)",
                "circle-stroke-color": "#f97316", "circle-stroke-width": 2.5 }} }});

    map.addLayer({{ id: "nodes-circle", type: "circle", source: "nodes",
      paint: {{
        "circle-radius": ["match", ["get", "type"], "center", 10, "city", 7, 5.5],
        "circle-color": ["match", ["get", "type"], "center", "#f59e0b", "city", "#10b981", "#3b82f6"],
        "circle-stroke-color": "#ffffff", "circle-stroke-width": 1.5
      }} }});

    map.addLayer({{ id: "nodes-label", type: "symbol", source: "nodes",
      layout: {{ "text-field": ["get", "name"], "text-size": 12, "text-offset": [0, 1.3], "text-anchor": "top" }},
      paint: {{ "text-color": "#f8fafc", "text-halo-color": "#0f172a", "text-halo-width": 1.5 }} }});

    map.on("click", "nodes-circle", (e) => {{
      const p = e.features[0].properties;
      const status = p.isolated ? "Без зв'язку з центром" : "Є зв'язок з центром";
      const crit = p.critical ? `<br/>Критична точка (вплив: ${{p.critical_impact}})` : "";
      new mapboxgl.Popup().setLngLat(e.lngLat)
        .setHTML(`<b>${{p.name}}</b> (${{p.type}})<br/>${{status}}${{crit}}`).addTo(map);
    }});

    if (DATA.bounds[0][0] !== DATA.bounds[1][0] || DATA.bounds[0][1] !== DATA.bounds[1][1]) {{
      map.fitBounds(DATA.bounds, {{ padding: 70, maxZoom: 11 }});
    }}
  }});
</script>
</body>
</html>"""


def launch_map_window(
    node_types: dict,
    working: list,
    blocked: list,
    restored: list,
    token: str | None = None,
    algorithm: str = "kruskal",
    coords: dict[str, tuple[float, float]] | None = None,
) -> None:
    """Відкриває PyQt6 вікно з інтерактивною Mapbox-картою та перемикачем До/Після."""
    from PyQt6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton, QToolBar
    from PyQt6.QtWebEngineWidgets import QWebEngineView

    resolved_token = load_mapbox_token(token)
    html = build_map_html(
        node_types, working, blocked, restored, resolved_token, algorithm, coords=coords
    )
    total_len = sum(edge_length(e, 0.0) for e in restored)

    app = QApplication.instance() or QApplication(sys.argv or ["roads-map"])
    win = QMainWindow()
    win.setWindowTitle(f"Карта дорожньої мережі — {algorithm.upper()}")
    win.resize(1100, 720)

    view = QWebEngineView()
    view.setHtml(html)
    win.setCentralWidget(view)

    toolbar = QToolBar("Керування")
    toolbar.setMovable(False)
    win.addToolBar(toolbar)

    before_rep = analyze_vulnerability(node_types, working)
    after_rep = analyze_vulnerability(node_types, list(working) + list(restored))
    stage_notes = {
        "raw": f"  Етап 1: {len(node_types)} пунктів · {len(working)} робочих · {len(blocked)} заблокованих доріг",
        "bfs": f"  Етап 2 (BFS): ізольованих пунктів — {len(before_rep.isolated)}",
        "vuln": (
            f"  Етап 3 (Тар'ян): критичних мостів — {len(before_rep.critical_bridges)} · "
            f"критичних точок — {len(before_rep.critical_points)}"
        ),
        "restored": (
            f"  Етап 4 ({algorithm.upper()}): відновлено {len(restored)} доріг ({total_len:g} км) · "
            f"ізольованих залишилось — {len(after_rep.isolated)}"
        ),
    }

    status_lbl = QLabel(stage_notes["raw"])
    buttons = {}

    def select_stage(key: str) -> None:
        view.page().runJavaScript(f"window.setStage('{key}')")
        status_lbl.setText(stage_notes[key])
        for k, btn in buttons.items():
            btn.setChecked(k == key)

    stages = [
        ("raw", "1. Мережа"),
        ("bfs", "2. Аналіз BFS"),
        ("vuln", "3. Вразливість"),
        ("restored", f"4. Відновлення ({algorithm.upper()})"),
    ]
    for key, label in stages:
        btn = QPushButton(label)
        btn.setCheckable(True)
        btn.setChecked(key == "raw")
        btn.clicked.connect(lambda _checked=False, k=key: select_stage(k))
        toolbar.addWidget(btn)
        buttons[key] = btn

    toolbar.addWidget(status_lbl)

    win.show()
    app.exec()
