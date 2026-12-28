"""Is a lead's head the same parity as its own lead-end row (its pair partner)?
If so, bob-only touches (even steps from rounds) live on 60 even heads = 30 pairs,
so they hold at most 30 leads: no bob-only 720 by counting, before any theorem."""
import json
from pairs import *
from parity import parity

same = diff = 0
for m in json.load(open("methods.json")):
    g = Graph(method_changes(m["pn"]))
    for i in range(120):
        partner = [j for j in g.members[g.pair[i]] if j != i][0]
        if parity(HEADS[i]) == parity(HEADS[partner]): same += 1
        else: diff += 1
    # reachable set from rounds by p,b only
    seen, stack = {g.r0}, [g.r0]
    while stack:
        x = stack.pop()
        for k in "pb":
            y = g.succ[x][k]
            if y not in seen: seen.add(y); stack.append(y)
    assert len(seen) == 60 and all(parity(HEADS[x]) == 0 for x in seen), m
    assert len({g.pair[x] for x in seen}) == 30, m
print("head/partner same parity:", same, " different:", diff)
print("every method: bob-only reaches exactly 60 even heads in exactly 30 pairs")
