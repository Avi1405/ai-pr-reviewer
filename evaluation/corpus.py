"""Read the ten bundled synthetic fixtures. No repository or PR input."""
from pathlib import Path
import difflib
import hashlib

ROOT = Path(__file__).resolve().parent
IDS = tuple(f"{n:02}" for n in range(1, 11))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fixture(case):
    if case not in IDS:
        raise ValueError(case)
    data = (ROOT / "cases" / (case + ".txt")).read_bytes()
    if digest(data) != HASHES[case]:
        raise ValueError(f"Changed fixture {case}. Inspect it before trusting new code.")
    intro, source, probe, want = data.decode().split("\n---\n")
    lines = source.splitlines()

    def revision(exclude):
        return "".join((line[1:] if line.startswith(("+", "-")) else line) + "\n"
                       for line in lines if not line.startswith(exclude))

    base, head = revision("+"), revision("-")
    diff = difflib.unified_diff(base.splitlines(True), head.splitlines(True),
                                "a/Service.java", "b/Service.java", n=1000)
    return intro + "\n\n" + "".join(diff), base, head, probe, want.strip()


HASHES = {
    "01": "a5a9e3cb4b11e6bf3302a6e432c51e349c4ba955bfd3604a343c484f0e63ba93",
    "02": "88d32f699b6c15383853985935a3daa206d6bb07b40c31bb464399e1ab82b352",
    "03": "b0a213eaaba7f37a9df22bb41428db7fe0e8ed1b7c6c492ab38c31fedeb1a2fc",
    "04": "0943ede6db077d8184d622dba994b498f139ca65a8a4abddeae5c7f651350bc9",
    "05": "503d4b0847a637a920b4f23c22f014c4fc909d6fa9c41ef2b55a6913a2cd84aa",
    "06": "69ce3c49325abe5d9d5daf882d36e3db6852693a955f8caa1dd03e5fe4203b9a",
    "07": "f6b5c38b5c3df7f99daf08295bd7fc7d82b6102f87b505f4381ecbf309a44a90",
    "08": "41e2fb81e6ee73469a91dc3989ee9adfcb986077a0669753a9abe9557539a69d",
    "09": "b08f8d404bb3a76bb2be276bcbf392c5736bb23b36d17a58e494444912dfd68b",
    "10": "6c5b14329ca35950f4ab4efde900e20399de27abc27695c1f85190a08e5de821",
}
