PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
SC ?= solidcraft-cli
STEP ?= exports/Shinobi.step
VIEW ?= iso
IMPORT_FLAGS ?=

.PHONY: help build check pdf views all inspect snapshot
help:
	@echo 'build: STEP, DXF and CSV | check: motion and clashes | pdf: fit sheets | views: PNG'
	@echo 'all: regenerate and check | inspect / snapshot: SolidCraft (STEP=... VIEW=...)'

build:
	$(PYTHON) cad/release.py
	$(PYTHON) cad/test_chassis.py

check:
	$(PYTHON) cad/check.py
	$(PYTHON) cad/check.py press
	$(PYTHON) cad/test_dock.py

pdf:
	$(PYTHON) cad/templates.py

views:
	$(PYTHON) cad/render.py
	$(PYTHON) cad/figures.py

all: build check views
	$(MAKE) pdf

inspect:
	@mkdir -p build
	$(SC) eval "$(STEP)" $(IMPORT_FLAGS) --json-out build/measure.json

snapshot:
	@mkdir -p build
	$(SC) snapshot --in "$(STEP)" --view "$(VIEW)" --no-grid --no-axes --out build/preview.png
