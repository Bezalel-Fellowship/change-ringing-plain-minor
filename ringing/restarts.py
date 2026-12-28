"""Random-restart DFS for methods the fixed-order search left UNKNOWN.
FOUND verifies itself against all 720 rows, so order cannot make it unsound.
Usage: restarts.py results.json budget [single] [seeds] [cap]"""
import json, random, sys, time
from pairs import *

def rsearch(g, budget, rng, cap):
    P = g.pair; r0 = g.r0
    nodes = 0; path = []
    def dfs(cur, used, depth, left):
        nonlocal nodes
        nodes += 1
        if nodes > cap: raise TimeoutError
        if depth == 59:
            for k in KINDS:
                if (k != "s" or left) and g.succ[cur][k] == r0:
                    path.append(k); return True
            return False
        ks = list(KINDS); rng.shuffle(ks)
        for k in ks:
            if k == "s" and not left: continue
            nx = g.succ[cur][k]
            if used >> P[nx] & 1: continue
            path.append(k)
            if dfs(nx, used | (1 << P[nx]), depth + 1, left - (k == "s")): return True
            path.pop()
        return False
    try:
        return "".join(path) if dfs(r0, 1 << P[r0], 0, budget) else None, nodes
    except TimeoutError:
        return None, nodes

if __name__ == "__main__":
    res = json.load(open(sys.argv[1]))
    budget = int(sys.argv[2])
    single = sys.argv[3] if len(sys.argv) > 3 else "1234"
    seeds = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    cap = int(sys.argv[5]) if len(sys.argv) > 5 else 200_000
    out = {}
    for pn, (r, _, _) in res.items():
        if r != "UNKNOWN": continue
        ch = method_changes(pn); g = Graph(ch, single)
        hit = None
        for s in range(seeds):
            calling, nodes = rsearch(g, budget, random.Random(s), cap)
            if calling:
                verify(ch, calling, single); assert calling.count("s") <= budget
                hit = (s, calling); break
        out[pn] = hit
        print(f"{'FOUND' if hit else 'still?':7} {pn:28} " + (f"seed={hit[0]} {hit[1]}" if hit else ""), flush=True)
    print("restarts:", sum(1 for v in out.values() if v), "found of", len(out))
    json.dump(out, open(f"restarts_{budget}_{single}.json", "w"), indent=0)
