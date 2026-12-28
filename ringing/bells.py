"""Change ringing on 6 bells (Minor): rows, place notation, methods, truth.

A row is a tuple of bell numbers in ringing order. A change swaps every
adjacent pair of positions EXCEPT those marked as places. Place notation:
'x' (or '-') = swap every pair; '12' = bells in positions 1 and 2 lie still,
the rest swap in pairs. A method's lead is its place notation; the lead END
change is the last one, and the lead HEAD is the row after it.
"""
N = 6
ROUNDS = tuple(range(1, N + 1))


def parse_change(tok):
    """Places (0-based) for one change token, checked for validity."""
    if tok in ("x", "-"):
        places = set()
    else:
        places = {int(c) - 1 for c in tok}
    # Fill in implied places at the edges (standard convention: '1' on six
    # bells means 16 when swaps would leave the top bell alone).
    i = 0
    swaps = []
    while i < N:
        if i in places:
            i += 1
            continue
        if i + 1 < N and (i + 1) not in places:
            swaps.append(i)
            i += 2
        else:
            places.add(i)  # implied place
            i += 1
    return frozenset(places), tuple(swaps)


def apply(row, swaps):
    r = list(row)
    for i in swaps:
        r[i], r[i + 1] = r[i + 1], r[i]
    return tuple(r)


def parse_pn(pn):
    """'x16x16x16,12' style: comma = palindrome the first half, then add."""
    def toks(s):
        out, cur = [], ""
        for ch in s:
            if ch in "x-.":
                if cur:
                    out.append(cur)
                    cur = ""
                if ch in "x-":
                    out.append("x")
            else:
                cur += ch
        if cur:
            out.append(cur)
        return out
    if "," in pn:
        half, le = pn.split(",")
        h = toks(half)
        seq = h + h[-2::-1] + toks(le)
    else:
        seq = toks(pn)
    return [parse_change(t)[1] for t in seq]


def lead(row, changes):
    """Rows of one lead starting at `row` (inclusive), and the next lead head."""
    rows = [row]
    for sw in changes[:-1]:
        row = apply(row, sw)
        rows.append(row)
    nxt = apply(row, changes[-1])
    return rows, nxt


def course(changes, start=ROUNDS, call=None, calls=None, max_leads=1000):
    """Ring leads from `start`; `calls[i]` (None/'b'/'s') replaces lead i's
    last change with call[...] ; stop when back at start. Returns all rows."""
    rows = []
    row = start
    for i in range(max_leads):
        ch = list(changes)
        c = calls[i] if calls and i < len(calls) else None
        if c:
            ch[-1] = call[c]
        r, row = lead(row, ch)
        rows.extend(r)
        if row == start:
            return rows
    raise RuntimeError("did not come round")


def is_true(rows):
    return len(rows) == len(set(rows))
