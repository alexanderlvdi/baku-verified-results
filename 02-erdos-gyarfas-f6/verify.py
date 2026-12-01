#!/usr/bin/env python3
"""Verify the f(6) <= 8692 cubic-graph certificate.

Object: a simple 3-regular graph on N = 8692 vertices, given as an edge list
(cand_8692.edges) and a partition into 3-port blocks (cand_8692.blocks), with
no cycle of length 4, 8, 16, 32 or 64.

Method (window lemma): each block is joined to the rest by exactly 3 edges at
3 distinct vertices, so a cycle meets any block it visits at most once. Hence a
cycle either lies inside one block (checked: no internal cycle of a forbidden
length) or projects to a cycle of the quotient, with total length
l + sum of simple path lengths inside the visited blocks. The code walks all
quotient cycles short enough to reach 2^K and checks the exact Minkowski sums.
Longer quotient cycles already exceed 2^K. Everything is exact; stdlib only.

This is an UPPER BOUND on f(6): it says nothing about cycles of length 128+.

usage: python3 verify.py            (uses the two files next to this script)
Exit 0 iff the object passes.
"""

import hashlib
import os
import sys
from collections import defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
SHA256 = {
    "cand_8692.edges": "3fa71d9189d4d5a59b653ba02e5ed8d792c38af99240423211d9980255e379b5",
    "cand_8692.blocks": "16e68af795f666d70f6c7ec6d379cb841322c0b6adb0600f6edd70d81e9241df",
}


def main(fe, fb, K):
    T = {2**j for j in range(2, K + 1)}
    TOP = 2**K
    t = open(fe).read().split()
    N, M = int(t[0]), int(t[1])
    E = [(int(t[2 + 2 * i]), int(t[3 + 2 * i])) for i in range(M)]
    adj = defaultdict(set)
    for a, b in E:
        if a == b or b in adj[a]:
            return "FAIL", "loop or multi-edge"
        adj[a].add(b)
        adj[b].add(a)
    if len(adj) != N or any(len(adj[v]) != 3 for v in range(N)):
        return "FAIL", "not cubic"
    blk = {}
    for line in open(fb):
        v, b = map(int, line.split())
        blk[v] = b
    mem = defaultdict(list)
    for v in range(N):
        mem[blk[v]].append(v)
    S = {}
    qadj = defaultdict(dict)
    smin = 10**9
    cache = {}
    for b, vs in mem.items():
        out = [(v, w) for v in vs for w in adj[v] if blk[w] != b]
        if len(out) != 3 or len({v for v, _ in out}) != 3:
            return "FAIL", f"block {b} not a 3-port gadget"
        vs = sorted(vs)
        idx = {v: i for i, v in enumerate(vs)}
        key = (
            tuple(sorted((idx[a], idx[c]) for a in vs for c in adj[a] if c in idx)),
            tuple(sorted(idx[v] for v, _ in out)),
        )
        if key in cache:
            spec_i, paths_i = cache[key]
            if spec_i & T:
                return (
                    "FAIL",
                    f"block {b} has internal cycle lengths {sorted(spec_i & T)}",
                )
            for v, w in out:
                if blk[w] in qadj[b]:
                    return "FAIL", "quotient has multi-edge"
                qadj[b][blk[w]] = v
            for (p, q), st in paths_i.items():
                S[(b, vs[p], vs[q])] = st
                smin = min(smin, min(st))
            continue
        vset = set(vs)
        spec = set()
        paths = defaultdict(set)

        def dfs(s, v, d, seen, ports):
            for w in adj[v]:
                if w not in vset:
                    continue
                if w == s and d >= 3:
                    spec.add(d)
                if w in seen:
                    continue
                if w in ports and w != s:
                    paths[(s, w)].add(d)
                seen.add(w)
                dfs(s, w, d + 1, seen, ports)
                seen.discard(w)

        ports = {v for v, _ in out}
        for s in vs:
            dfs(s, s, 1, {s}, ports if s in ports else set())
        if spec & T:
            return "FAIL", f"block {b} has internal cycle lengths {sorted(spec & T)}"
        for v, w in out:
            if blk[w] in qadj[b]:
                return "FAIL", "quotient has multi-edge"
            qadj[b][blk[w]] = v
        for (p, q), st in paths.items():
            S[(b, p, q)] = st
            smin = min(smin, min(st))
        cache[key] = (spec, {(idx[p], idx[q]): st for (p, q), st in paths.items()})

    LMAX = TOP // (1 + smin)
    nb = sorted(mem)

    def bfs(s):
        d = {s: 0}
        dq = deque([s])
        while dq:
            x = dq.popleft()
            for y in qadj[x]:
                if y not in d:
                    d[y] = d[x] + 1
                    dq.append(y)
        return d

    ncyc = 0
    for s in nb:
        ds = bfs(s)
        path = [s]

        def go(x):
            nonlocal ncyc
            for y in qadj[x]:
                if y == s and len(path) >= 3 and path[1] < path[-1]:
                    ncyc += 1
                    l = len(path)
                    reach = {l}
                    for i in range(l):
                        xb, pr, nx = path[i], path[i - 1], path[(i + 1) % l]
                        st = (
                            S[(xb, qadj[xb][pr], qadj[xb][nx])]
                            if (xb, qadj[xb][pr], qadj[xb][nx]) in S
                            else S[(xb, qadj[xb][nx], qadj[xb][pr])]
                        )
                        reach = {r + z for r in reach for z in st if r + z <= TOP}
                    if reach & T:
                        return (
                            f"quotient cycle {path} gives lengths {sorted(reach & T)}"
                        )
                    continue
                if (
                    y <= s
                    or y in path
                    or len(path) >= LMAX
                    or ds.get(y, 10**9) > LMAX - len(path)
                ):
                    continue
                path.append(y)
                r = go(y)
                path.pop()
                if r:
                    return r
            return None

        r = go(s)
        if r:
            return "FAIL", r
    return (
        "PASS",
        f"N={N} blocks={len(mem)} smin={smin} quotient cycles checked (len<={LMAX})={ncyc}",
    )


if __name__ == "__main__":
    for name, want in SHA256.items():
        got = hashlib.sha256(open(os.path.join(HERE, name), "rb").read()).hexdigest()
        if got != want:
            print(f"FAIL sha256 {name}: {got} != {want}")
            sys.exit(1)
        print(f"PASS sha256 {name}")
    fe = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "cand_8692.edges")
    fb = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "cand_8692.blocks")
    K = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    v, why = main(fe, fb, K)
    print(why)
    print("VERDICT:", v)
    sys.exit(0 if v == "PASS" else 1)
