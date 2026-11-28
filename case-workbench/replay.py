"""Execute the ten explicitly selected public case definitions."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CALL = """
import json,runpy,sys,typing
p,m=sys.argv[1:]
ns=runpy.run_path(p,init_globals=vars(typing).copy())
args=[json.loads(line) for line in sys.stdin.read().splitlines()]
print(json.dumps(getattr(ns['Solution'](),m)(*args)))
"""


def run(number):
    if number not in range(1, 11):
        raise ValueError("Case number must be 1 through 10")
    case = json.loads((ROOT.parent / "core-flow/src/main/resources/flow/week4-case" / f"case{number}.json").read_bytes())["case_definition"]
    assert case["steps"] == ["run_before", "explain_adjustment", "run_after", "verify_expected"]
    outputs = {}
    trace = []
    for step in case["steps"]:
        if step in ("run_before", "run_after"):
            side = step.removeprefix("run_")
            program = ROOT / case["programs"][side]
            assert hashlib.sha256(program.read_bytes()).hexdigest() == case["sha256"][side]
            command = [sys.executable, "-I", str(program)]
            if case["method"]:
                command = [sys.executable, "-I", "-c", CALL, str(program), case["method"]]
            result = subprocess.run(command, input=case["input"], text=True, capture_output=True,
                                    check=True, timeout=case["execution_budget"]["timeout_seconds"])
            outputs[side] = result.stdout.strip()
            trace.append({"stage": step, "output": outputs[side]})
        elif step == "explain_adjustment":
            trace.append({"stage": step, "adjustment": case["adjustment"]})
        else:
            trace.append({"stage": step, "passed": outputs["after"] == case["expected"]})
    passed = outputs["after"] == case["expected"]
    return dict(case_id=number, task_id=case["task_id"], input=case["input"], expected=case["expected"],
                before=outputs["before"], after=outputs["after"], passed=passed,
                why=case["why"], adjustment=case["adjustment"], limitation=case["limitation"],
                mode="human_reviewed_public_replay",
                trace=trace, formal_history=case["formal_history"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.case), ensure_ascii=True))
