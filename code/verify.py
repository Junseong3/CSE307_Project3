import json
import subprocess

files = [
    "random_result.json",
    "llm_result.json",
    "boundary_result.json"
]

all_passed = True

for filename in files:
    with open(filename, "r") as f:
        data = json.load(f)

    print("\nMethod:", data["method"])

    if not data["violation_found"]:
        print("No counterexample recorded")
        continue

    inputs = data["inputs"]

    result = subprocess.run(
        ["checker.exe"] + [str(x) for x in inputs],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )

    print("Inputs:", inputs)
    print(result.stdout)

    lines = result.stdout.strip().splitlines()

    if result.returncode == 0 and lines and lines[-1] == "VIOLATION":
        print("Verification: PASSED")
    else:
        print("Verification: FAILED")
        all_passed = False

if not all_passed:
    raise SystemExit(1)