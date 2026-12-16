#!/bin/bash
# Planted-failure demo for the README first screen: runs on a scratch copy or a temp file,
# never edits the tree. Expected exit code: 1.
s=$(mktemp -d "${TMPDIR:-/tmp}/it.XXXXXX") && cp -R ARCHITECTURE.md adr "$s"/ && sed '/^|/s/taint-flow-guard/bogus-repo/' ARCHITECTURE.md > "$s/ARCHITECTURE.md" && python3 scripts/arch-lint.py --root "$s"
