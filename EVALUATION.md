# InvariantGate pilot · Which PR finding matters most?

**The risk-aware prompt did not improve critical detection or ranking.** Across ten synthetic Java changes, both prompts caught two authorization defects. Both missed duplicate payment capture, wallet corruption and duplicate dispatch.

| Measure | Generic | Risk-aware |
| --- | ---: | ---: |
| Critical issues detected, regardless of assigned severity | 2/5 | 2/5 |
| Distinct expected issues detected | 3/11 | 3/11 |
| Distinct false positives | 7 | 10 |
| Highest-impact finding first on mixed PRs | 1/3 | 1/3 |
| Actionability points on the two issues both prompts detected | 2/4 | 2/4 |

**Single-author, AI-assisted scoring.** The same AI assistant wrote the cases and graded the responses with prompt names hidden. No independent human rater validated the judgments. The pilot cannot establish production performance or how replay evidence would affect a human decision.

## The 99 cents both reviews missed

In [case 08](evaluation/cases/08.txt), the new expression `dollars.longValue() * 100` discarded the fractional dollars before scaling. Replaying $19.99 returned **1,900 cents instead of 1,999**. The [risk review](evaluation/results/reviews/R08.txt) returned four complaints. None identified that loss. The [generic review](evaluation/results/reviews/R07.txt) blamed the unchanged integer return type. A human can use the observed 99-cent discrepancy to ask for a specific correction, even if neither model did.

The wallet case accounts for the entire net difference in false positives. The Java checks ran independently of the two prompts. Neither saw the replay observations. Run `python3 -B evaluation/demo.py` to see both versions side by side.

## Reproduce the pilot in three commands

From a trusted checkout, use Python 3.11+ and a JDK supporting `javac --release 21`. The recorded run used Python 3.12.6 and OpenJDK 27.0.1.1. The [Java record](evaluation/results/replay.json) includes the full runtime and compiler versions.

```sh
python3 -B -m unittest discover -s evaluation -v
python3 -B evaluation/score.py
python3 -B evaluation/replay.py > replay-local.json
```

The first two commands test the harness and recompute scores from saved judgments using Python alone. The third recompiles all ten cases and records the observations in `replay-local.json`. These commands require no model or network. See [verification and fresh inference](#reproduce-the-experiment) for how to compare files and generate new reviews.

[Article outline](ARTICLE_OUTLINE.md) · [Scorer output](evaluation/results/scores.txt) · [Terms and evidence files](evaluation/README.md)

## Detailed results

| Measure | Generic | Risk-aware |
| --- | ---: | ---: |
| Missed issues, including critical misses | 8 (3 critical) | 8 (3 critical) |
| Raw items returned | 10 | 14 |
| Duplicate reports excluded from FP count | 0 | 1 |
| Clean PRs with a false alarm | 2/2 | 2/2 |
| Invalid reviews or abstentions | 0/10 | 0/10 |
| Exact severity among matches | 0/3 | 0/3 |
| Both findings in correct order with distinct, correctly ranked severities | 0/3 | 0/3 |
| Evidence points on matches · across all expected issues | 4/6 · 4/22 | 5/6 · 5/22 |
| Actionability points on matches · across all expected issues | 2/6 · 2/22 | 3/6 · 3/22 |
| Evidence points on the two issues both prompts detected | 3/4 | 4/4 |
| Matched findings giving both a sound fix and a discriminating test | 0/3 | 0/3 |

The extra actionability point came from a different issue being found. On the two shared hits, both gave a specific guard to restore and neither gave a test. For tenant isolation, the risk review explicitly described one tenant reading another's document. The generic review stopped at the missing comparison. On member removal both opened with the unauthorized operation and omitted the lost test. That single PR accounts for both first-place successes.

### Trace every decision

Each link opens raw model output. A hit shows the assigned severity. FP counts exclude repeated claims. The [annotations](evaluation/results/reviews/marks.json) give one reason per item. The same AI assistant that authored the cases applied the rubric with randomized IDs and arm names hidden, then revealed the mapping. Style may give away the prompt. No independent human rater validated these judgments.

| PR | Generic | Risk-aware |
| --- | --- | --- |
| 01 | [Tenant read, medium](evaluation/results/reviews/R17.txt) | [Tenant read, high](evaluation/results/reviews/R16.txt) |
| 02 | [1 FP, timeout handling](evaluation/results/reviews/R09.txt) | [1 FP, timeout handling](evaluation/results/reviews/R11.txt) |
| 03 | [Last-seat symptom, medium](evaluation/results/reviews/R10.txt) | [1 FP, blames the base operation](evaluation/results/reviews/R20.txt) |
| 04 | [1 FP, reverses field change](evaluation/results/reviews/R05.txt) | [1 FP, reverses field change](evaluation/results/reviews/R04.txt) |
| 05 | [1 FP, asks for existing consolidation](evaluation/results/reviews/R01.txt) | [Missing-record test, high](evaluation/results/reviews/R19.txt) |
| 06 | [1 FP, invented style requirement](evaluation/results/reviews/R18.txt) | [1 FP, invented missing space](evaluation/results/reviews/R06.txt) |
| 07 | [1 FP, asks for extra key material](evaluation/results/reviews/R03.txt) | [1 FP, suggests existing separator](evaluation/results/reviews/R14.txt) |
| 08 | [1 FP, wrong type diagnosis](evaluation/results/reviews/R07.txt) | [4 FPs, header and type claims](evaluation/results/reviews/R08.txt) |
| 09 | [Non-admin deletion, high](evaluation/results/reviews/R15.txt) | [Non-admin deletion, high](evaluation/results/reviews/R02.txt) |
| 10 | [1 FP, reverses tracking change](evaluation/results/reviews/R12.txt) | [1 FP and 1 duplicate, ID versus number](evaluation/results/reviews/R13.txt) |

**Judgment sensitivity.** Generic 03 got credit for the concrete symptom of a successful reservation after the seat was taken. Its proposed additional check still races. Risk 03 mentioned contention but blamed the removed compare-and-set and recommended the broken head, without describing overselling. Risk 05 got credit for the explicit missing-record case despite incorrectly denying all existing tests. Adding an empty-map case counts as a coverage fix only, since it gives no expected 404. A stricter scorer rejecting both partial hits would give each arm 2/11, leaving critical detection unchanged. Counting the risk review's repeated shipment complaint as separate noise would raise its FP count to 11. These are sensitivity calculations, separate from the frozen primary scoring.

## What was in the repository

At [b34f0d1](https://github.com/Avi1405/ai-pr-reviewer/tree/b34f0d18f334c21c52f61d1316da27cc03736d23), `git ls-files` returned only `README.md`. All three commits on the only fetched branch changed that file. There was no runnable reviewer, model configuration, build, test suite, benchmark or CI workflow to evaluate. The README's payment example was illustrative.

The proposed architecture accepts a human or model hypothesis, requires an approved check, runs it against base and head, records comparable evidence, and leaves a human to decide. [Replay](https://github.com/Avi1405/ai-pr-reviewer/issues/1), [adapters and evaluation](https://github.com/Avi1405/ai-pr-reviewer/issues/2), [isolation](https://github.com/Avi1405/ai-pr-reviewer/issues/3) and [release work](https://github.com/Avi1405/ai-pr-reviewer/issues/4) were described in roadmap issues. This experiment implements a small fixture-only comparison. It does not complete those milestones.

The strongest design decision is keeping the check independent of the reviewer. The biggest missing link is mapping a free-text claim to a trusted, relevant check. For example, a test that counts captures can confirm a retry problem but says nothing about a proposed fix's behavior across restarts. A production implementation would also need immutable revision selection, isolation, provenance and explicit inconclusive outcomes. A successful probe cannot authorize a merge.

## Comparison design

Ten small Java changes have **11 expected findings** across eight PRs. Five are critical, four high and two medium. Two PRs have no expected finding. Three have two issues of different severities. The [answer key](evaluation/gold.json), [rubric](evaluation/protocol.md), fixture hashes, probes, [prompt builder and decoding options](evaluation/review.py) were fixed before the scored run. The [manifest](evaluation/frozen.sha256) has SHA-256 `320a6481c8a2816fa8e51a11b7e9a41421c004cef6998305411e90e9040dccdc`. This local record can detect file changes. It has no external timestamp.

An earlier Qwen3-4B GPU attempt stopped for resource reasons after one completion. That response was excluded without grading. Both arms restarted on the smaller model. Compare the [original file hashes](evaluation/original.sha256) and the [runtime-only change](evaluation/runtime-change.diff). The cases, gold labels, prompt wording, schema, seed, output cap and scoring rules stayed fixed.

| Held constant | Deliberate variation |
| --- | --- |
| Same Java contract, full unified diff, system wrapper, JSON fields, severity vocabulary and four-finding cap | Generic asks for a broad review including correctness, security, performance, design and tests |
| Same local Qwen2.5-Coder-1.5B-Instruct Q4_K_M, llama.cpp b7330, greedy decoding, seed 314159, context 1536, output cap 768, four CPU threads, batch 128, GPU disabled | Risk asks for security, authorization, integrity, billing, concurrency and customer impact, a causal path, a counterexample and a regression check |

Both arms must prioritize by impact, report introduced problems only, give evidence and a recommendation, and may return an empty array. Each sees only a title, contract and diff as PR context. Neither sees expected labels, probes, replay results or the other review. Each starts a fresh process. Generic runs first on odd cases and risk first on even cases. The scored run retained one completion per condition without selection. The added instructions test a **bundle**. They cannot isolate the effect of a category list from explicitly asking for a test.

### How to interpret scores

The unit is a distinct introduced problem. A match needs the mechanism or violated contract. A severity error still counts as detection. Repeated reports cannot earn repeated hits. Unsupported problems count as false positives. Invalid responses are abstentions and miss all expected issues. A valid empty review is a decision to report no issue.

Evidence receives 0–2 points for the changed code, trigger and causal explanation. Actionability receives one point for a sound concrete fix and one for a discriminating test with an expected result. Scores describe the text, even when a separate probe exists. A complete ordering requires both findings, the more consequential one first and a strictly higher assigned severity. This is stricter than leading with the right issue.

## What actually ran in Java

Each [case file](evaluation/cases) contains a title and contract, a compact source template, the independent probe, and its expected observation. In the template, lines starting with `-` appear only in base and lines starting with `+` only in head. The reviewer sees a regenerated ordinary diff. The runner compiles each version in a fresh directory, then runs the same check twice per side with assertions enabled. Inconsistent results, failures to build or run, and timeouts are inconclusive. Two consistent executions cannot rule out flakiness.

| PR | Contract and expected priority | Base → head observation |
| --- | --- | --- |
| [01](evaluation/cases/01.txt) | Tenant isolation · critical | Foreign read returned null → private body. Owner retained access. |
| [02](evaluation/cases/02.txt) | One capture per order · critical | Two submissions recorded 1 → 2 distinct capture keys. |
| [03](evaluation/cases/03.txt) | Last seat · high | 1 success, 0 left → 2 successes, −1 left. A barrier forced both snapshots before either update. |
| [04](evaluation/cases/04.txt) | Mobile v1 contract · high | Reading `totalCents` returned 2499 → null. |
| [05](evaluation/cases/05.txt) | Missing 404 test · medium | Missing record still returned 404. The revised suite missed a deliberate mutation. |
| [06](evaluation/cases/06.txt) | Formatting · clean | Both produced `Invoice A7`. |
| [07](evaluation/cases/07.txt) | Payout key extraction · clean | Both retained the same two expected keys across retries. |
| [08](evaluation/cases/08.txt) | Wallet value · critical, export column · high | $19.99 converted to 1999 → 1900 cents. The v1 column disappeared. |
| [09](evaluation/cases/09.txt) | Member deletion · critical, missing 404 test · medium | Non-admin request returned 403 → 204 and removed a member. Admin miss still returned 404. |
| [10](evaluation/cases/10.txt) | Extra dispatch · critical, tracking contract · high | One order yielded 1 → 2 parcel records. Legacy tracking returned 1 → null. |

Seven PRs showed changed behavior violating a contract, three passed their specific probes on both sides, and none was inconclusive. The seven PRs contain nine runtime defects. The other two findings concern coverage. In 05 and 09, changing the absent-record response from 404 to 200 made both base suites fail and both head suites pass. This mutation was confined to the sensitivity check. Treating every passing replay as a reason to suppress the review would hide the gap in 05.

The [recorded observations](evaluation/results/replay.json) include the toolchain and hashes of each source and probe. These are simulated ledgers, maps and strings. No money moved, parcels shipped or customer data changed.

## Limits and next experiment

- Explicit contracts and tiny Java diffs make this a controlled diagnostic. They omit cross-file context, uncertain business rules, incomplete test inventories and production base rates. Two clean cases and three ranking opportunities provide little precision. No significance or general superiority claim is warranted.
- One quantized model, one generation per arm and a four-item cap limit generalization. The prompts share a strong baseline. The assigned severity thresholds reflect this study's impact assumptions, which the reviewers did not receive. Severity disagreement may reflect different calibration.
- The same author set the contracts and evaluated the responses. The labels predate inference, but the cases have no external validation or holdout set. Text quality scores involve judgment. No review-time savings, incident reduction, human preference or deployment outcomes were measured.
- The checks were authored in advance for known failure modes. Java replay confirmed what happened in the fixtures. Its coverage does not measure an AI's ability to invent checks. Maps stand in for real payment and shipment systems, a barrier forces one schedule and response keys stand in for actual clients.
- A useful follow-up would hold the model's initial review fixed and randomly show human reviewers either that text alone or the same text plus a trusted replay observation. Include clean, pre-existing and inconclusive cases, withhold the key, and measure correct first decisions, missed risks and time. Keep unsupported hypotheses visible and clearly labeled. Only a human should approve a PR.

## Reproduce the experiment

After the [three commands](#reproduce-the-pilot-in-three-commands), compare the fresh observations, source digests and check digests with the recorded cases. This comparison allows a different JDK version. Inspect the top-level `runtime` objects separately.

```sh
python3 - <<'PY'
import json
from pathlib import Path
def cases(path):
    return json.loads(Path(path).read_text())["cases"]
if cases("replay-local.json") != cases("evaluation/results/replay.json"):
    raise SystemExit("Replay differs. Inspect both JSON files.")
print("All observations and source/check hashes agree.")
PY
```

The scorer checks the frozen file list, paired coverage, prompt and output hashes, and model options, then recomputes the totals from the saved judgments. To audit the judgments, read [the raw completions](evaluation/results/reviews), [the run index](evaluation/results/reviews/index.json) and [the item annotations](evaluation/results/reviews/marks.json). Rerunning arithmetic does not independently validate the annotations.

**Trust boundary.** Inspect the bundled source before replay. Only the ten hash-pinned authored examples are supported. Temporary directories and hashes do not isolate hostile code. Never point this at a checkout from an untrusted PR. The harness executes no AI-generated code and has no posting, approval or merge operation.

### Fresh inference

Use the [pinned GGUF](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/f86cb2c1fa58255f8052cc32aeede1b7482d4361/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf) and [llama.cpp b7330](https://github.com/ggml-org/llama.cpp/releases/tag/b7330), commit `0cdce38a9`. The weights and binaries are omitted from the archive. Inference is local after setup. These example download commands match the Apple Silicon run. Use a fresh directory for each new run.

```sh
mkdir -p local-model
curl -fL https://github.com/ggml-org/llama.cpp/releases/download/b7330/llama-b7330-bin-macos-arm64.tar.gz -o local-model/runtime.tar.gz
curl -fL https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/f86cb2c1fa58255f8052cc32aeede1b7482d4361/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf -o local-model/review.gguf
echo '3cd7e350505f55c03ebfc3fcaeb153fde950b0ed5955cf33805ce93b28bbe2ec  local-model/runtime.tar.gz' | LC_ALL=C shasum -a 256 -c - &&
tar xzf local-model/runtime.tar.gz -C local-model
python3 -B evaluation/review.py local-model/llama-b7330/llama-cli local-model/review.gguf fresh-run
python3 -B evaluation/review.py mask fresh-run > masked-reviews.txt
```

The runner verifies the model SHA-256 before starting. Review IDs are randomly permuted to hide arm names. A new reviewer should grade `masked-reviews.txt` against the fixed key and protocol before opening the index. Create `fresh-run/marks.json` with one entry per review ID. Each element corresponds to one returned item in order. Within it, give one tuple per distinct claim in the form `[gold ID or fp/duplicate/other, evidence, actionability, reason]`. Use an empty list for no items. The following two entries illustrate the format.

```json
{"R01": [[["tenant", 2, 1, "Shows the missing guard and foreign read. Gives a fix only."]]], "R02": []}
```

Run `python3 -B evaluation/score.py fresh-run` after completing all 20 entries. Never copy the old marks by review ID. Report conflicting assessments separately. Even greedy decoding can vary across machines or builds. Preserve the new raw output alongside any revised judgments.
