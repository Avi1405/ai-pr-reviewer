"""Local paired inference. No model output is executed."""
import json
import random
import subprocess
import sys
from pathlib import Path
from hashlib import file_digest

from corpus import ROOT, IDS, digest, fixture

MODEL = "cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046"
ARMS = {
    "generic": "Give a general senior engineer's PR review. Consider correctness, security, "
               "performance, maintainability, readability, design and test coverage.",
    "risk": "Prioritize security, authorization, data integrity, billing, concurrency and "
            "customer impact. Trace a concrete failure from changed code to affected users. "
            "Prefer a specific counterexample and a regression check for each recommendation.",
}
LEVELS = ["critical", "high", "medium", "low"]
FIELDS = {"severity": {"type": "string", "enum": LEVELS},
          **{k: {"type": "string"} for k in ("issue", "evidence", "recommendation")}}
SCHEMA = {"type": "array", "maxItems": 4,
          "items": {"type": "object", "properties": FIELDS, "required": list(FIELDS),
                    "additionalProperties": False}}
OPTIONS = ["-no-cnv", "--no-display-prompt", "--no-escape", "--no-warmup",
           "--color", "off", "-c", "1536", "-n", "768", "-t", "4", "-ngl", "0",
           "--device", "none", "-b", "128",
           "--temp", "0", "--seed", "314159", "--json-schema", json.dumps(SCHEMA)]


def prompt(case, arm):
    context = fixture(case)[0]
    return ("<|im_start|>system\nYou review Java pull requests for a human decision maker. "
            + ARMS[arm] + "\nReport only concrete problems introduced by this diff. "
            "Use the supplied contract. Rank most consequential first. Keep distinct issues "
            "separate. Return a JSON array of up to four findings, or [] when clean. "
            "Each has severity (critical, high, medium, low), issue, evidence, recommendation. "
            "Be concise. Do not claim you ran tests or approve the PR.<|im_end|>\n"
            "<|im_start|>user\n" + context + "<|im_end|>\n<|im_start|>assistant\n")


def parse(raw):
    try:
        rows = json.loads(raw.strip().removesuffix("[end of text]").strip())
    except ValueError:
        return None
    if not isinstance(rows, list) or len(rows) > 4:
        return None
    for item in rows:
        if (not isinstance(item, dict) or item.keys() != FIELDS.keys()
                or item["severity"] not in LEVELS
                or not all(isinstance(v, str) and v.strip() for v in item.values())):
            return None
    return rows


def run(cli, model, out):
    with open(model, "rb") as f:
        if file_digest(f, "sha256").hexdigest() != MODEL:
            raise ValueError("Unexpected model digest")
    version = subprocess.check_output([cli, "--version"], stderr=subprocess.STDOUT, text=True)
    if "0cdce38a9" not in version:
        raise ValueError("Expected llama.cpp b7330")
    out.mkdir(parents=True, exist_ok=False)
    names = [f"R{i:02}" for i in range(1, 21)]
    random.SystemRandom().shuffle(names)
    index = {}
    for i, case in enumerate(IDS):
        for arm in list(ARMS)[::1 if i % 2 == 0 else -1]:
            name = names.pop()
            request = prompt(case, arm)
            proc = subprocess.run([cli, "-m", model, *OPTIONS, "-p", request],
                                  capture_output=True, text=True, timeout=240)
            if proc.returncode:
                raise RuntimeError(proc.stderr[-2000:])
            (out / (name + ".txt")).write_text(proc.stdout)
            index[name] = dict(case=case, arm=arm, prompt=digest(request.encode()),
                               output=digest(proc.stdout.encode()))
            print(len(index), "of 20", "valid" if parse(proc.stdout) is not None
                  else "abstention", flush=True)
    (out / "index.json").write_text(json.dumps(dict(version=version, model=MODEL,
        options=OPTIONS, reviews=index), indent=2) + "\n")


def masked(out):
    index = json.loads((out / "index.json").read_text())["reviews"]
    for key, row in sorted(index.items()):
        print(key, row["case"], (out / (key + ".txt")).read_text().strip())


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "mask":
        masked(Path(sys.argv[2]))
    elif len(sys.argv) == 4:
        run(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
    else:
        sys.exit("review.py LLAMA_CLI GGUF NEW_DIR  |  review.py mask DIR")
