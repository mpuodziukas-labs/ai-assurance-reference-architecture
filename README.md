# AI assurance reference architecture

[![CI](https://github.com/mpuodziukas-labs/ai-assurance-reference-architecture/actions/workflows/ci.yml/badge.svg)](https://github.com/mpuodziukas-labs/ai-assurance-reference-architecture/actions/workflows/ci.yml)

<!-- if-then:begin sha=94fe580a -->
Rejects a design whose component table names a repository the design does not contain.

| if | then | expect |
|---|---|---|
| you want to see a planted unknown repository in the component table rejected | run `bash scripts/planted-demo.sh` | exit 1, last lines below |

```text
FAIL: row 'Taint flow check' names unknown repo 'bogus-repo'
```

| caught | limit |
|---|---|
| FAIL: row Taint flow check names unknown repo bogus-repo | Checks structure (sections, repository names, diagrams, boundaries), not whether the design suits your system. |

Exit 1 here is the gate holding this repo's own planted cases. It does not grade any other result.
<!-- if-then:end -->

Shows: AI systems architecture. A reference design for shipping one LLM feature safely, composed from public repositories under `github.com/mpuodziukas-labs/`. It has runnable checks on the parts that live in this repository.

The design answers one question about each way an LLM feature can hurt you. The ways are hostile input, planted instructions in documents, an unapproved tool call, and data sent to the wrong destination. They also include an invented number in an answer, a bad release, and a tampered audit trail. For each way, which small, testable component stops it, and what does it do when it breaks?

## Request path

Each box is one public repository; each TB is a trust boundary. The release path and the tool-call sequence are in `ARCHITECTURE.md`.

```mermaid
flowchart LR
  U["User input"] --> IG
  subgraph TB1["TB1 input"]
    IG["Input gate"]
  end
  IG --> DB
  subgraph TB4["TB4 inference destination"]
    DB["Data boundary decision"]
    ER["Egress router"]
    LOC["Local inference"]
    HOST["Hosted inference"]
  end
  DB --> ER
  ER --> LOC
  ER --> HOST
  LOC --> AG
  HOST --> AG
  DOC["Retrieved documents and tool output"] --> CF
  subgraph TB2["TB2 context"]
    CF["Context firewall"]
    MS["Manifest scan"]
  end
  MS --> CF
  CF --> AG["Agent plan"]
  AG --> TF
  subgraph TB3["TB3 tool call"]
    TF["Taint flow check"]
    PA["Pre-action authorization"]
    TL["Tool"]
    AT["Attested result check"]
  end
  TF --> PA
  PA --> TL
  TL --> AT
  AT --> AG
  AG --> GR
  subgraph TB5["TB5 output"]
    GR["Groundedness gate"]
  end
  GR --> OUT["Response"]
  AG -.-> TR
  subgraph TB8["TB8 evidence"]
    TR["Trace receipts"]
  end
```

## Quickstart

```sh
make test
```

## What is here

- `ARCHITECTURE.md`: diagrams for the request path, the release path and one tool call; eight trust boundaries. It also holds one table. The table maps each component to its repository, what it enforces, its failure mode, and whether it is wired fail-open or fail-closed.
- `adr/`: eight decision records (status, context, decision, alternatives considered, consequences, trade-offs).
- `capacity/`: a deterministic token, cost and latency model driven by a YAML file. Prices are inputs you supply.
- `orchestrator/`: a small director and executor orchestrator over mock agents, with token budgets and disjoint file lanes. A verifier rejects a lane that overspends or touches another lane's files.
- `scripts/arch-lint.py` and `scripts/verify.sh`: the checks that keep the documents and code honest.

## Run it in 60 seconds

```
python3 -m pip install pytest pyyaml
bash scripts/verify.sh
bash scripts/verify.sh --selftest
```

`verify.sh` runs the tests, lints the architecture document and ADRs, and runs the orchestrator demo. It runs the cost model on the example twice and requires byte-identical output. It prints `GREEN` only if all of them pass. `--selftest` plants one clean control and four defects. The defects are an ADR missing a section and an unknown repository in the table. They are also a budget breach that is accepted and a negative cache rate that is accepted. It prints `selftest 5/5` only if each defect is caught and the control passes.

Cost model on its own:

```
python3 capacity/cost_model.py capacity/example.yaml
```

## Honesty Statement

- This is a design composed from the listed repositories. It is not a deployed system and has no production results. The description of each component comes from that repository's own README.
- Prices in `capacity/example.yaml` are illustrative. Supply your own. Output numbers are only as good as your inputs.
- The orchestrator uses mock agents. It shows the control logic (budgets, lane ownership, re-verification), not the quality of any real agent.
- No framework certification or legal compliance is claimed.

## Limitations

- The check covers the structure of the architecture document: sections, known repository names, balanced diagrams, and boundaries present in the table. It does not test whether the design is the right one for your system.
- The cost model uses the sum of stage p95 values as a conservative upper bound on end-to-end latency. It is not a queueing model and does not model concurrency or retries.
- Cache behavior is simplified: a hit skips the model call and has a flat per-request cost plus a fixed monthly cost.
- Each component has its own documented known gaps. Read its README before relying on it.

## License

MIT. See `LICENSE`.
