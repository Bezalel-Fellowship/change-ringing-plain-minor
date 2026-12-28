"""Per (lead head, lead end) class, for single 1234 and 1456: bob-only must be
NONE; find a 2-single extent by random restarts (self-verifying), recording the
gap between singles (predicted 30). A class with no 2-single find is reported
as such, not as NONE."""
import json, random
from pairs import *
from restarts import rsearch
cls = json.load(open("classes.json"))
rows = []
for key, pns in sorted(cls.items(), key=lambda kv: (kv[0][-2:], kv[0])):
    ch = method_changes(pns[0])
    for single in ("1234", "1456"):
        g = Graph(ch, single)
        b0 = search(g, 0)[0]
        hit = None
        for s in range(200):
            calling, _ = rsearch(g, 2, random.Random(s), 200_000)
            if calling:
                verify(ch, calling, single); hit = (s, calling); break
        gap = None
        if hit:
            si = [i for i, k in enumerate(hit[1]) if k == "s"]
            assert len(si) == 2; gap = si[1] - si[0]
        print(f"{key:10} single={single} bob-only={b0:5} two-single={'FOUND seed '+str(hit[0]) if hit else 'not found'} gap={gap}" + (f"  {hit[1]}" if hit else ""), flush=True)
        rows.append((key, single, b0, hit, gap))
json.dump(rows, open("classes_solved.json", "w"), indent=0)
