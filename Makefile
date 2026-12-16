.PHONY: test mutants regen

test:
	python3 -m pytest -q

mutants:
	python3 scripts/mutants.py

regen:  ## rewrite the README demo output from a fresh run
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/regen_readme.py

.PHONY: selftest
selftest: mutants  ## planted-bug run: every planted bug must be caught
