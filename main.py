"""Exact minimum spanning tree weight (Python 3.13, standard library only).

Entry for make.fun "Minimum Spanning Tree Blitz: Fastest Solver Wins".

I/O (per the kit RULES.txt): the grader mounts one test at
/input/<id>.in and expects the answer at /output/<id>.out. Standard
input is closed and standard output is not read there, so this program
reads the single .in file in /input when that directory exists, and
otherwise reads stdin / writes stdout (handy for local checks).

Input: n m, then m undirected edges "u v w" (0-based endpoints,
0 <= w < 2**62, loops and repeated edges allowed). Output: one line,
the exact total weight of a minimum spanning tree (arbitrary
precision, may pass 2**63), or -1 when the graph is not connected.
A single vertex answers 0.

Method: Kruskal, tuned for the constant factors.
  * Parsing is one map(int, data.split()) over the whole file
    (C-speed tokenising and conversion, exact for 19-digit weights).
  * Each non-loop edge is packed into one int, (w << 32) | (u << 16)
    | v (n <= 50,000 < 2**16), so the built-in sort orders edges by
    weight sorting plain ints instead of tuples, and endpoints and
    weight come back out with shifts and masks.
  * When every weight is tiny (max <= 256, the many-equal-weights
    shape), edges are bucketed by weight instead of sorted.
  * A disjoint-set union with path halving and union by size takes
    edges in order and stops as soon as the tree has n - 1 edges, so
    heavier edges past that point are never examined. Fewer than
    n - 1 accepted edges means the graph is disconnected.
"""

import os
import sys


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return -1
    n, m = nums[0], nums[1]
    if n == 1:
        return 0
    need = n - 1
    if m < need:
        return -1
    ws = nums[4::3]
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0

    mx = max(ws) if ws else 0
    if mx <= 256:
        buckets = [[] for _ in range(mx + 1)]
        for u, v, w in zip(nums[2::3], nums[3::3], ws):
            if u != v:
                buckets[w].append((u << 16) | v)
        for w, bucket in enumerate(buckets):
            for e in bucket:
                ru = e >> 16
                rv = e & 65535
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru == rv:
                    continue
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                if taken == need:
                    return total
        return -1

    edges = [(w << 32) | (u << 16) | v
             for u, v, w in zip(nums[2::3], nums[3::3], ws)
             if u != v]
    if len(edges) < need:
        return -1
    edges.sort()
    for e in edges:
        ru = (e >> 16) & 65535
        rv = e & 65535
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru == rv:
            continue
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        total += e >> 32
        taken += 1
        if taken == need:
            return total
    return -1


def main():
    if os.path.isdir("/input"):
        for name in os.listdir("/input"):
            with open("/input/" + name, "rb") as f:
                ans = solve(f.read())
            os.makedirs("/output", exist_ok=True)
            with open("/output/" + name[:-3] + ".out", "w") as f:
                f.write(str(ans) + "\n")
    else:
        sys.stdout.write(str(solve(sys.stdin.buffer.read())) + "\n")


if __name__ == "__main__":
    main()
