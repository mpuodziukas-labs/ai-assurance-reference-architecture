"""Document checks: the design tables agree with each other and the linter bites."""
import glob
import importlib.util
import os
import re
import shutil

import pytest
import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("arch_lint", os.path.join(ROOT, "scripts", "arch-lint.py"))
lint = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lint)


def read(rel, root=ROOT):
    with open(os.path.join(root, rel), encoding="utf-8") as fh:
        return fh.read()


def write(rel, text, root):
    with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
        fh.write(text)


@pytest.fixture
def tree(tmp_path):
    root = str(tmp_path / "t")
    os.makedirs(root + "/adr")
    shutil.copy(os.path.join(ROOT, "ARCHITECTURE.md"), root)
    for f in glob.glob(os.path.join(ROOT, "adr", "*.md")):
        shutil.copy(f, root + "/adr")
    return root


def findings(root):
    return lint.lint_adrs(root) + lint.lint_architecture(root)


def test_live_tree_is_clean():
    assert findings(ROOT) == []


def test_component_table_has_sixteen_distinct_allowed_repos():
    head, rows = lint.component_rows(read("ARCHITECTURE.md"))
    ri = head.index("repo")
    repos = [r[ri].strip("`") for r in rows]
    assert len(repos) == 16
    assert set(repos) == lint.ALLOWED


def test_exactly_one_fail_open_row():
    head, rows = lint.component_rows(read("ARCHITECTURE.md"))
    pi = head.index("posture")
    assert [r[pi] for r in rows].count("fail-open") == 1


def test_boundary_legend_matches_component_table():
    text = read("ARCHITECTURE.md")
    legend = set(re.findall(r"^\| (TB\d+) \|", text, re.M))
    head, rows = lint.component_rows(text)
    bi = head.index("boundary")
    used = set()
    for r in rows:
        used |= set(re.findall(r"TB\d+", r[bi]))
    assert len(legend) == 8
    assert legend == used


def test_cited_adrs_exist_and_numbering_is_contiguous():
    nums = sorted(int(os.path.basename(p)[:4]) for p in glob.glob(ROOT + "/adr/[0-9][0-9][0-9][0-9]-*.md"))
    assert nums == list(range(1, len(nums) + 1))
    cited = {int(n) for n in re.findall(r"ADR (\d{4})", read("ARCHITECTURE.md"))}
    assert cited and cited <= set(nums)


def test_paths_named_in_readme_exist():
    paths = re.findall(r"`((?:[\w-]+/)+[\w.-]*|[\w-]+\.md)`", read("README.md"))
    paths = [p for p in paths if not p.startswith("github.com") and " " not in p]
    assert paths
    missing = [p for p in paths if not os.path.exists(os.path.join(ROOT, p))]
    assert missing == []


def test_example_params_parse_and_compute():
    sys_path = os.path.join(ROOT, "capacity")
    spec = importlib.util.spec_from_file_location("cm", os.path.join(sys_path, "cost_model.py"))
    cm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cm)
    params = yaml.safe_load(read("capacity/example.yaml"))
    assert cm.compute(params)


def test_linter_rejects_adr_missing_section(tree):
    p = sorted(glob.glob(tree + "/adr/*.md"))[0]
    write("adr/" + os.path.basename(p), read("adr/" + os.path.basename(p), tree).replace("## Trade-offs", "## Tradeoffs"), tree)
    assert any("missing section 'Trade-offs'" in e for e in findings(tree))


def test_linter_rejects_unknown_repo(tree):
    write("ARCHITECTURE.md", read("ARCHITECTURE.md", tree).replace("`taint-flow-guard`", "`bogus-repo`"), tree)
    assert any("bogus-repo" in e for e in findings(tree))


def test_linter_rejects_dropped_boundary_row(tree):
    text = read("ARCHITECTURE.md", tree)
    kept = [l for l in text.splitlines() if "`llm-adversarial-gate`" not in l]
    write("ARCHITECTURE.md", "\n".join(kept) + "\n", tree)
    assert any("TB1" in e and "not in the component table" in e for e in findings(tree))


def test_linter_rejects_bad_posture(tree):
    text = read("ARCHITECTURE.md", tree)
    write("ARCHITECTURE.md", text.replace("| fail-closed |", "| maybe |", 1), tree)
    assert any("posture" in e for e in findings(tree))


def test_linter_rejects_unknown_node_id(tree):
    text = read("ARCHITECTURE.md", tree)
    mutated = text.replace('U["User input"] --> IG\n', 'U["User input"] --> NOPE\n', 1)
    assert mutated != text
    write("ARCHITECTURE.md", mutated, tree)
    assert any("unknown node id 'NOPE'" in e for e in findings(tree))
