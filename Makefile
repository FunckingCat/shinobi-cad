PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
SC ?= solidcraft-cli
MODEL ?= SRC/Shinobi.sc
VIEW ?= iso
export SC

.PHONY: help build check views all inspect snapshot motion
help:
	@echo 'Open SRC/Shinobi.sc in SolidCraft. Save parts and Update Links before checks.'
	@echo 'check: link and fit audit | build: STEP, DXF, 3MF and BOM | views: PNG | all: check and publish'

build:
	$(PYTHON) tools/native.py export

check views:
	$(PYTHON) tools/native.py $@

motion:
	$(PYTHON) tools/motion.py

all:
	$(PYTHON) tools/native.py all
	$(MAKE) motion

inspect:
	@mkdir -p build
	$(SC) eval "$(MODEL)" --json-out build/measure.json

snapshot:
	@mkdir -p build
	$(SC) snapshot --in "$(MODEL)" --view "$(VIEW)" --no-grid --no-axes --out build/preview.png
