# AI PR Reviewer

**Don't just flag a regression. Reproduce it.**

An experimental, local-first Java PR verification engine designed to turn review hypotheses into reproducible behavioral evidence.

> [Read the local evaluation](EVALUATION.md) and [Medium outline](ARTICLE_OUTLINE.md). The pilot compares two prompts on ten synthetic Java changes and replays trusted fixture checks. General PR replay, isolation and production integration remain on the roadmap.

## Why this project exists

AI reviewers are useful at finding suspicious changes. A plausible comment, however, is not the same as an observed regression. This project explores a narrower problem: can the same trusted behavioral check pass on the base revision and fail on the proposed change?

The goal is to complement existing reviewers, not replace them. A hypothesis can come from a human, another review tool, or an optional AI adapter. The evidence format and replay engine are independent of the model.

## Example (illustrative, not actual tool output)

A retry refactor may cause a duplicate payment.

| Check | Base | PR head |
| --- | --- | --- |
| Submit the same idempotency key twice | One charge | Two charges |
| Expected assertion | Pass | Fail |

Outcome: **observed regression**, if the same approved check reproduces the result in both environments. The evidence bundle should identify the exact commits, check digest, inputs, runtime, sanitized results, and reproduction instructions.

A passing check does not establish that the PR is safe; it only means that this particular failure was not reproduced.

## Proposed workflow

```mermaid
flowchart TD
    A[Human or AI review hypothesis] --> B[Approved behavioral check]
    B --> C[Replay on base revision]
    B --> D[Replay on PR head]
    C --> E[Compare observed outcomes]
    D --> E
    E --> F[Versioned evidence bundle]
    F --> G[Human review]
```

### Planned outcomes

- **Observed regression:** base passes, head fails the same assertion.
- **Not reproduced:** both pass.
- **Pre-existing failure or incompatible check:** both fail.
- **Observed improvement:** base fails, head passes.
- **Inconclusive:** build error, timeout, nondeterminism, unsupported execution or invalid evidence.

## Initial scope

- Java 21, Maven and JUnit 5; start with small backend projects.
- Idempotency, tenant authorization, concurrency and API compatibility checks.
- Local-first differential replay of trusted checks, with isolated execution required before running arbitrary PR code.
- Reviewer-neutral hypothesis and evidence formats; no API key needed for the offline demo.
- Optional AI-assisted check proposals, explicitly approved before execution.
- Quality evaluation comparing hypothesis-only findings with evidence-gated outcomes, including missed regressions and abstentions.

## Implementation roadmap

1. [Differential replay engine](https://github.com/Avi1405/ai-pr-reviewer/issues/1)
2. [Hypothesis adapters and evaluation](https://github.com/Avi1405/ai-pr-reviewer/issues/2)
3. [Execution isolation and evidence integrity](https://github.com/Avi1405/ai-pr-reviewer/issues/3)
4. [Reproducible demo and release preparation](https://github.com/Avi1405/ai-pr-reviewer/issues/4)

## Boundaries

No automatic PR posting, generic review summaries, hosted dashboard or marketplace integration in the first release. Untrusted code must never run directly on the host. Sandbox execution and behavioral tests have limitations: they do not prove full program correctness or guarantee adversarial security.

The first milestone is a reproducible before/after demonstration with honest evaluation results, not a claim to outperform existing tools.
