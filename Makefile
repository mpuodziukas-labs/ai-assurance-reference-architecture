.PHONY: test mutants

test:
	python3 -m pytest -q

mutants:
	python3 scripts/mutants.py

.PHONY: selftest
selftest: mutants  ## planted-bug run: every planted bug must be caught
