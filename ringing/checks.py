"""Attack the pruning: over-pruning shows up as a false NONE, never a false FOUND.
1. Identical callings: same DFS order, so a sound prune returns the SAME calling
   wherever the unpruned search found one.
2. Completion counts: fix a prefix of a known extent, count ALL completions
   pruned and unpruned; they must be equal. Also a positive control: the count
   must be >= 1 (the extent we took the prefix from)."""
import json, sys
from pairs import *

def count_completions(g, prefix, budget, prune, cap=50_000_000):
    P = g.pair
    r0 = g.r0
    cur, used, left = r0, 1 << P[r0], budget
    for k in prefix:
        cur = g.succ[cur][k]
        assert not used >> P[cur] & 1, "prefix not true"
        used |= 1 << P[cur]
        left -= (k == "s")
    depth0 = len(prefix)
    count = 0
    nodes = 0

    # re-use search()'s alive() by a tiny local copy (identical logic)
    def alive(cur, used, left):
        for q in range(60):
            if used >> q & 1:
                continue
            ok = False
            for m in g.members[q]:
                for (src, k) in g.pred[m]:
                    if k == "s" and left == 0:
                        continue
                    if src == cur or (P[src] != q and not used >> P[src] & 1):
                        ok = True; break
                if ok: break
            if not ok:
                return False
        for (src, k) in g.pred[r0]:
            if k == "s" and left == 0:
                continue
            if src == cur or not used >> P[src] & 1:
                return True
        return False

    def dfs(cur, used, depth, left):
        nonlocal count, nodes
        nodes += 1
        assert nodes < cap
        if depth == 59:
            for k in KINDS:
                if (k != "s" or left) and g.succ[cur][k] == r0:
                    count += 1
            return
        if prune and not alive(cur, used, left):
            return
        for k in KINDS:
            if k == "s" and not left:
                continue
            nx = g.succ[cur][k]
            if used >> P[nx] & 1:
                continue
            dfs(nx, used | (1 << P[nx]), depth + 1, left - (k == "s"))

    dfs(cur, used, depth0, left)
    return count, nodes


if __name__ == "__main__":
    old = json.load(open("singles_2_2.json"))
    new = json.load(open("pairs_2_2.json"))
    same = diff = 0
    for pn, (r, calling, _) in old.items():
        if r == "FOUND":
            if new[pn][1] == calling: same += 1
            else:
                diff += 1; print("CALLING DIFFERS", pn, calling, new[pn])
    print(f"1. identical callings: {same} same, {diff} differ")
    plen = int(sys.argv[1]) if len(sys.argv) > 1 else 35
    tested = 0
    for pn, (r, calling, _) in list(old.items()):
        if r != "FOUND":
            continue
        g = Graph(method_changes(pn))
        for cut in (plen, plen + 5):
            a, na = count_completions(g, calling[:cut], 2, True)
            b, nb = count_completions(g, calling[:cut], 2, False)
            assert b >= 1, ("control: the source extent itself not counted", pn)
            assert a == b, ("OVER-PRUNING", pn, cut, a, b)
            tested += 1
            print(f"2. {pn:28} prefix {cut}: completions pruned={a} unpruned={b} nodes {na}/{nb}", flush=True)
    print(f"2. completion counts equal on {tested} prefixes")
