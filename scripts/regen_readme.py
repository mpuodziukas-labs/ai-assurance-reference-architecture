"""Rewrite the README demo output block and the caught cell from a fresh run of scripts/planted-demo.sh."""
import re
import subprocess
import sys

README = "README.md"


def main():
    run = subprocess.run(["bash", "scripts/planted-demo.sh"], capture_output=True, text=True)
    if run.returncode != 1:
        sys.exit("planted demo should exit 1, got %d" % run.returncode)
    last = [l for l in (run.stdout + run.stderr).splitlines() if l.strip()][-1]
    text = open(README, encoding="utf-8").read()
    new, n1 = re.subn(r"(\| expect \|\n(?:\|.*\|\n)+\n```text\n).*?(\n```)", lambda m: m.group(1) + last + m.group(2), text, count=1, flags=re.S)
    new, n2 = re.subn(r"(\| caught \| limit \|\n\|---\|---\|\n\| )[^|]*( \|)", lambda m: m.group(1) + last.replace("'", "") + m.group(2), new, count=1)
    if n1 != 1 or n2 != 1:
        sys.exit("README demo block or caught row not found")
    open(README, "w", encoding="utf-8").write(new)


if __name__ == "__main__":
    main()
