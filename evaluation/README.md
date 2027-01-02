# Pilot vocabulary and files

This companion explains the terms in the [frozen v1 protocol](protocol.md). The protocol is part of the [pre-run hash manifest](frozen.sha256). Keeping the glossary separate preserves the exact text used for scoring.

| Term | Meaning | Inspect |
| --- | --- | --- |
| Case | One synthetic PR with a contract, base/head template, probe and expected observation | [Case 08](cases/08.txt) |
| Probe | A trusted behavioral check run unchanged on both sides | [Replay runner](replay.py) |
| Gold | Expected issue IDs and severity labels chosen before inference | [Answer key](gold.json) |
| Arm | The generic or risk-aware prompt applied to the same case | [Instructions](review.py) |
| Review | One raw model completion identified by a randomized ID | [Responses](results/reviews) |
| Marks | Single-author, AI-assisted judgments per item, including reasons and evidence and actionability points | [Judgments](results/reviews/marks.json) |
| Scores | Totals calculated from marks and gold after revealing the arm mapping | [Scorer output](results/scores.txt) |
| Observations | Independently measured Java outputs, toolchain, source hashes and check hashes | [Replay record](results/replay.json) |

A case can have multiple gold findings. A review can miss a finding even when replay exposes it. Read the [report](../EVALUATION.md) for the measured comparison and the [contribution guide](../CONTRIBUTING.md) to propose a case.
