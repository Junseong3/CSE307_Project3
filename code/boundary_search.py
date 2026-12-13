import itertools
import subprocess
import time
import json

LOWER = [
    -0.058966294732262704,
    0.1356072030399541,
    0.4852362237308721,
    -0.0808465498751104,
    -0.07067394606800875,
    -0.18889181992070875,
    -0.0643927969600459,
    -0.0643927969600459
]

UPPER = [
    0.06981929918782911,
    0.2643927969600459,
    0.614021817650964,
    0.04793904404498141,
    0.05811164785208306,
    -0.060106226000616936,
    0.0643927969600459,
    0.0643927969600459
]

bounds = list(zip(LOWER, UPPER))

start = time.perf_counter()
count = 0
found = False
witness = None
output = None

for inputs in itertools.product(*bounds):

    remaining = 600 - (time.perf_counter() - start)

    if remaining <= 0:
        break

    try:
        result = subprocess.run(
            ["checker.exe"] + [str(x) for x in inputs],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=remaining
        )
    except subprocess.TimeoutExpired:
        break

    if result.returncode != 0:
        continue

    count += 1

    if result.stdout.strip().splitlines()[-1] == "VIOLATION":
        found = True
        witness = list(inputs)
        output = result.stdout
        break

elapsed = time.perf_counter() - start

summary = {
    "method": "AI-assisted Boundary Search",
    "time_limit": 600,
    "elapsed_seconds": elapsed,
    "valid_inputs_tested": count,
    "violation_found": found,
    "inputs": witness,
    "checker_output": output
}

with open("boundary_result.json", "w") as f:
    json.dump(summary, f, indent=4)

print(json.dumps(summary, indent=4))