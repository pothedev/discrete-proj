import csv
import tempfile
from pathlib import Path

from roads.generator import generate_network, generate_real_network, write_csv
from roads.vulnerability import CENTER, analyze_vulnerability


def test_generate_network_basic_properties():
    net = generate_network(100, blocked_ratio=0.25, extra_ratio=0.3, seed=42)
    assert len(net.node_types) == 100
    assert len(net.coords) == 100
    assert any(t == CENTER for t in net.node_types.values())

    total_edges = len(net.working) + len(net.blocked)
    assert total_edges >= 99
    assert len(net.blocked) == round(0.25 * total_edges)


def test_generate_network_fully_connected_when_zero_blocked():
    net = generate_network(80, blocked_ratio=0.0, extra_ratio=0.2, seed=7)
    assert net.blocked == []
    report = analyze_vulnerability(net.node_types, net.working)
    assert report["isolated"] == set()


def test_generate_network_invalid_args():
    for kwargs in (
        {"n": 0},
        {"n": 10, "blocked_ratio": -0.1},
        {"n": 10, "blocked_ratio": 1.2},
    ):
        try:
            generate_network(**kwargs)
            raise AssertionError(f"Expected ValueError for {kwargs}")
        except ValueError:
            pass


def test_write_csv_roundtrip():
    net = generate_network(25, blocked_ratio=0.2, seed=3)
    with tempfile.TemporaryDirectory() as tmp:
        nodes_path = Path(tmp) / "nodes.csv"
        edges_path = Path(tmp) / "edges.csv"
        write_csv(net, nodes_path, edges_path)

        with open(nodes_path, encoding="utf-8") as f:
            node_rows = list(csv.DictReader(f))
        with open(edges_path, encoding="utf-8") as f:
            edge_rows = list(csv.DictReader(f))

        assert len(node_rows) == 25
        assert len(edge_rows) == len(net.working) + len(net.blocked)
        assert {"id", "type", "x", "y"}.issubset(node_rows[0].keys())
        assert {"from", "to", "length", "status"}.issubset(edge_rows[0].keys())


def test_generate_real_network_from_catalog():
    net = generate_real_network(30, blocked_ratio=0.3, extra_ratio=0.3, seed=7)
    assert len(net.node_types) == 30
    assert any(t == CENTER for t in net.node_types.values())
    total_edges = len(net.working) + len(net.blocked)
    assert total_edges >= 29
    assert len(net.blocked) == round(0.3 * total_edges)
    # Real Ukrainian coordinates (lon 22..41, lat 44..53)
    for lon, lat in net.coords.values():
        assert 22.0 <= lon <= 41.0 and 44.0 <= lat <= 53.0


def test_generate_large_network_20k():
    net = generate_network(20_000, blocked_ratio=0.2, extra_ratio=0.2, seed=11)
    assert len(net.node_types) == 20_000
    assert len(net.working) + len(net.blocked) >= 19_999
