"""Minimum number of singles for a true 720 of each Plain Minor method.

Same lead-head DFS as extent.py, with a budget on singles. Outcomes are
FOUND / NONE / UNKNOWN per budget, never two-valued. A FOUND is re-rung from
the calling by bells.course() and checked against all 720 permutations, and
its single count is checked against the budget independently.

Parity fact (proved in the notes, checked here): every lead-end change of a
plain lead or a bob is two swaps (even); a single 1234 is one swap (odd). The
lead head of each step is body*end, so a single flips the step's parity, and
the 60 steps compose to the identity. Hence the number of singles is EVEN.
The search does not know this; budget 1 must still come back NONE."""
import itertools, json, sys, time
from bells import *

ALL = list(itertools.permutations(ROUNDS))
IDX = {p: i for i, p in enumerate(ALL)}
SINGLE = {"1234": parse_change("1234")[1], "1456": parse_change("1456")[1]}
BOB = parse_change("14")[1]


def search(changes, budget, single="1234", cap=5_000_000, exact=False):
    le_plain = changes[-1]
    body = changes[:-1]
    ends = {"p": le_plain, "b": BOB, "s": SINGLE[single]}
    cache = {}

    def lead_of(lh):
        if lh not in cache:
            rows = [lh]
            r = lh
            for sw in body:
                r = apply(r, sw)
                rows.append(r)
            mask = 0
            for x in rows:
                mask |= 1 << IDX[x]
            nxt = {k: apply(r, e) for k, e in ends.items()}
            cache[lh] = (mask, nxt)
        return cache[lh]

    last = 720 // len(changes) - 1
    nodes = 0
    path = []

    def dfs(lh, used, depth, left):
        nonlocal nodes
        nodes += 1
        if nodes > cap:
            raise TimeoutError
        mask, nxt = lead_of(lh)
        if used & mask:
            return False
        used |= mask
        kinds = "pbs" if left else "pb"
        if depth == last:
            for k in kinds:
                if nxt[k] == ROUNDS and (not exact or left - (k == "s") == 0):
                    path.append(k)
                    return True
            return False
        for k in kinds:
            if nxt[k] == ROUNDS:
                continue
            path.append(k)
            if dfs(nxt[k], used, depth + 1, left - (k == "s")):
                return True
            path.pop()
        return False

    try:
        found = dfs(ROUNDS, 0, 0, budget)
    except TimeoutError:
        return "UNKNOWN", None, nodes
    if not found:
        return "NONE", None, nodes
    calling = "".join(path)
    assert calling.count("s") <= budget
    rows = course(changes, call={"b": BOB, "s": ends["s"]},
                  calls=[None if c == "p" else c for c in calling])
    assert len(rows) == 720 and set(rows) == set(ALL), "FOUND but not an extent"
    return "FOUND", calling, nodes


def method_changes(pn):
    half, le = pn.split(",")
    ch = [parse_change(t)[1] for t in half.split(".")]
    return ch + ch[-2::-1] + [parse_change(le)[1]]


if __name__ == "__main__":
    maxrest = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 5_000_000
    methods = [m for m in json.load(open("methods.json")) if m["rest"] <= maxrest]
    out, tally, t0 = {}, {}, time.time()
    for m in methods:
        res, calling, nodes = search(method_changes(m["pn"]), budget, cap=cap)
        out[m["pn"]] = (res, calling, nodes)
        tally[res] = tally.get(res, 0) + 1
        print(f"{res:8} {m['pn']:28} nodes={nodes}" + (f"  {calling}" if calling else ""), flush=True)
    print("maxrest", maxrest, "budget", budget, "->", tally, f"{time.time()-t0:.0f}s")
    json.dump(out, open(f"singles_{maxrest}_{budget}.json", "w"), indent=0)
