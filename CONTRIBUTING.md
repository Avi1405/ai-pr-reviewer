# Contributing to InvariantGate

Start with [the wallet example](README.md#try-the-wallet-demo) and the [security boundary](SECURITY.md). Read unfamiliar code before running it. A changed fixture, runner or hash allowlist can execute code on your machine.

## Verify a trusted checkout

Use Python 3.11+ and a JDK supporting Java 21. The pilot uses the Python standard library. From the repository root, run the [three reproduction commands](EVALUATION.md#reproduce-the-pilot-in-three-commands). Compare fresh observations with the saved JSON. The Java runner reports a seeded regression as data. It exits nonzero for an inconclusive case.

## Propose a case

The published ten-case pilot is frozen. Keep its inputs, raw responses and marks intact. Start a new case as a proposal in `evaluation/proposals/<short-name>.txt`. The current runner ignores that directory.

1. Copy the four-section format from [case 02](evaluation/cases/02.txt). Separate the contract, Java template, independent probe and expected observation with a line containing only `---`.
2. Describe the user-visible invariant and relevant assumptions. In the Java template, prefix base-only lines with `-` and head-only lines with `+`. Use a small in-memory fake and deterministic inputs. Avoid real services, credentials, sleeps and external files.
3. Supply a probe that runs unchanged on both versions. Record the expected observation before looking at model responses. Include a clean control or explain the existing control that covers the same risk.
4. Propose gold IDs, severities and a reason for each expected failure in an accompanying Markdown file. For a clean case, explain why the invariant still holds. Identify missing tests separately from runtime failures.
5. Ask for source review before execution. Include the contract, changed lines, expected observations, limitations and any independently verified results in your PR.

For a new scored cohort, use a separate versioned directory. Register the reviewed case IDs and SHA-256 digests in its corpus, extend its gold key, size the review-ID pool to the number of cases times the number of arms, and freeze its protocol before inference. Keep its results and judgments separate from v1.

## Review and scoring

[Terms and files](evaluation/README.md) · [Frozen scoring rules](evaluation/protocol.md)

Match distinct introduced problems to gold IDs with the prompt names hidden. Explain each match, false positive and duplicate. Score evidence and actionability independently, each from 0 to 2. A correct diagnosis can have a wrong severity or an ineffective fix. Preserve disagreements so another reviewer can inspect them.

For changes to the demo or scorer, add a test for the intended behavior and a failure path. Report commands actually run and distinguish proposed behavior from measured results. Humans approve changes.
