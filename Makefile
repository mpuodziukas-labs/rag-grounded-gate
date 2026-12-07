PYTHON ?= python3

.PHONY: test mutants regen

# Selftest (asserts its own count) plus every fixture row. Offline, stdlib only.
test:
	$(PYTHON) rag-grounded-gate --selftest
	bash REPRO.sh

# Plant breaks in a copy of the gate; the selftest plus fixtures must catch each one.
mutants:
	$(PYTHON) scripts/mutants.py

# Rebuild the README results block and SHA256SUMS from the code.
regen:
	$(PYTHON) scripts/regen.py
