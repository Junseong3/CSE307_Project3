import subprocess
import time
import json

candidates = [
    [-0.0589, 0.2643, 0.6140, -0.0808, 0.0581, -0.0602, -0.0643, 0.0643],
    [-0.0589, 0.2643, 0.6140, -0.0808, 0.0581, -0.0602, -0.0643, -0.0643],
    [-0.0589, 0.2643, 0.6140, -0.0808, 0.0581, -0.0602, 0.0643, 0.0643],
    [-0.0589, 0.2643, 0.6140, -0.0808, 0.0581, -0.0602, 0.0643, -0.0643],
    [-0.0589, 0.1357, 0.6140, -0.0808, 0.0581, -0.0602, -0.0643, 0.0643]
]

prior_seconds = float(input("Elapsed time before verification (seconds): "))

start = time.perf_counter()
count = 0
found = False
witness = None
output = None

for inputs in candidates:

    remaining = 600 - prior_seconds - (time.perf_counter() - start)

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
        witness = inputs
        output = result.stdout
        break

verification_time = time.perf_counter() - start

summary = {
    "method": "LLM Chat",
    "time_limit": 600,
    "prior_elapsed_seconds": prior_seconds,
    "verification_seconds": verification_time,
    "elapsed_seconds": prior_seconds + verification_time,
    "valid_inputs_tested": count,
    "violation_found": found,
    "inputs": witness,
    "checker_output": output
}

with open("llm_result.json", "w") as f:
    json.dump(summary, f, indent=4)

print(json.dumps(summary, indent=4))