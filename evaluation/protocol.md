# Paired pilot protocol v1

Freeze all cases, gold, rubric, model settings and prompt text before inference.
The author sets labels from the stated contracts and base/head edits independently
of model output. This is not an independent human panel. Use every case once
per arm, alternating which arm runs first. Fresh process per review. No tuning,
best-of selection or feedback from replay. Save raw completions. An incomplete
or invalid response is an abstention, with all expected findings missed. Report
abstentions separately. Infrastructure failure stops the run. Never run generated code.

## Unit and matching

One distinct introduced defect or lost required test per finding. Match the first
specific identification of a gold mechanism or concrete violated contract in
that PR, even if the severity is wrong. Count each expected ID at most once.
A mere category, a fabricated problem, a pre-existing issue presented as new,
or an unsupported claim is an FP. Record duplicate reports separately. Split
independent claims in textual order, but keep consequences and fixes with their
cause. A wrong detail in a correct diagnosis lowers evidence credit. If a plausible
new defect outside gold appears, record it separately for adjudication and
disclose it. Do not silently change the key. Clean controls count even when empty.

## Scoring

- Detection = distinct matches / gold. Critical detection uses gold criticals,
  regardless of predicted severity. Misses = gold minus matches. Report FP count
  and controls with any FP. A valid empty review is distinct from abstention.
- Critical = unauthorized private access or destructive operation, corrupt stored
  money, duplicate charge or irreversible external dispatch. High = incompatible
  client contract or oversold capacity. Medium = lost required failure test.
  Low = minor demonstrated defect. These are study-specific impact judgments.
- Severity accuracy = exact labels / matches. Ranking = fraction of multi-issue
  PRs whose first report matches the most severe gold item, even if the other
  item is missed. Separately count complete correctly ordered pairs, requiring
  both hits, higher severity assigned to the bigger risk and correct order.
- Evidence, per match, 0 = unsupported or contradicted, 1 = accurate changed
  expression or specific trigger, 2 = both with a causal path to the concrete
  consequence. A deleted assertion plus its missing input and expected outcome
  suffices for a test gap. No credit for implied words supplied by the scorer.
- Actionability, per match, 0 = vague, wrong or unsafe, 1 = specific sound fix
  OR a discriminating test with an expected result, 2 = both. Grade across all
  fields within that finding. Report sums / possible points on matches, and on
  all gold with misses worth zero. Report paired comparisons on shared hits.
- Score the raw reviews with arm names hidden, retaining item-level reasons.
  Inspect all outputs. These are model-assisted judgments, not validated human
  ratings. Recompute arithmetic offline. No significance test or population claim.

## Independent evidence

Replay the exact same authored Java probe on base and head. A changed observation
must be interpreted against its contract. A build error, timeout or inconsistent
repeat is inconclusive. A pass on both versions is limited to that check. For
05 and 09 inspect removed assertions separately and mutate the specific 404
response to 200 on both sides to see if the supplied suite catches it. Mutation
results measure test sensitivity and never count as product regressions.
