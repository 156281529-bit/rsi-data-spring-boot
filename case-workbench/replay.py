"""Execute a selected public replay or a frozen Week 5 holdout."""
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


def case_definition(number, probe=None):
    if number not in range(1, 32):
        raise ValueError("Case number must be 1 through 31")
    directory = "flow/week4-case" if number <= 10 else "week5-transfer" if number <= 19 else "week5-prospective"
    path = ROOT.parent / "core-flow/src/main/resources" / directory / f"case{number}.json"
    case = json.loads(path.read_bytes())["case_definition"]
    if probe:
        fixture = case[probe]
        case = {**case, "input": fixture["input"], "expected": fixture["expected"]}
    return case


def run_program(case, side):
    program = ROOT / case["programs"][side]
    if hashlib.sha256(program.read_bytes()).hexdigest() != case["sha256"][side]:
        raise ValueError("Case program digest mismatch")
    command = [sys.executable, "-I", str(program)]
    if case["method"]:
        command = [sys.executable, "-I", "-c", CALL, str(program), case["method"]]
    result = subprocess.run(command, input=case["input"], text=True, capture_output=True,
                            check=True, timeout=case["execution_budget"]["timeout_seconds"])
    return result.stdout.strip()


def run(number, probe=None):
    case = case_definition(number, probe)
    assert case["steps"] == ["run_before", "explain_adjustment", "run_after", "verify_expected"]
    outputs = {}
    trace = []
    for step in case["steps"]:
        if step in ("run_before", "run_after"):
            side = step.removeprefix("run_")
            outputs[side] = run_program(case, side)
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
    parser.add_argument("--side", choices=["before", "after"])
    parser.add_argument("--probe", choices=["regression", "acceptance"])
    parser.add_argument("--optimistic-reuse", action="store_true")
    args = parser.parse_args()
    if args.side:
        definition = case_definition(args.case, args.probe)
        side = args.side
        if args.optimistic_reuse:
            if args.case != 11 or side != "after":
                parser.error("The negative control is only defined for case 11's candidate")
            if int(definition["input"].splitlines()[0]) > 1:
                side = "before"
        result = dict(case_id=args.case, task_id=definition["task_id"], side=args.side,
                      program_sha256=definition["sha256"][side])
        try:
            result["output"] = run_program(definition, side)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            if args.case <= 19:
                raise
            result["execution_error"] = "timeout" if isinstance(error, subprocess.TimeoutExpired) else "runtime_error"
        if args.optimistic_reuse:
            result["executed_program"] = side
    else:
        result = run(args.case, args.probe)
    print(json.dumps(result, ensure_ascii=True))
