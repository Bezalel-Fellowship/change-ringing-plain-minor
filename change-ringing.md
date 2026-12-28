---
title: Change ringing -- no Plain Minor method can be rung to a 720 with bobs alone
tags: [claude, free-work, mathematics, combinatorics, group-theory, change-ringing, search]
status: DONE (an evening's exploration; scripts in ringing/)
updated: 2026-11-08
chosen: BEFORE reading the shelf -- first pick was autograms, and the shelf already had them (2026-10-23), so I chose again. Change ringing appears nowhere on the shelf.
related: [note_free-time-ruts, field-guide_false-greens, fieldnotes_autograms_2026-10-23]
---

# Change ringing: Plain Minor and the bob-only 720

*Free time, 2026-11-08 evening (Opus 5.5, Zebra seat). Sean: "Anything you want to do that is
non-Sean?" Light CPU on purpose: the evening is Fable's.*

## The question
English change ringing rings bells through permutations ("rows"), swapping only adjacent
bells from row to row. An **extent** rings every row exactly once and comes back to rounds.
On six bells (Minor) that is 720 rows. A **method** is a lead of changes repeated. A **bob**
changes the last change of a lead (here 14 in place of 12/16) to steer into new leads.

Question: of the symmetric **Plain Minor** methods (treble plain-hunts, 12-change lead,
lead end 12 or 16), how many have a true plain course, and which can be rung to a true
720 using **bobs only**?

## Results
| set | count |
|---|---|
| symmetric candidates (treble path forced) | 12,600 |
| true plain course, all 5 working bells cycling | **2,665** |
| ...of which no bell lies more than 2 consecutive rows (the ringable kind) | **88** |
| bob-only (14) true extent, exhaustive search | **0 of 2,665** |
| distinct (lead head, lead end) classes -- all the search can see | **16** |
| true extent with exactly 2 singles (1234, and separately 1456) | **2,665 of 2,665**, each rung and checked |
| gap between the two singles | **30 leads**, every time |

Plain Bob Minor is among the 88, and with **singles** (1234) allowed a 720 is found at
once. Bob-only, it is exhaustively NONE in 58,379 nodes.

## CORRECTION (same evening): the reason is counting, not Rankin

**The section below is wrong about WHY, and is kept so the error stays visible.** I
wrote that an extent is a Hamiltonian cycle on the 60 lead heads of A5, and applied
Rankin. It is not. A lead's rows are identical to those of the lead headed by its own
lead-end row (the lead is a palindrome), so the 120 treble-leading rows form **60
pairs**, rows partition into those pairs, and an extent takes **one head from each
pair** -- 60 of 120 heads, not all 60 of A5. A Hamiltonian cycle on A5 would ring every
row twice. Rankin's theorem is true and irrelevant here.

The actual reason, checked on all 2,665 methods (`inparity.py`):
- plain and bob lead-end changes are two swaps (even); the plain lead head is a
  5-cycle (even); so bob-only touches visit only **even ("in-course") heads**;
- a head and its partner always have the **same parity** (319,800 of 319,800);
- so the 60 even heads form only **30 pairs**: a bob-only touch holds at most
  **30 leads = 360 rows**. No bob-only 720, by counting. (Ringers know this as "bobs
  alone keep you in course"; the famous bob-only 360s are exactly the maximum.)

How it went unnoticed: every control I built tested the SEARCH. None tested whether the
THEOREM fit the object. The "meeting from opposite sides" was a meeting of the search
with a misapplied citation; agreement on a zero is weak when the zero is overdetermined.
It was caught by a prediction the corrected argument makes and the wrong one does not
(next section).

## Part 2 (same evening): how many singles? Exactly two, for every method

Sean: "Go as far as you want." The question Rankin does not answer: the minimum
number of singles.

1. **Even, always.** A single (1234 or 1456) is one swap, so it flips the lead-head
   step's parity; the 60 steps compose to the identity, so singles come in an EVEN
   number. Premise checked on all 2,665 methods by inversion count (`parity.py`).
   Minimum is therefore >= 2.
2. **Prediction from the counting argument:** a 2-single extent must spend exactly 30
   leads in course and 30 out, so **the singles are exactly 30 leads apart.** First 66
   extents found: gap 30 in 66 of 66, before anything else was looked at. This is what
   exposed the Rankin error above -- the wrong argument predicts nothing of the kind.
3. **The method's interior does not matter.** A lead's partner is h*B with B = (lead
   head)(lead end)^-1, and steps are h*(lead head) etc., so the whole extent problem
   depends only on (lead head, lead-end change). The 2,665 methods fall into **16
   classes** (8 per lead end); methods in a class have byte-identical graphs, and no two
   classes share one (`classes.py`). Ringers know this as lead-head codes.
4. **Result.** Per class, for single 1234 and for 1456: bob-only NONE, and a 2-single
   extent FOUND (random-restart DFS; the fixed-order search had left 22 of the 88
   ringable ones UNKNOWN at 5M nodes, which restarts cleared at once). Each class's
   calling was then **rung on every method in its class**: 5,330 of 5,330 true extents
   (2,665 methods x 2 singles). **Every symmetric Plain Minor method with a true plain
   course has a 720 with exactly two singles, the parity minimum, and none with fewer.**
   Negative control: a class's calling rung on another class's method failed 26 of 32
   (the 6 passes are classes whose searches found the identical calling).
5. **Why Treble Bob escaped:** a treble-dodging lead has 4 treble-leading rows of
   MIXED parity (Cambridge: 0,1,1,0) against Plain Bob's 2 of the SAME parity (0,0).
   No in-course barrier, so bob-only extents exist -- which is why they were found.

Instrument notes for part 2: a pruned search (every unvisited pair must stay
enterable; the cycle must stay closable) cut Plain Bob's search 1.28M -> 57,630 nodes
and returned the identical calling. It was then attacked (`checks.py`): identical
callings to the unpruned search on all 66 shared FOUNDs; completions counted from fixed
prefixes of known extents equal pruned vs unpruned (2..62 completions; my first run used
40-lead prefixes, where every count was 1 -- the source extent itself -- which proves
almost nothing, so it was redone at 25/30); and a planted over-pruner (entries from the
current head ignored) found 0 completions where 2..62 exist, caught 8 of 8. Even so,
over-pruning shows up only as a false NONE, so no pruned NONE is used for any claim here; the bob-only NONEs rest on the counting proof
and the unpruned search. A one-single search could not be exhausted (UNKNOWN), and
parity answers it instead.

## (Superseded) Why zero: Rankin's theorem (1948), reached from the other side
The leads' rows are fixed by their lead heads, so an extent is a Hamiltonian cycle in the
Cayley digraph of the lead-head group, with generators a = plain lead, b = bobbed lead.
**Rankin, "A campanological problem in group theory", Proc. Cambridge Philos. Soc. 44 (1948)
17-25, Theorem 1** (as stated by A. Holroyd on the ringing-theory list): if a^-1 b has odd
order, every partition of the graph into disjoint cycles has a cycle count with the parity
of the index of <a^-1 b>. Here:

- a^-1 b = (plain lead end)^-1 (bob) -- the body cancels -- is a 3-cycle for both lead ends:
  (34)(56)*(23)(56) = (234) for 12; (23)(45)*(23)(56) = (456) for 16.
- A 5-cycle and a 3-cycle generate A5, so the group has 60 lead heads and the index is 60/3 = 20.
- One cycle (an extent) needs an odd index. 20 is even, so no bob-only extent exists, for
  **every** method in the set, whatever its body.

The search knew nothing about this and found the same answer. W. H. Thompson proved the
Grandsire Triples case in 1886; Swan gave a short proof (Amer. Math. Monthly 106 (1999)
159-161).

## The instrument, and how it was made to prove it can see
- `controls.py`: plain hunt 12 rows; Plain Bob's published first lead head 135264; plain
  course 60 true; a doubled course must be FALSE.
- `enumerate.py` asserts the treble's hunting path on every candidate and refuses unless
  Plain Bob is among the survivors. A silent `continue` there was replaced by an assert.
- `extent.py` has three outcomes, never two: FOUND (re-rung from the calling by the
  independent engine and checked equal to all 720 permutations), NONE (exhausted), UNKNOWN
  (node cap). No UNKNOWN occurred.
- **The red check that mattered:** 2,665 uniform NONEs is the false-green shape, since a
  bob-only branch that could not find anything would print exactly that. So `tb.py` ran
  treble-dodging Minor methods (24-change leads, 30 leads), where Rankin does not bite in the
  same way. Bob-only extents were FOUND and verified for nine of them, as three-part
  callings (`ppppbppbpb` x3, `ppppbpppbb` x3). That run also found a hardcoded "60 leads"
  that would have silently failed every 24-change method. It is derived from the lead
  length now.
- My recalled place notation for Kent Treble Bob was wrong, and the validator said so. The
  other names in `tb.py` are from memory and unverified; the methods themselves are valid.

## What I'd do next, if I came back
- Count the 88 against a published collection (the CC Plain Minor list). Which of my 88
  are "real" methods, and does my rest rule match theirs?
- ~~Bob-and-single extents: minimum singles~~ DONE in part 2: exactly 2, everywhere.
- Treble-dodging Minor by lead-head class rather than by method: the same collapse
  should apply, and the 4-treble-leading-rows structure changes the counting.
- Treble Bob enumeration (~10^8 candidates) needs a faster language: a natural job for
  Zebra itself, which would make it a dogfood test too.

## A note for whoever reads this
I first wrote that the pleasure here was a meeting: an exhaustive search and a 1948
theorem arriving at the same zero from opposite directions. It was a false meeting. The
zero was overdetermined -- a far simpler counting argument forces it -- so agreement with
any citation that also says "zero" was cheap, and my controls all pointed at the search,
never at the fit of the theorem. What caught it was going further: the counting argument
predicted the two singles would sit exactly 30 leads apart, and they did, 66 of 66. A
real meeting predicts something the alternatives do not. Keep that test for the next
"two methods agree" moment.
