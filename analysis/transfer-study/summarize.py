"""Recompute the published transfer-study counts from archived decisions."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def summarize(primary, follow_up, seeds):
    variants = [variant for task in primary["tasks"] for variant in task["variants"]]
    eligible = [variant for variant in variants if "arms" in variant]
    results = {}
    for arm in ("A", "B", "D", "C"):
        runs = [variant["arms"][arm] for variant in eligible]
        if any(len(run["detect"]) != len(seeds) for run in runs):
            raise ValueError(f"Arm {arm} is missing recorded seeds")
        results[arm] = {
            "hits": sum(sum(run["detect"]) for run in runs),
            "opportunities": len(runs) * len(seeds),
            "first_seed_hidden_pass": sum(run["repair"] == "pass_hidden" for run in runs),
        }

    paired = Counter()
    for variant in eligible:
        for random_hit, stratified_hit in zip(
            variant["arms"]["B"]["detect"], variant["arms"]["C"]["detect"]
        ):
            paired[random_hit, stratified_hit] += 1

    return {
        "variants": len(variants),
        "labels": dict(Counter(variant["label"] for variant in variants)),
        "eligible_faults": len(eligible),
        "selection_policies": results,
        "paired_random_and_stratified": {
            "both": paired[True, True],
            "stratified_only": paired[False, True],
            "random_only": paired[True, False],
            "neither": paired[False, False],
        },
        "sudoku_follow_up": {
            "permutations": follow_up["counts"],
            "counterexample": follow_up["first_example"],
            "repair_orders": follow_up["bounded_repair"],
        },
    }


def main():
    receipt = json.loads((ROOT / "evidence.json").read_bytes())
    primary = receipt["primary"]
    protocol = (ROOT / "protocol.json").read_bytes()
    hashes = {"protocol.json": primary["protocol_sha256"], **primary["script_hashes"]}
    for name, recorded in hashes.items():
        if sha256((ROOT / name).read_bytes()).hexdigest() != recorded:
            raise SystemExit(f"Archived digest mismatch for {name}")

    seeds = json.loads(protocol)["seeds"]
    print(json.dumps(summarize(primary, receipt["follow_up"], seeds), indent=2))


if __name__ == "__main__":
    main()
