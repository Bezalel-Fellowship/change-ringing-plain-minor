"""Bob-only (and optionally bob-and-single) true extents of each method.

A lead's 12 rows are fixed by its lead head; a call changes only which lead
head comes NEXT. So an extent is a cycle of 60 lead heads from rounds whose
leads are pairwise disjoint. DFS with rows as a 720-bit mask. Three outcomes,
never two: FOUND (re-rung from the calling and checked against all 720
permutations), NONE (search exhausted), UNKNOWN (node cap hit)."""
import itertools, json, sys, time
from bells import *

ALL = list(itertools.permutations(ROUNDS))
IDX = {p: i for i, p in enumerate(ALL)}
CALLS = {"p": None, "b": parse_change("14")[1], "s": parse_change("1234")[1]}


def search(changes, kinds="pb", cap=2_000_000):
    le_plain = changes[-1]
    body = changes[:-1]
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
            nxt = {k: apply(r, le_plain if k == "p" else CALLS[k]) for k in kinds}
            cache[lh] = (mask, nxt, len(set(rows)) == len(changes))
        return cache[lh]

    nodes = 0
    path = []
    assert 720 % len(changes) == 0, "lead length must divide 720"
    last = 720 // len(changes) - 1

    def dfs(lh, used, depth):
        nonlocal nodes
        nodes += 1
        if nodes > cap:
            raise TimeoutError
        mask, nxt, ok = lead_of(lh)
        if not ok or used & mask:
            return False
        used |= mask
        if depth == last:
            for k in kinds:
                if nxt[k] == ROUNDS:
                    path.append(k)
                    return True
            return False
        for k in kinds:
            if nxt[k] == ROUNDS:
                continue  # came round early: not an extent
            path.append(k)
            if dfs(nxt[k], used, depth + 1):
                return True
            path.pop()
        return False

    try:
        found = dfs(ROUNDS, 0, 0)
    except TimeoutError:
        return "UNKNOWN", None, nodes
    if not found:
        return "NONE", None, nodes
    calling = "".join(path)
    # Independent re-check: ring it from the calling with the bells.py engine.
    callmap = {"b": CALLS["b"], "s": CALLS["s"]}
    rows = course(changes, call=callmap,
                  calls=[None if c == "p" else c for c in calling])
    assert len(rows) == 720 and set(rows) == set(ALL), "FOUND but not an extent"
    return "FOUND", calling, nodes


if __name__ == "__main__":
    kinds = sys.argv[1] if len(sys.argv) > 1 else "pb"
    maxrest = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    methods = [m for m in json.load(open("methods.json")) if m["rest"] <= maxrest]
    out = {}
    t0 = time.time()
    for m in methods:
        half, le = m["pn"].split(",")
        toks = half.split(".")
        ch = [parse_change(t)[1] for t in toks]
        changes = ch + ch[-2::-1] + [parse_change(le)[1]]
        res, calling, nodes = search(changes, kinds)
        out[m["pn"]] = (res, calling, nodes)
        print(f"{res:8} {m['pn']:28} nodes={nodes}" + (f"  {calling}" if calling else ""), flush=True)
    tally = {}
    for r, _, _ in out.values():
        tally[r] = tally.get(r, 0) + 1
    print("kinds", kinds, "maxrest", maxrest, "->", tally, f"{time.time()-t0:.0f}s")
    json.dump(out, open(f"extents_{kinds}_{maxrest}.json", "w"), indent=0)
