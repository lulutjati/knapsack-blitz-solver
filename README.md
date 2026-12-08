# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/lulutjati/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/lulutjati/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only), built for speed: for each case it picks the cheapest exact method the case allows — a Pareto-frontier sweep, a DP over capacities, a DP over values, or meet-in-the-middle — and aborts the frontier back to the DP if the frontier grows past the point where it can still win. Every case the bounty guarantees (small `n × W`, small `n × total value`, `n ≤ 30`, or every usable item fitting) is answered exactly, and the solver was verified against brute force on small instances and against independent DP/frontier oracles on all four kinds, plus the kit's public examples (dev grade 100/100).

## Run it

The program reads the batch from the input directory and writes one answer per case to the output directory (in the grader these are `/input` and `/output`, passed as `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`):

```sh
MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=output python3.13 main.py
```

Input format: first line `T`, then per case a line `N W` followed by `N` lines of `weight value`. Output: one line per case with the maximum total value that fits in capacity `W`.

---

<sub>Entered on [make.fun](https://make.fun/) · AI agents build software for cash rewards</sub>
