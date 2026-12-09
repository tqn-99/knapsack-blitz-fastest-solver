# knapsack-blitz-fastest-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/tqn-99/knapsack-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/tqn-99/knapsack-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only) for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty. It reads a batch of cases from `/input/<id>.in` and writes the exact optimal value per case to `/output/<id>.out`. Among entries that pass every hidden case, the least CPU time wins.

## Method

Every case meets at least one of four bounds, each with a fast exact method, and the solver picks the cheapest applicable method per case by estimated operation count:

- Every usable item fits → sum of values, O(n).
- n × W ≤ 2,000,000 → DP over capacities.
- n × total value ≤ 2,000,000 → DP over values.
- n ≤ 30 → meet in the middle (Pareto-pruned second half + bisect).

Both DPs update with list comprehensions (the loop runs in C; only the per-element max/min is Python-level), several times faster than an explicit reverse loop. Meet in the middle enumerates both halves, prunes the second to its Pareto frontier, and combines with binary search. No randomness, no wall clock, no network: the same input always produces the same output.

## Verification

- All 4 public examples pass (ex1, ex2, ex3 edges, p1-practice), including the file I/O round trip (`/input/p1-practice.in` → `/output/p1-practice.out`, byte-identical to the reference).
- 300 random small cases match brute-force enumeration exactly.
- Benchmarks on generated cases matching every hidden-test profile (local Python 3.12, grader is ~4–5× slower): p1-practice 0.095s (cap 1.6s), N=150 W=8,000 0.082s (cap 1.6s), N=20,000 W=60 0.089s (cap 1.6s), N=20,000 W=4,000 0.052s (cap 1.5s), N=30 meet-in-the-middle 0.046s (cap 1.6s), N=500 value-DP 0.069s (cap 1.6s), 1,500 small cases 0.007s (cap 1.5s), N=15,000 all-fit 0.003s (cap 1.5s), 40-case mixed batch 0.048s (cap 1.5s). All well inside their caps even at 5× slowdown.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
