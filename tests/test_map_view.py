import tempfile
from pathlib import Path

from roads.map_view import build_map_html, load_node_coords, resolve_geo_coords


def test_resolve_geo_coords_known_and_unknown():
    node_types = {"Львів": "center", "Стрий": "city", "НевідомеСело": "village"}
    edges = [("Львів", "Стрий", 67.0), ("Стрий", "НевідомеСело", 15.0)]

    coords = resolve_geo_coords(node_types, edges)
    assert set(coords.keys()) == {"Львів", "Стрий", "НевідомеСело"}
    assert coords["Львів"] == (24.0297, 49.8397)
    lon, lat = coords["НевідомеСело"]
    assert 22.0 <= lon <= 26.0 and 48.0 <= lat <= 51.0


def test_build_map_html_contains_layers_and_cities():
    node_types = {"Львів": "center", "Стрий": "city", "Сколе": "city"}
    working = [("Львів", "Стрий", 67.0)]
    blocked = [("Стрий", "Сколе", 40.0)]
    restored = [("Стрий", "Сколе", 40.0)]

    html = build_map_html(node_types, working, blocked, restored, token="pk.test", algorithm="kruskal")
    assert "mapboxgl.Map" in html
    assert "Львів" in html
    assert "Сколе" in html
    assert "window.setStage" in html
    assert '"bfs"' in html and '"vuln"' in html and '"restored"' in html
    assert "isolated-zone-fill" in html


def test_load_node_coords_reads_xy_csv():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "nodes.csv"
        p.write_text("id,type,x,y\nКиїв,center,30.5234,50.4501\n", encoding="utf-8")
        coords = load_node_coords(p)
        assert coords == {"Київ": (30.5234, 50.4501)}
