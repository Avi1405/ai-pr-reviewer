"""Run only the bundled, trusted synthetic examples. This is not a sandbox."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from corpus import IDS, fixture, digest

CHECK = """class Check {
    public static void main(String[] args) throws Exception {
        System.out.println(observe());
    }
    static String observe() throws Exception {
%s
    }
}
"""
MUTANT_CHECK = """class Check {
    public static void main(String[] args) {
        try { new Service().suite(); }
        catch (AssertionError detected) { System.out.println("caught"); return; }
        System.out.println("survived");
    }
}
"""


def execute(source, check):
    # No build plugins, inherited classpath, or annotation processors.
    with tempfile.TemporaryDirectory() as temp:
        env = {"PATH": os.environ["PATH"], "HOME": temp, "LC_ALL": "C"}
        if "JAVA_HOME" in os.environ:
            env["JAVA_HOME"] = os.environ["JAVA_HOME"]
        for name, content in [("Service.java", source), ("Check.java", check)]:
            (Path(temp) / name).write_text(content)

        def command(*args):
            return subprocess.run(args, cwd=temp, env=env, capture_output=True,
                                  timeout=15, text=True, check=True).stdout.strip()

        command("javac", "--release", "21", "-proc:none", "Service.java", "Check.java")
        results = [command("java", "-ea", "-cp", ".", "Check") for _ in range(2)]
        if not results[0] or results[0] != results[1]:
            raise ValueError("missing or inconsistent observation")
        return results[0]


def classify(base, head, want):
    if base is None or head is None:
        return "inconclusive"
    return {(True, True): "not reproduced", (True, False): "observed regression",
            (False, True): "observed improvement",
            (False, False): "pre-existing or incompatible"}[base == want, head == want]


def replay(case):
    _, base, head, probe, want = fixture(case)
    check = CHECK % probe
    row = dict(expected=want, check_sha256=digest(check.encode()))
    for side, source in (("base", base), ("head", head)):
        row[side + "_sha256"] = digest(source.encode())
        try:
            row[side] = execute(source, check)
            if case in ("05", "09"):
                if source.count(": 404;") != 1:
                    raise ValueError("mutation target changed")
                mutant = source.replace(": 404;", ": 200;")
                row[side + "_mutation"] = execute(mutant, MUTANT_CHECK)
                row["mutation_check_sha256"] = digest(MUTANT_CHECK.encode())
        except (subprocess.SubprocessError, OSError, ValueError) as err:
            row[side] = None
            row[side + "_error"] = type(err).__name__
    row["outcome"] = classify(row["base"], row["head"], want)
    return row


if __name__ == "__main__":
    runtime = {name: subprocess.check_output([name, "-version"], stderr=subprocess.STDOUT,
               text=True).strip() for name in ("java", "javac")}
    cases = {case: replay(case) for case in IDS}
    print(json.dumps(dict(runtime=runtime, repeats=2, cases=cases), indent=2))
    if any(row["outcome"] == "inconclusive" for row in cases.values()):
        raise SystemExit(1)
