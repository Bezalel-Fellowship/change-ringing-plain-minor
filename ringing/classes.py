"""Group methods by (lead head, lead-end change). Claim: the extent question
(given the calls) depends only on that, because pairs and steps do. Test it
by building each method's Graph and checking that methods in one class have
IDENTICAL succ tables and pairings, and different classes do not collide."""
import json
from pairs import *

ms = json.load(open("methods.json"))
cls = {}
for m in ms:
    ch = method_changes(m["pn"])
    _, lh = lead(ROUNDS, ch)
    key = ("".join(map(str, lh)), m["pn"].split(",")[1])
    g = Graph(ch)
    sig = (tuple(tuple(sorted(s.items())) for s in g.succ), tuple(g.pair))
    c = cls.setdefault(key, {"sig": sig, "n": 0, "n88": 0, "pns": []})
    assert c["sig"] == sig, ("same class, different graph", key, m["pn"])
    c["n"] += 1; c["n88"] += m["rest"] <= 2; c["pns"].append(m["pn"])
sigs = [c["sig"] for c in cls.values()]
assert len(set(sigs)) == len(sigs), "two classes share a graph"
print(len(ms), "methods in", len(cls), "classes (lead head, lead end):")
for k, c in sorted(cls.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    print(f"  {k[0]} {k[1]:3}  methods={c['n']:5}  ringable(<=2 rest)={c['n88']:3}  e.g. {c['pns'][0]}")
json.dump({f"{k[0]},{k[1]}": c["pns"] for k, c in cls.items()}, open("classes.json", "w"), indent=0)
