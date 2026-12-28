"""Treble-dodging Minor methods from memory: is a bob-only 720 possible?
Each place notation is validated (treble dodging path, true 5-lead plain
course) before it is searched, so a misremembered method is reported as such
rather than searched as if it were the real one."""
from extent import *

TB_PATH = [0,1,0,1,2,3,2,3,4,5,4,5, 5,4,5,4,3,2,3,2,1,0,1,0]
RECALLED = {
    "Cambridge S":  "x36x14x12x36x14x56,12",
    "Primrose S":   "x36x14x12x36x14x56,16",
    "Kent TB":      "34x34.16x12x16x12x16,12",
    "Oxford TB":    "34x34.16x12x16x34x16,12",
    "London S":     "36x36.14x12x36.14x14.36,12",
    "Norwich S":    "x34x14x12x36x34x16,16",
    "Ipswich S":    "x36x14x12x16x14x56,12",
    "Beverley S":   "x36x16x56x36x14x56,12",
    "Surfleet S":   "x36x16x56x36x14x56,16",
    "Bourne S":     "x36x14x12x36x14x56,16",
}
for name, pn in RECALLED.items():
    try:
        ch = parse_pn(pn)
    except Exception as e:
        print(f"{name:12} parse error {e}"); continue
    if len(ch) != 24:
        print(f"{name:12} {len(ch)} changes, not 24 -- misremembered"); continue
    r0, lh = lead(ROUNDS, ch)
    if [r.index(1) for r in r0] != TB_PATH:
        print(f"{name:12} treble does not treble-dodge -- misremembered"); continue
    pc = course(ch)
    if len(pc) != 120 or not is_true(pc):
        print(f"{name:12} plain course {len(pc)} rows, true={is_true(pc)} -- not a 5-lead true course"); continue
    for kinds in ("pb", "pbs"):
        res, calling, nodes = search(ch, kinds, cap=3_000_000)
        print(f"{name:12} {kinds:4} {res:8} nodes={nodes}" + (f"  {calling}" if calling else ""))
