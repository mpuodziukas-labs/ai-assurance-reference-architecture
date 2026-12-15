# SPEC

What the repo shows and the command that checks it. It is a design document set with small runnable checks; nothing here is a deployed system.

| Claim | Check |
| --- | --- |
| The component table, trust boundary legend, diagrams and ADR citations agree with each other | `python3 -m pytest -q test_docs.py` |
| The architecture linter rejects a missing ADR section, an unknown repo, a dropped boundary, a bad posture and an unknown diagram node | `python3 -m pytest -q test_docs.py` |
| The cost model and the orchestrator budget checks behave as their tests state | `make test` |
| Planted single-line bugs in the linter, the director and the cost model each fail the tests | `make mutants` |
| The whole repo verifies and the selftest catches its planted defects | `bash scripts/verify.sh --selftest` |
