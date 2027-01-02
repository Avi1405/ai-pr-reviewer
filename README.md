# InvariantGate

**Don't just flag a regression. Reproduce it.**

InvariantGate runs the same trusted Java check on two versions of a change and compares what happened. The pilot runs locally in the `ai-pr-reviewer` repository.

> **Available today** · Ten synthetic Java cases, a wallet demo and a recorded comparison of two AI review prompts.
>
> **Out of scope today** · Arbitrary PR execution, automatic GitHub comments, approvals and merges. A human decides what to ship.

## Try the wallet demo

From the repository root, use Python 3.11+ and a JDK with `java` and `javac` on PATH that supports `--release 21`. No pip packages, model, account or API key are needed.

```sh
python3 -B evaluation/demo.py
```

The [wallet change](evaluation/cases/08.txt) converts dollars to an integer before multiplying by 100. Watch what happens to **$19.99**.

| Observation | Base | Head |
| --- | ---: | ---: |
| Balance in cents | 1,999 | 1,900 |
| Legacy `wallet_id` column present | Yes | No |
| Check | PASS | FAIL |

Both AI prompts missed the 99-cent loss. The failed head check is expected. The demo exits successfully when it reproduces both seeded changes.

## What the pilot found

Both prompts detected **2 of 5 critical issues**. The generic prompt raised 7 distinct false positives and the risk-aware prompt raised 10. The checks ran independently. Neither prompt saw their results.

[Reproduce the pilot in three commands](EVALUATION.md#reproduce-the-pilot-in-three-commands) · [Review the evidence](evaluation/results/replay.json) · [Read the article outline](ARTICLE_OUTLINE.md)

## How replay works

```mermaid
flowchart TD
    A["Review hypothesis"] --> B["Human-approved check"]
    B --> C["Run on base"]
    B --> D["Run on head"]
    C --> E["Compare observations"]
    D --> E
    E --> F["Evidence for human review"]
```

A passing base and failing head indicate an **observed regression** for this check. Two passes mean the failure was **not reproduced**. Two failures may indicate an existing problem or an incompatible check. A failing base and passing head indicate an improvement. A build error, timeout or inconsistent repeat is inconclusive.

Only run reviewed, bundled fixtures. Temporary directories do not isolate untrusted code. [Security boundaries](SECURITY.md) · [Contributing](CONTRIBUTING.md)

## Roadmap

1. [Validate deterministic retry safety and compare with plain JUnit (#5)](https://github.com/Avi1405/ai-pr-reviewer/issues/5).
2. After maintainer approval, [build the replay CLI (#1)](https://github.com/Avi1405/ai-pr-reviewer/issues/1) and [validate isolation and evidence integrity (#3)](https://github.com/Avi1405/ai-pr-reviewer/issues/3).
3. [Prepare a reviewed v0.1 release (#4)](https://github.com/Avi1405/ai-pr-reviewer/issues/4). [Optional AI hypothesis import (#2)](https://github.com/Avi1405/ai-pr-reviewer/issues/2) is deferred until after v0.1.

## License

[MIT License](LICENSE) · Copyright © 2027 Avi1405
