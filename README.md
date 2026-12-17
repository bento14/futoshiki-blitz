[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bento14/futoshiki-blitz/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bento14/futoshiki-blitz/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

# Futoshiki Blitz: Fastest Inequality Grid Solver

Entry for the [make.fun bounty](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989):
`main.py` (Python 3.13, standard library only) reads a batch of
Futoshiki puzzles from `/input/<id>.in` and writes the solved grids
to `/output/<id>.out`. Run by hand with no input directory, it reads
standard input and prints the grids instead.

## How it works

Each cell's possible values are a bitmask. Propagation is
queue-driven: a cell reduced to one value removes it from its row
and column; every inequality `a < b` pushes its bound through empty
cells (b keeps only values above min(a), a only values below
max(b)); and a value with a single home left in a row or column is
placed there (hidden single, found with once/twice bitmask
accumulation per unit). Before search, the longest inequality chain
ending or starting at each cell seeds its value range. Search then
branches on the open cell with the fewest values, breaking ties by
inequality degree — the most constrained cell prunes hardest.

Variants measured and rejected on sliced benchmarks: no hidden
singles (2–6x slower), dirty-unit rescanning, bounds-skip caching,
naked pairs, descending value order. Degree tie-breaking won on
generated minimal-clue 7x7/8x8 slices (about 30% faster than
first-cell MRV on 8x8 batches).

## Verification

Locally (simulation, not the house grade): all three public
examples reproduce the reference output byte for byte. On
self-generated minimal-clue batches (unique solution, no clue
removable), 20-puzzle 8x8 batches solve exactly in roughly
45–55 ms and a 10-puzzle 7x7 batch in about 7 ms on this machine,
well inside the 1.9 s per-test cap.
