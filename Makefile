.PHONY: test mutants

test:
	python3 -m pytest -q

mutants:
	python3 scripts/mutants.py
