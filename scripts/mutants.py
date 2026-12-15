# prevents: a test suite that stays green when checker or source logic is broken
"""Plant single-line bugs in a copy of the repo; every one must fail the tests."""
import os
import shutil
import subprocess
import sys
import tempfile

MUTANTS = [
    ("scripts/arch-lint.py", "if repo not in ALLOWED:", "if False:"),
    ("scripts/arch-lint.py", "if sec not in heads:", "if False:"),
    ("scripts/arch-lint.py", "if r[pi] not in POSTURES:", "if False:"),
    ("scripts/arch-lint.py", "for tb in sorted(diagram_tbs - table_tbs):", "for tb in sorted(set()):"),
    ("scripts/arch-lint.py", "elif tok not in declared:", "elif False:"),
    ("orchestrator/director.py", "if used > lane.budget:", "if False:"),
    ("capacity/cost_model.py", "if not 0.0 <= rate <= 1.0:", "if False:"),
]


def run_tests(cwd):
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"],
                          cwd=cwd, capture_output=True, text=True).returncode


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    caught = 0
    with tempfile.TemporaryDirectory() as tmp:
        for i, (rel, old, new) in enumerate(MUTANTS):
            work = os.path.join(tmp, str(i))
            shutil.copytree(root, work, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", ".verify-out"))
            path = os.path.join(work, rel)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            if text.count(old) != 1:
                print(f"mutant {i}: anchor not found exactly once in {rel}")
                return 2
            if i == 0 and run_tests(work) != 0:
                print("baseline tests fail in the copy")
                return 2
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text.replace(old, new))
            rc = run_tests(work)
            print(f"mutant {i} {rel}: {'caught' if rc != 0 else 'SURVIVED'}")
            caught += rc != 0
    print(f"mutants {caught}/{len(MUTANTS)} caught")
    return 0 if caught == len(MUTANTS) else 1


if __name__ == "__main__":
    sys.exit(main())
