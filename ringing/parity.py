"""Check the premise of the even-singles argument on every method: the lead-head
step for plain and bob has one parity and the single's step the other. Parity is
computed by counting inversions of the actual lead head, not from swap counts."""
import json
from bells import *
from singles import method_changes, BOB, SINGLE

def parity(p):
    return sum(1 for i in range(len(p)) for j in range(i+1, len(p)) if p[i] > p[j]) % 2

def head(changes, end):
    r = ROUNDS
    for sw in changes[:-1]:
        r = apply(r, sw)
    return apply(r, end)

ok = bad = 0
seen = set()
for m in json.load(open("methods.json")):
    ch = method_changes(m["pn"])
    pp, pb, ps = (parity(head(ch, e)) for e in (ch[-1], BOB, SINGLE["1234"]))
    seen.add((pp, pb, ps))
    if pp == pb == 0 and ps == 1: ok += 1
    else: bad += 1
# negative control: a deliberately odd 'call' (one swap, 12 -> 1234-like) must flip
assert parity((2,1,3,4,5,6)) == 1 and parity(ROUNDS) == 0
print("methods", ok + bad, "premise holds", ok, "fails", bad, "patterns", seen)
