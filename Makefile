PYTHON ?= python
NODES ?= $(if $(wildcard out/nodes.csv),out/nodes.csv,data/nodes.csv)
EDGES ?= $(if $(wildcard out/edges.csv),out/edges.csv,data/edges.csv)
ALGO ?= kruskal
OUT ?= out/graph.png
N ?= 100
BLOCKED ?= 0.25
SEED ?= 7

.PHONY: help test analyze restore visualize map generate generate-real clean

help:
	@echo Available targets:
	@echo   make test          - Run all unit and integration tests
	@echo   make analyze       - Find isolated settlements (BFS)
	@echo   make restore       - Find roads to restore (ALGO=kruskal or prim)
	@echo   make visualize     - Render before/after PNGs + vulnerability report
	@echo   make map           - Open interactive PyQt6 + Mapbox map
	@echo   make generate      - Generate random CSV network (N=100, BLOCKED=0.25, SEED=7)
	@echo   make generate-real - Generate network from real Ukrainian cities (N=35, BLOCKED=0.35)
	@echo   make clean         - Remove generated output files

test:
	$(PYTHON) -c "import sys; sys.path[:0] = ['src', 'tests', 'src/roads']; [([f() for k, f in vars(__import__(m)).items() if k.startswith('test_')], print(m, 'OK')) for m in ('test_graph','test_parser','test_cli','test_isolation','test_kruskal','test_prim','test_vulnerability','test_generator','test_visualize','test_map_view')]"

analyze:
	$(PYTHON) -c "import sys, runpy; sys.path.insert(0, 'src'); sys.argv = ['roads.cli', 'analyze', '--nodes', '$(NODES)', '--edges', '$(EDGES)']; runpy.run_module('roads.cli', run_name='__main__')"

restore:
	$(PYTHON) -c "import sys, runpy; sys.path.insert(0, 'src'); sys.argv = ['roads.cli', 'restore', '--nodes', '$(NODES)', '--edges', '$(EDGES)', '--algorithm', '$(ALGO)']; runpy.run_module('roads.cli', run_name='__main__')"

visualize:
	$(PYTHON) -c "import sys, runpy; sys.path.insert(0, 'src'); sys.argv = ['roads.cli', 'visualize', '--nodes', '$(NODES)', '--edges', '$(EDGES)', '--output', '$(OUT)', '--algorithm', '$(ALGO)']; runpy.run_module('roads.cli', run_name='__main__')"

map:
	$(PYTHON) -c "import sys, runpy; sys.path.insert(0, 'src'); sys.argv = ['roads.cli', 'map', '--nodes', '$(NODES)', '--edges', '$(EDGES)', '--algorithm', '$(ALGO)']; runpy.run_module('roads.cli', run_name='__main__')"

generate:
	$(PYTHON) -c "import sys, runpy; sys.path.insert(0, 'src'); sys.argv = ['roads.generator', '-n', '$(N)', '--blocked', '$(BLOCKED)', '--seed', '$(SEED)', '--nodes', 'out/nodes.csv', '--edges', 'out/edges.csv']; runpy.run_module('roads.generator', run_name='__main__')"

generate-real:
	$(PYTHON) -c "import sys, runpy; sys.path.insert(0, 'src'); sys.argv = ['roads.generator', '--real', '-n', '$(N)', '--blocked', '$(BLOCKED)', '--seed', '$(SEED)', '--nodes', 'out/nodes.csv', '--edges', 'out/edges.csv']; runpy.run_module('roads.generator', run_name='__main__')"

clean:
	$(PYTHON) -c "import shutil; shutil.rmtree('out', ignore_errors=True)"
