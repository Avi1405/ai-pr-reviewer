# Your AI Code Reviewer Found 10 Issues. Which One Actually Matters?

**Proposed subtitle**  
Two prompts caught the same two critical bugs. A Java check exposed the 99 cents both missed.

**Audience**  
Engineers deciding how to triage AI review comments and what evidence to ask for before approving a change.

**Editorial framing**  
The headline poses a hypothetical. This experiment used ten synthetic PRs with a maximum of four items per review. The generic prompt returned ten items across the corpus. No individual PR received ten comments. Keep the study size and local model visible near the top.

## 1. Start with the missing 99 cents

Open with the [wallet diff](evaluation/cases/08.txt) and ask readers to choose what to address first. The renamed export column breaks existing reports. The conversion can silently overwrite a customer's balance with too little money.

```diff
- return dollars.movePointRight(2).longValueExact();
+ return dollars.longValue() * 100;
```

Show one observation before explaining the model results.

| Input | Expected cents | Base | Proposed change |
| --- | ---: | ---: | ---: |
| $19.99 | 1,999 | 1,999 | 1,900 |

Explain why integer cents are fine. The conversion discards the fraction while the value is still in dollars. The [generic output](evaluation/results/reviews/R07.txt) questioned the return type. The [risk output](evaluation/results/reviews/R08.txt) offered four complaints and missed both actual defects.

## 2. What a useful review would say

Present the following as an **editor-written example based on replay**. Neither model wrote it.

> In `importBalance`, converting to a long before multiplying drops the cents. The same $19.99 input returned 1,999 on base and 1,900 on head. Restoring `movePointRight(2).longValueExact()` keeps the expected value. Add a regression test asserting 1,999 cents for that input before enabling writes.

Then address the second finding separately. Preserve `wallet_id` for v1 consumers or version the export. Explain why a reviewer might prioritize irreversible writes ahead of an immediately visible report failure while still requiring both to be resolved.

## 3. Give the general reviewer a fair shot

- Establish the baseline. The original project contained a roadmap. This was a local prototype experiment.
- Show the [two actual instructions](evaluation/review.py) side by side. Both prompts request evidence, prioritization and recommendations. The risk prompt adds named risk areas, a counterexample and a requested regression check.
- Explain the controls in one paragraph. Ten Java diffs, identical contracts, Qwen2.5-Coder-1.5B-Instruct Q4_K_M, fresh processes, greedy decoding, one response per condition. Fix 11 expected findings before inference. Mask arm names for scoring.
- Distinguish the two questions. Can a prompt identify and rank the problem? Can an independent, prewritten check reproduce a particular consequence?

## 4. Report the uncomfortable result

Use a small table from [the evaluation](EVALUATION.md). Keep denominators visible.

| Outcome | Generic | Risk-aware |
| --- | ---: | ---: |
| Critical issues identified | 2/5 | 2/5 |
| All expected issues identified | 3/11 | 3/11 |
| Distinct false positives | 7 | 10 |
| Correct highest-impact finding first | 1/3 | 1/3 |
| Matched findings with both fix and test | 0/3 | 0/3 |

Both caught the authorization problems and missed the three critical financial or fulfillment failures. Both flagged both clean changes. The wallet PR alone explains the three extra false positives. Avoid extrapolating that difference beyond this corpus.

Give the risk prompt credit where earned. On [tenant isolation](evaluation/cases/01.txt), it explained who could read whose data. On the two common hits, evidence scored 4/4 versus 3/4, while actionability tied at 2/4. Neither correctly labeled a matched issue's severity. Mention how the two partial matches affect overall recall.

## 5. Show what an independent check changes

Use one main example and one short counterexample.

- **Last seat.** Pause two callers after each reads one seat. Release them together. Base accepts one reservation. Head accepts two and leaves −1. The [risk review](evaluation/results/reviews/R20.txt) recommended the operation already on head. Explain why an atomic decrement alone cannot protect a separate availability check.
- **Deleted 404 assertion.** Both versions still returned 404. Change the missing-record response to 200 in a controlled mutation. The base suite catches it and the head suite passes. A policy that hides everything without a failing behavior probe would lose a valid coverage warning.

Link the [actual replay records](evaluation/results/replay.json). State that the checks were supplied in advance. This study never tested whether displaying evidence improves a person's decision.

## 6. Close with three questions for the human reviewer

1. Which customer or invariant is exposed, and under what input or schedule?
2. What changed between base and head under the same check?
3. What correction and regression test would convince me the failure is addressed?

End with the study's boundaries. One small model, synthetic contracts, three ranking opportunities and one AI-assisted grader leave substantial uncertainty. A follow-up should compare human decisions with and without replay evidence on held-out changes. Humans retain approval responsibility.

**Reproduction box**  
Link to the [frozen protocol](evaluation/protocol.md), [labels](evaluation/gold.json), [item judgments](evaluation/results/reviews/marks.json) and [reproduction commands](EVALUATION.md#reproduce-the-experiment). Readers can recompute scores without model weights or run the Java checks separately.
