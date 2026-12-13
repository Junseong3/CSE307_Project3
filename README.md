# CSE307 Project 3 — Testing a C Neural Network Controller

This project tests the `lunarlander_15` case from [NeuroCodeBench](https://arxiv.org/abs/2309.03617). The benchmark provides a plain C neural network for a simulated lunar lander: **8 float inputs → 4 output scores**. Inference is CPU-only.

We search for an input inside the stated bounds that makes **output 3 ≤ output 0** (zero-based indices). That outcome violates the benchmark property.

## Property and bounds

Taken from the pinned property file [`lunarlander_15_unsafe.c`](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/benchmarks/reinforcement_learning/safety_properties/lunarlander/lunarlander_15_unsafe.c):

| Index | Lower | Upper |
|------:|------:|------:|
| 0 | -0.058966294732262704 | 0.06981929918782911 |
| 1 | 0.1356072030399541 | 0.2643927969600459 |
| 2 | 0.4852362237308721 | 0.614021817650964 |
| 3 | -0.0808465498751104 | 0.04793904404498141 |
| 4 | -0.07067394606800875 | 0.05811164785208306 |
| 5 | -0.18889181992070875 | -0.060106226000616936 |
| 6 | -0.0643927969600459 | 0.0643927969600459 |
| 7 | -0.0643927969600459 | 0.0643927969600459 |

**Violation condition:** `tensor_output[0][3] <= tensor_output[0][0]`

Network source: pinned [`lunarlander.c`](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/benchmarks/reinforcement_learning/c_networks/lunarlander.c).

## Local checker

`code/checker.c` wraps the network’s `entry()` function. It:

1. Accepts 8 command-line floats
2. Rejects inputs outside the property bounds (`INVALID INPUT`)
3. Runs CPU inference
4. Prints all four outputs and `VIOLATION` / `NO VIOLATION`

The **same** `checker.exe` is used by every search method.

### Compiler and flags

Recorded from the built binary: **GCC (GNU) 6.3.0** (MinGW).

Rebuild (from `code/`):

```bash
gcc -O2 -std=c99 -o checker checker.c lunarlander.c -lm
```

On Windows MinGW, `-lm` may be optional. Run:

```bash
checker.exe <x0> <x1> <x2> <x3> <x4> <x5> <x6> <x7>
```

## Methods (≤ 10 minutes each after setup)

Budget: **600 seconds** per method after setup. For each method we record elapsed time, number of valid inputs checked, and whether the checker confirmed a violation.

### 1. Seeded random sampling

Script: `code/random_search.py`  
Result: `code/random_result.json`

Uniform samples within the bounds with `random.seed(42)`. Each sample is checked with `checker.exe`.

| Metric | Value |
|--------|------:|
| Elapsed | 0.125 s |
| Valid inputs tested | 1 |
| Violation found | **Yes** |

Witness input:

```
[0.023382665275558705, 0.1388282280056953, 0.5206560378424772, -0.05210022239327217,
 0.024172936653154717, -0.10174267452752742, 0.050507078550193374, -0.053196327765147086]
```

- Output 0: `0.0936460197`
- Output 3: `-1.01328349`

**Human input:** chose random sampling (instead of AFL++), set the seed/time limit, and ran the script.

### 2. LLM-proposed inputs

Script: `code/llm_search.py`  
Result: `code/llm_result.json`

An LLM was given the network/property context in chat and asked to propose candidate inputs near the bounds. Those candidates were verified locally with the same checker. Chat time before verification is included in the elapsed total (`prior_elapsed_seconds`).

| Metric | Value |
|--------|------:|
| Prior (chat) time | 36.0 s |
| Verification time | 0.133 s |
| Total elapsed | 36.133 s |
| Valid inputs tested | 1 |
| Violation found | **Yes** |

Witness input:

```
[-0.0589, 0.2643, 0.614, -0.0808, 0.0581, -0.0602, -0.0643, 0.0643]
```

- Output 0: `0.873830318`
- Output 3: `-0.442037076`

**Human input:** crafted the chat prompt, pasted code/property, selected which LLM proposals to try, and ran local verification.

### 3. Coding-assistant-aided test script (boundary search)

Script: `code/boundary_search.py`  
Result: `code/boundary_result.json`

A coding assistant helped write a script that enumerates the **corners** of the input box (`itertools.product` over lower/upper per dimension) and checks each point with `checker.exe`. Changes were reviewed and the script was run locally.

| Metric | Value |
|--------|------:|
| Elapsed | 0.091 s |
| Valid inputs tested | 1 |
| Violation found | **Yes** |

Witness input (all lower bounds):

```
[-0.058966294732262704, 0.1356072030399541, 0.4852362237308721, -0.0808465498751104,
 -0.07067394606800875, -0.18889181992070875, -0.0643927969600459, -0.0643927969600459]
```

- Output 0: `-1.34614897`
- Output 3: `-2.35903144`

**Human input:** asked the assistant for a search strategy, reviewed the generated script, and executed it.

None of the three methods hit the 10-minute limit without a confirmed violation.

## Independent re-verification

`code/verify.py` reloads each result JSON and re-runs `checker.exe` on the saved witness:

```bash
cd code
py -3 verify.py
```

All three witnesses currently report `Verification: PASSED`.

## Repository layout

```
code/
  lunarlander.c              # C network (entry)
  lunarlander_15_unsafe.c    # property / bounds reference
  verifier_functions.h       # stub header for the property file
  checker.c / checker.exe    # shared local checker
  random_search.py           # method 1
  llm_search.py              # method 2
  boundary_search.py         # method 3
  *_result.json              # per-method logs + witnesses
  verify.py                  # re-check saved witnesses
  verification_log.txt       # verify.py transcript
```

## Resources

- [Pinned lunarlander_15 property](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/benchmarks/reinforcement_learning/safety_properties/lunarlander/lunarlander_15_unsafe.c)
- [Pinned LunarLander C network](https://github.com/emanino/plain_c_nn_benchmark/blob/92901329b63d2efcb3b06305c7c3cf0d4192eae3/benchmarks/reinforcement_learning/c_networks/lunarlander.c)
- [NeuroCodeBench paper](https://arxiv.org/abs/2309.03617)
