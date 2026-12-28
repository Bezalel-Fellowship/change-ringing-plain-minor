"""Every symmetric Plain Minor method: treble plain-hunts, lead of 12,
half-lead change makes 6ths for the treble, lead end makes 1st (12 or 16).
Reports how many have a TRUE plain course that brings all five working
bells through every position (lead head a 5-cycle)."""
import itertools, json
from bells import *

def all_changes():
    out = []
    for mask in range(1 << (N - 1)):
        swaps = [i for i in range(N - 1) if mask >> i & 1]
        if any(b - a == 1 for a, b in zip(swaps, swaps[1:])):
            continue  # overlapping swaps
        if not swaps:
            continue  # the identity is not a change
        out.append(tuple(swaps))
    return out

CH = all_changes()

def name(sw):
    places = [i for i in range(N) if not any(i == s or i == s + 1 for s in sw)]
    return "x" if not places else "".join(str(p + 1) for p in places)

def treble_ok(sw, k):
    """Change k (1-based) of the first half: treble at position k moves to k+1
    for k=1..5, so the pair (k-1,k) 0-based must be swapped. k=6 is the
    half-lead: the treble lies, so position 6 (index 5) must be a place."""
    if k <= 5:
        return (k - 1) in sw
    return all(s != 4 for s in sw)  # index 5 is a place iff no swap (4,5)

def max_rest(rows):
    """Longest run of consecutive rows in which some bell keeps its position."""
    best = 1
    for b in ROUNDS:
        pos = [r.index(b) for r in rows]
        run = 1
        for a, c in zip(pos, pos[1:] + pos[:1]):
            run = run + 1 if a == c else 1
            best = max(best, run)
    return best

def cycle_len(perm):
    """Order of the working-bell permutation lead head -> as a mapping."""
    seen, x, n = set(), 2, 0
    while x not in seen:
        seen.add(x); n += 1
        x = perm[x - 1]
    return n

choices = [[c for c in CH if treble_ok(c, k)] for k in range(1, 7)]
LE = {"12": parse_change("12")[1], "16": parse_change("16")[1]}

total = good = 0
pb_seen = False
methods = []
for half in itertools.product(*choices):
    for le_name, le in LE.items():
        changes = list(half) + list(half[-2::-1]) + [le]
        total += 1
        _, lh = lead(ROUNDS, changes)
        r0, _ = lead(ROUNDS, changes)
        assert [r.index(1) for r in r0] == [0,1,2,3,4,5,5,4,3,2,1,0], half
        if cycle_len(lh) != 5:
            continue
        rows = course(changes)
        if len(rows) != 60 or not is_true(rows):
            continue
        good += 1
        pn = ".".join(name(c) for c in half) + "," + le_name
        if changes == parse_pn("x16x16x16,12"): pb_seen = True
        methods.append({"pn": pn, "rest": max_rest(rows)})

assert pb_seen, "Plain Bob Minor missing: enumeration is blind"
print("candidates:", total, " true 5-lead plain course:", good)
by = {}
for m in methods:
    by[m["rest"]] = by.get(m["rest"], 0) + 1
print("by longest stay in one place:", dict(sorted(by.items())))
json.dump(methods, open("methods.json", "w"), indent=0)
