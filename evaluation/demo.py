"""Replay the bundled wallet change and show observations from both versions."""
import sys

from replay import replay


def main():
    result = replay("08")
    print("InvariantGate | Wallet import and v1 export | Case 08")
    print("Input: $19.99   Expected: " + result["expected"])
    print()
    print(f"{'Version':<9} {'Observation':<30} Check")
    print("-" * 52)
    for side in ("base", "head"):
        value = result[side]
        if value is None:
            observation = result.get(side + "_error", "unavailable")
            status = "INCONCLUSIVE"
        else:
            observation = value
            status = "PASS" if value == result["expected"] else "FAIL"
        print(f"{side.title():<9} {observation:<30} {status}")
    print("\nOutcome: " + result["outcome"])
    print("v1=true means the wallet_id column is present.")
    if result["outcome"] == "inconclusive":
        print("Check java and javac on PATH and support for --release 21.", file=sys.stderr)
        return 2
    # The demonstration succeeds only when both seeded changes are visible.
    return 0 if (result["outcome"] == "observed regression"
                 and result["head"] == "cents=1900,v1=false") else 1


if __name__ == "__main__":
    sys.exit(main())
