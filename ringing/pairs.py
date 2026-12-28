"""Extent search on the 120 treble-leading heads, one head per pair.

A lead's rows equal those of the lead headed by its own lead end (palindrome),
so heads pair up, rows partition into the 60 pairs, and an extent is a single
60-step cycle from rounds taking one head from each pair.

Pruning (theorem-free): every unvisited pair must still be ENTERABLE -- some
member must have a predecessor that is the current head or a head in another
unvisited pair, via a call still allowed -- and the cycle must still be able to
CLOSE to rounds. Outcomes FOUND / NONE / UNKNOWN; a FOUND is re-rung by
bells.course() and checked against all 720 permutations."""
import itertools, json, sys, time
from bells import *

ALL = list(itertools.permutations(ROUNDS))
HEADS = [p for p in ALL if p[0] == 1]
HI = {h: i for i, h in enumerate(HEADS)}
BOB = parse_change("14")[1]
SINGLES = {"1234": parse_change("1234")[1], "1456": parse_change("1456")[1]}
KINDS = "pbs"


def method_changes(pn):
    if "." not in pn.split(",")[0] and "x" in pn:
        return parse_pn(pn)
    half, le = pn.split(",")
    ch = [parse_change(t)[1] for t in half.split(".")]
    return ch + ch[-2::-1] + [parse_change(le)[1]]


class Graph:
    def __init__(self, changes, single="1234"):
        assert len(changes) == 12
        body = changes[:-1]
        ends = {"p": changes[-1], "b": BOB, "s": SINGLES[single]}
        self.succ = []          # succ[i][k] -> head index
        self.pair = [None] * 120
        npairs = 0
        for i, h in enumerate(HEADS):
            r = h
            for sw in body:
                r = apply(r, sw)
            j = HI[r]           # the lead END row is the partner head
            if self.pair[i] is None:
                assert self.pair[j] is None
                self.pair[i] = self.pair[j] = npairs
                npairs += 1
            self.succ.append({k: HI[apply(r, e)] for k, e in ends.items()})
        assert npairs == 60, npairs
        self.pred = [[] for _ in range(120)]
        for i in range(120):
            for k in KINDS:
                self.pred[self.succ[i][k]].append((i, k))
        self.members = [[] for _ in range(60)]
        for i in range(120):
            self.members[self.pair[i]].append(i)
        self.r0 = HI[ROUNDS]


def search(g, budget, cap=5_000_000, prune=True):
    P = g.pair
    nodes = 0
    path = []
    r0 = g.r0
    start_pair = P[r0]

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
                        ok = True
                        break
                if ok:
                    break
            if not ok:
                return False
        # closing: someone (current or an unused-pair head) can step to rounds
        for (src, k) in g.pred[r0]:
            if k == "s" and left == 0:
                continue
            if src == cur or not used >> P[src] & 1:
                return True
        return False

    def dfs(cur, used, depth, left):
        nonlocal nodes
        nodes += 1
        if nodes > cap:
            raise TimeoutError
        if depth == 59:
            for k in KINDS:
                if (k != "s" or left) and g.succ[cur][k] == r0:
                    path.append(k)
                    return True
            return False
        if prune and not alive(cur, used, left):
            return False
        for k in KINDS:
            if k == "s" and not left:
                continue
            nx = g.succ[cur][k]
            q = P[nx]
            if used >> q & 1:
                continue
            path.append(k)
            if dfs(nx, used | (1 << q), depth + 1, left - (k == "s")):
                return True
            path.pop()
        return False

    try:
        found = dfs(r0, 1 << start_pair, 0, budget)
    except TimeoutError:
        return "UNKNOWN", None, nodes
    if not found:
        return "NONE", None, nodes
    return "FOUND", "".join(path), nodes


def verify(changes, calling, single="1234"):
    rows = course(changes, call={"b": BOB, "s": SINGLES[single]},
                  calls=[None if c == "p" else c for c in calling])
    assert len(rows) == 720 and set(rows) == set(ALL), "FOUND but not an extent"


if __name__ == "__main__":
    maxrest = int(sys.argv[1])
    budget = int(sys.argv[2])
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 5_000_000
    single = sys.argv[4] if len(sys.argv) > 4 else "1234"
    methods = [m for m in json.load(open("methods.json")) if m["rest"] <= maxrest]
    out, tally, t0 = {}, {}, time.time()
    for m in methods:
        ch = method_changes(m["pn"])
        res, calling, nodes = search(Graph(ch, single), budget, cap)
        if res == "FOUND":
            verify(ch, calling, single)
            assert calling.count("s") <= budget
        out[m["pn"]] = (res, calling, nodes)
        tally[res] = tally.get(res, 0) + 1
        print(f"{res:8} {m['pn']:28} nodes={nodes}" + (f"  {calling}" if calling else ""), flush=True)
    print("maxrest", maxrest, "budget", budget, "single", single, "->", tally, f"{time.time()-t0:.0f}s")
    json.dump(out, open(f"pairs_{maxrest}_{budget}_{single}.json", "w"), indent=0)
