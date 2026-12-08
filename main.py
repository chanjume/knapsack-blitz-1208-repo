import os
from bisect import bisect_right

INF = 1 << 62
CELL_LIMIT = 2000000


def dp_cap(items, W):
    # dp[c] = max value with total weight <= c.
    dp = [0] * (W + 1)
    if W >= 1500:
        # Wide rows: list comprehensions beat the explicit loop.
        for wi, vi in items:
            add = [b + vi for b in dp[:W + 1 - wi]]
            dp[wi:] = [a if a > b else b for a, b in zip(dp[wi:], add)]
    else:
        # Narrow rows: tight reverse loop wins (avoids per-item temporaries).
        for wi, vi in items:
            d = dp
            for c in range(W, wi - 1, -1):
                if (nv := d[c - wi] + vi) > d[c]:
                    d[c] = nv
    return dp[W]


def dp_val(items, W, sumV):
    # dp[v] = min weight to reach value exactly v.
    dp = [INF] * (sumV + 1)
    dp[0] = 0
    for wi, vi in items:
        d = dp
        for v in range(sumV, vi - 1, -1):
            if (nw := d[v - vi] + wi) < d[v]:
                d[v] = nw
    for v in range(sumV, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def mitm(items, W):
    h = len(items) // 2
    A = items[:h]
    B = items[h:]

    def subsets(it):
        s = [(0, 0)]
        for wi, vi in it:
            s += [(w + wi, v + vi) for w, v in s if w + wi <= W]
        return s

    sa = subsets(A)
    sb = subsets(B)
    sb.sort()
    bw = []
    bv = []
    best = -1
    for w, v in sb:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    ans = 0
    for w, v in sa:
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def frontier(items, W):
    # Exact Pareto-frontier fallback (only if no bound applies).
    pairs = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in pairs if w + wi <= W]
        merged = sorted(pairs + cand)
        pr = []
        best = -1
        for w, v in merged:
            if v > best:
                best = v
                pr.append((w, v))
        pairs = pr
    return pairs[-1][1]


def solve(items, W, sumW, sumV):
    n = len(items)
    if n == 0 or W == 0:
        return 0
    if sumW <= W:
        return sumV
    big = 1 << 62
    c_cap = n * W if n * W <= CELL_LIMIT else big
    c_val = n * sumV if n * sumV <= CELL_LIMIT else big
    c_mitm = (1 << (n // 2)) + (1 << (n - n // 2)) if n <= 30 else big
    # MITM subset ops are Python-level tuple builds (~8x a DP cell); DP costs are tight loops.
    if c_mitm * 8 < c_cap and c_mitm * 8 < c_val:
        return mitm(items, W)
    if c_cap <= c_val:
        return dp_cap(items, W)
    if c_val != big:
        return dp_val(items, W, sumV)
    return frontier(items, W)


def main():
    names = os.listdir('/input')
    name = names[0]
    with open('/input/' + name, 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    t = nums[0]
    p = 1
    out = []
    for _ in range(t):
        n0 = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        sumW = 0
        sumV = 0
        for _ in range(n0):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v:
                items.append((w, v))
                sumW += w
                sumV += v
        out.append(str(solve(items, W, sumW, sumV)))
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + name[:-3] + '.out', 'wb') as f:
        f.write(('\n'.join(out) + '\n').encode())


main()
