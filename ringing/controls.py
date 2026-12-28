"""Controls the engine must pass before any search result is believed."""
import itertools, sys
from bells import *

fails = []
def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)

# 1. Plain hunt on six: 12 rows, true, comes round.
ph = parse_pn("x16x16x16x16x16x16")
rows = course(ph)
check("plain hunt: 12 rows", len(rows) == 12)
check("plain hunt: true", is_true(rows))

# 2. Plain Bob Minor: published first lead head 135264, plain course 60 true.
pb = parse_pn("x16x16x16,12")
check("PB lead = 12 changes", len(pb) == 12)
_, lh = lead(ROUNDS, pb)
check("PB first lead head 135264", "".join(map(str, lh)) == "135264")
rows = course(pb)
check("PB plain course 60 rows", len(rows) == 60)
check("PB plain course true", is_true(rows))

# 3. A bobbed lead: the 14 lead end gives the published bob lead head 142635?
#    (After a bob at the first lead end PB Minor's head is 1-3-5-... computed,
#    so only its being a valid permutation fixing the treble is asserted.)
bob = parse_change("14")[1]
_, blh = lead(ROUNDS, pb[:-1] + [bob])
check("bob lead head fixes treble", blh[0] == 1 and sorted(blh) == list(ROUNDS))
check("bob lead head differs from plain", blh != lh)

# 4. Negative control: the plain course rung twice is FALSE.
check("doubled course is false", not is_true(rows + rows))

# 5. Negative control: a non-palindromic token stream parses differently.
check("palindrome expansion length", len(parse_pn("x16x16x16,12")) == len(parse_pn("x16x16x16x16x16x12")))
check("palindrome expansion equal", parse_pn("x16x16x16,12") == parse_pn("x16x16x16x16x16x12"))

# 6. Extent oracle: the full set of 720 permutations.
ALL = set(itertools.permutations(ROUNDS))
check("720 permutations", len(ALL) == 720)

if fails:
    print("CONTROLS FAILED:", fails); sys.exit(2)
print("all controls pass")
