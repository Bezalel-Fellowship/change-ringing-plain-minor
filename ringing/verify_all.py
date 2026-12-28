"""Ring each class's 2-single calling on EVERY method in that class (both singles)
and check all 720 rows: the class argument then carries no weight. Negative
control: the same calling on a method from a DIFFERENT class must fail somewhere."""
import json
from pairs import *
cls = json.load(open("classes.json"))
solved = json.load(open("classes_solved.json"))
ok = 0
for key, single, b0, hit, gap in solved:
    calling = hit[1]
    for pn in cls[key]:
        verify(method_changes(pn), calling, single); ok += 1
print("verified extents:", ok, "(2665 methods x 2 singles =", 2665 * 2, ")")
# negative control
fails = 0
for key, single, b0, hit, gap in solved:
    other = next(k for k in cls if k != key and k[-2:] == key[-2:])
    try:
        verify(method_changes(cls[other][0]), hit[1], single)
    except (AssertionError, RuntimeError):
        fails += 1
print("negative control: callings rung on another class's method failed", fails, "of", len(solved))
