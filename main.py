# 0/1 Knapsack Blitz — exact solver, tuned for least CPU time.
#
# Reads the batch from /input/<id>.in, writes one answer per case to
# /output/<id>.out.  Standard input is closed and standard output is not
# read, so everything goes through those files.
#
# Every case meets at least one of four bounds (usable items only):
#   (1) n * W <= 2,000,000          (DP over capacities)
#   (2) n * total value <= 2,000,000 (DP over values)
#   (3) n <= 30                      (meet in the middle)
#   (4) every usable item fits       (answer is the total value)
# The solver picks, per case, the cheapest exact method for the case it
# sees: a Pareto-frontier sweep first when it projects cheaper than the
# best DP (with an abort back to the DP if the frontier grows past the
# point where it can still win), else a plain descending-loop DP over
# capacities or over values, else meet in the middle for n <= 30.
# The frontier keeps, for each reachable weight, only the best value no
# lighter weight beats, so it stays tiny on the usual random data and is
# orders of magnitude faster than meet-in-the-middle there; the DP loops
# are plain Python loops because they beat every vectorised variant we
# benchmarked on this workload (list-comprehension / map versions pay a
# per-item setup cost that dominates for small capacities).

import os
from bisect import bisect_right

BIG = 1 << 62

# Cost model, calibrated on CPython 3.12/3.13 (nanoseconds per unit):
#   one DP cell in the descending loop      ~70ns
#   one frontier pair processed per item  ~300ns
# The frontier is tried when the best alternative costs over 20,000
# cells; it aborts to that alternative when its projected remaining
# work exceeds 1.5x the alternative's cost, or when the frontier
# itself grows past a third of the smaller DP dimension.


def dp_cap(ws, vs, W):
    dp = [0] * (W + 1)
    for w, v in zip(ws, vs):
        for x in range(W, w - 1, -1):
            nv = dp[x - w] + v
            if nv > dp[x]:
                dp[x] = nv
    return dp[W]


def dp_val(ws, vs, W, V):
    dp = [BIG] * (V + 1)
    dp[0] = 0
    for w, v in zip(ws, vs):
        for x in range(V, v - 1, -1):
            nw = dp[x - v] + w
            if nw < dp[x]:
                dp[x] = nw
    a = V
    while dp[a] > W:
        a -= 1
    return a


def _subsets(ws, vs, W):
    pairs = [(0, 0)]
    for w, v in zip(ws, vs):
        pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
    return pairs


def _prune(pairs):
    pairs.sort()
    out_w = []
    out_v = []
    best = -1
    last_w = -1
    for w, v in pairs:
        if v > best:
            if w == last_w:
                out_v[-1] = v
            else:
                out_w.append(w)
                out_v.append(v)
                last_w = w
            best = v
    return out_w, out_v


def mitm(ws, vs, W):
    n = len(ws)
    h = n // 2
    lw, lv = _prune(_subsets(ws[:h], vs[:h], W))
    rw, rv = _prune(_subsets(ws[h:], vs[h:], W))
    ans = 0
    for w, v in zip(lw, lv):
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def frontier(ws, vs, W, budget, tot_v):
    # budget: alternative method's cost in DP cells, or None for no abort.
    # Returns the optimum, or None when aborting to the alternative.
    pairs = [(0, 0)]
    n = len(ws)
    if budget is None:
        limit_ns = None
        static_cap = None
    else:
        limit_ns = budget * 105  # cells * 70ns * 1.5
        dim = W if W < tot_v else tot_v
        static_cap = dim // 3
        fcap = dim + 1  # a frontier can hold at most dim + 1 pairs
    for p, (w, v) in enumerate(zip(ws, vs)):
        k = bisect_right(pairs, (W - w, BIG))
        new = [(pw + w, pv + v) for pw, pv in pairs[:k]]
        out = []
        best = -1
        i = 0
        j = 0
        lp = len(pairs)
        ln = len(new)
        while i < lp and j < ln:
            a = pairs[i]
            b = new[j]
            if a[0] < b[0]:
                pw, pv = a
                i += 1
            elif b[0] < a[0]:
                pw, pv = b
                j += 1
            else:
                pw, pv = a if a[1] >= b[1] else b
                i += 1
                j += 1
            if pv > best:
                best = pv
                out.append((pw, pv))
        while i < lp:
            pw, pv = pairs[i]
            i += 1
            if pv > best:
                best = pv
                out.append((pw, pv))
        while j < ln:
            pw, pv = new[j]
            j += 1
            if pv > best:
                best = pv
                out.append((pw, pv))
        pairs = out
        if limit_ns is not None:
            f = len(pairs)
            if f > static_cap:
                return None
            if p >= 7:
                proj = f * n // (p + 1)
                if proj > fcap:
                    proj = fcap
                if (n - p - 1) * proj * 300 > limit_ns:
                    return None
    return pairs[-1][1]


def solve_case(ws, vs, W, tot_w, tot_v):
    n = len(ws)
    if n == 0 or W == 0:
        return 0
    if tot_w <= W:
        return tot_v
    cost_cap = n * W
    cost_val = n * tot_v
    if cost_cap <= cost_val:
        alt_cost, alt_kind = cost_cap, 0
    else:
        alt_cost, alt_kind = cost_val, 1
    if n <= 30:
        mitm_cost = (1 << (n // 2 + 2)) + (1 << (n - n // 2 + 2))
        if mitm_cost < alt_cost:
            alt_cost, alt_kind = mitm_cost, 2
    if alt_cost > 50000000:
        # No DP is feasible; the frontier is the only exact option left.
        return frontier(ws, vs, W, None, tot_v)
    if alt_cost > 20000:
        r = frontier(ws, vs, W, alt_cost, tot_v)
        if r is not None:
            return r
    if alt_kind == 0:
        return dp_cap(ws, vs, W)
    if alt_kind == 1:
        return dp_val(ws, vs, W, tot_v)
    return mitm(ws, vs, W)


def main():
    # The mounts stand in for themselves in the environment: in the
    # grader's containers MAKEFUN_INPUT_DIR is /input and
    # MAKEFUN_OUTPUT_DIR is /output; on the process driver they are the
    # host directories the harness prepared for this run.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(in_dir))
    in_id = None
    for nm in names:
        if nm.endswith(".in"):
            in_id = nm[:-3]
            break
    with open(in_dir + "/" + in_id + ".in", "rb") as f:
        nums = list(map(int, f.read().split()))
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        ws = []
        vs = []
        tot_w = 0
        tot_v = 0
        for _ in range(n):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v:
                ws.append(w)
                vs.append(v)
                tot_w += w
                tot_v += v
        out.append(str(solve_case(ws, vs, W, tot_w, tot_v)))
    os.makedirs(out_dir, exist_ok=True)
    with open(out_dir + "/" + in_id + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
