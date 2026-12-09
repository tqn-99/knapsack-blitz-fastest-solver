"""0/1 Knapsack Blitz — exact solver, fastest wins.

Reads a batch of 0/1 knapsack cases and writes the exact optimal value per
case. Every case meets at least one of four bounds, each with a fast exact
method; this solver picks the cheapest applicable method per case:

  (4) every usable item fits          -> sum of values (O(n))
  (1) n * W <= 2,000,000               -> DP over capacities
  (2) n * total value <= 2,000,000     -> DP over values
  (3) n <= 30                          -> meet in the middle

The DP updates use list comprehensions (the loop runs in C, only the
per-element max/min is Python-level), which is several times faster than
an explicit reverse loop. Meet in the middle prunes the second half to a
Pareto frontier and combines it with bisect.

Only the standard library is used. No network, no randomness, no wall
clock: the same input always produces the same output.
"""

import bisect
import os
import sys

INF = 1 << 62


def dp_capacity(items, W):
    """1D DP over capacities. dp[w] = best value with capacity exactly w.

    items: list of (weight, value), all weight <= W. Returns max value.
    """
    dp = [0] * (W + 1)
    for wt, v in items:
        if wt > W:
            continue
        # dp[w] = max(dp[w], dp[w - wt] + v) for w >= wt, reading old dp.
        # zip(dp[wt:], dp) pairs dp[w] with dp[w - wt]; the comprehension
        # builds the new slice before assignment, so reads see old values.
        dp[wt:] = [a if a >= b else b for a, b in
                   zip(dp[wt:], (x + v for x in dp[: W + 1 - wt]))]
    return dp[W]


def dp_value(items, W, total_value):
    """1D DP over values. dp[v] = min weight achieving value v (INF if none).

    items: list of (weight, value). Returns the largest v with dp[v] <= W.
    """
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for wt, v in items:
        if v == 0:
            continue
        # dp[x] = min(dp[x], dp[x - v] + wt) for x >= v, reading old dp.
        # zip(dp[v:], dp) pairs dp[x] with dp[x - v].
        dp[v:] = [a if a <= b else b for a, b in
                  zip(dp[v:], (x + wt for x in dp[: total_value + 1 - v]))]
    best = 0
    for val in range(total_value, -1, -1):
        if dp[val] <= W:
            best = val
            break
    return best


def meet_in_middle(items, W):
    """Exact meet in the middle for n <= 30.

    Splits the items in two halves, enumerates every subset sum of each
    half, prunes the second half to its Pareto frontier (weight ascending,
    value strictly increasing), then for each first-half sum binary-searches
    the best compatible second-half sum.
    """
    n = len(items)
    half = n // 2
    first = items[:half]
    second = items[half:]

    sums_a = [(0, 0)]
    for wt, v in first:
        sums_a += [(w + wt, val + v) for (w, val) in sums_a
                   if w + wt <= W]
    sums_b = [(0, 0)]
    for wt, v in second:
        sums_b += [(w + wt, val + v) for (w, val) in sums_b
                   if w + wt <= W]
    sums_b.sort()
    # Pareto frontier: keep (weight, value) with value strictly increasing.
    fw = []
    fv = []
    best_v = -1
    for w, val in sums_b:
        if val > best_v:
            best_v = val
            fw.append(w)
            fv.append(val)
    best = 0
    for w, val in sums_a:
        if w > W:
            continue
        i = bisect.bisect_right(fw, W - w) - 1
        if i >= 0:
            total = val + fv[i]
            if total > best:
                best = total
    return best


def solve_one(items, W):
    """Exact optimum for one case. items: list of (weight, value)."""
    usable = [(w, v) for (w, v) in items if w <= W]
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    # Cheapest applicable exact method (estimated cell/operation count).
    cost_cap = n * W if n * W <= 2_000_000 else None
    cost_val = n * total_v if n * total_v <= 2_000_000 else None
    cost_mitm = (1 << (n // 2)) + (1 << (n - n // 2)) if n <= 30 else None
    # Meet in the middle wins when its subset count is below either DP.
    if cost_mitm is not None and (
            (cost_cap is None or cost_mitm < cost_cap) and
            (cost_val is None or cost_mitm < cost_val)):
        return meet_in_middle(usable, W)
    if cost_cap is not None and (cost_val is None or cost_cap <= cost_val):
        return dp_capacity(usable, W)
    if cost_val is not None:
        return dp_value(usable, W, total_v)
    # Unreachable per the brief (every case meets a bound), but fall back
    # to the capacity DP rather than failing.
    return dp_capacity(usable, W)


def solve_all(data):
    """Parse the whole batch (bytes) and return the answer per case."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            items.append((nums[idx], nums[idx + 1]))
            idx += 2
        out.append(solve_one(items, W))
    return out


def main():
    """Read the single batch in /input, solve it, write /output/<id>.out.

    The harness mounts exactly one case file in /input; the output takes
    the same id. Standard input is closed and standard output is not read,
    so all answers go to the file.
    """
    in_dir = "/input"
    out_dir = "/output"
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if not names:
        raise SystemExit("no .in file in /input")
    name = names[0]
    case_id = name[:-3]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answers = solve_all(data)
    os.makedirs(out_dir, exist_ok=True)
    text = "\n".join(str(a) for a in answers)
    if text:
        text += "\n"
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
