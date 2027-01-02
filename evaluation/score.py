"""Verify the paired run and aggregate explicit, reviewable judgments."""
import json
import sys
from pathlib import Path

from corpus import ROOT, IDS, digest
from review import ARMS, LEVELS, MODEL, OPTIONS, parse, prompt


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_freeze():
    for line in (ROOT / "frozen.sha256").read_text().splitlines():
        expected, filename = line.split("  ")
        require(digest((ROOT / filename).read_bytes()) == expected, f"Drift: {filename}")


def evaluate(gold, findings, marks):
    # One marks entry per model item, with multiple judgments only for split claims.
    hits, labels = {}, []
    require(len(findings or []) == len(marks), "Judgment count differs from response")
    for item, group in zip(findings or [], marks):
        require(group, "Missing judgment")
        for label, evidence, action, reason in group:
            require(reason.strip() and evidence in range(3) and action in range(3), "Bad mark")
            labels.append(label)
            if label in ("fp", "duplicate", "other"):
                require(evidence == action == 0, "Unmatched findings cannot earn points")
                continue
            require(label in gold and label not in hits, f"Invalid or double match: {label}")
            hits[label] = (item["severity"], evidence, action)
    ranked = sorted(gold, key=lambda k: LEVELS.index(gold[k][0]))
    multi = len(gold) > 1
    first = multi and labels[:1] == ranked[:1]
    ordered = first and [k for k in labels if k in hits] == ranked and all(
        LEVELS.index(hits[a][0]) < LEVELS.index(hits[b][0]) for a, b in zip(ranked, ranked[1:]))
    return dict(hits=hits, misses=sorted(set(gold) - hits.keys()), fp=labels.count("fp"),
                duplicates=labels.count("duplicate"), other=labels.count("other"),
                clean_fp=int(not gold and "fp" in labels), abstain=int(findings is None),
                critical=sum(gold[k][0] == "critical" for k in hits),
                exact=sum(gold[k][0] == v[0] for k, v in hits.items()),
                first=int(first), ordered=int(ordered))


def report(folder):
    verify_freeze()
    gold = json.loads((ROOT / "gold.json").read_text())
    manifest = json.loads((folder / "index.json").read_text())
    marks = json.loads((folder / "marks.json").read_text())
    require(manifest["model"] == MODEL and manifest["options"] == OPTIONS
            and "0cdce38a9" in manifest["version"], "Runtime mismatch")
    index = manifest["reviews"]
    require(index.keys() == marks.keys(), "Review IDs differ")
    pairs = {}
    for key, meta in index.items():
        case, arm = meta["case"], meta["arm"]
        raw = (folder / (key + ".txt")).read_bytes()
        require(meta["output"] == digest(raw) and
                meta["prompt"] == digest(prompt(case, arm).encode()), f"Drift: {key}")
        require((case, arm) not in pairs, "Duplicate review")
        pairs[case, arm] = evaluate(gold[case], parse(raw.decode()), marks[key])
    require(set(pairs) == {(c, a) for c in IDS for a in ARMS}, "Incomplete run")
    common = {c: set.intersection(*(set(pairs[c, a]["hits"]) for a in ARMS)) for c in IDS}
    total = sum(map(len, gold.values()))
    print("Expected", total, "critical", sum(v[0] == "critical" for g in gold.values()
                                            for v in g.values()), "mixed", sum(len(g)>1 for g in gold.values()))
    for arm in ARMS:
        rows = [pairs[c, arm] for c in IDS]
        print("\n", arm)
        for case, row in zip(IDS, rows):
            print(case, row["hits"], "miss", row["misses"], "fp", row["fp"])
        print({k: sum(r[k] for r in rows) for k in rows[0] if k not in ("hits", "misses")})
        for subset in ("matched", "shared"):
            scores = [v for c, r in zip(IDS, rows) for k, v in r["hits"].items()
                      if subset == "matched" or k in common[c]]
            print(subset, len(scores), "evidence", sum(s[1] for s in scores),
                  "action", sum(s[2] for s in scores), "max each", 2*len(scores),
                  "full actions", sum(s[2] == 2 for s in scores))
        print("missed", sum(len(r["misses"]) for r in rows), "all-gold max each", 2*total)


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results" / "reviews")
