"""Human-style techniques. Each is a generator: f(grid, cands) -> Step dicts.
grid: list[int] (0 empty); cands: list[set[int]] (empty set for filled cells)."""
from itertools import combinations
from .puzzle import ROWS, COLS, BOXES, UNITS, UNIT_NAMES, cname


def S(tech, level, pl, el, pattern, region, text, unit_cells=()):
    return {"technique": tech, "level": level,
            "placements": [list(x) for x in pl], "eliminations": [list(x) for x in el],
            "pattern": list(pattern), "unit_cells": list(unit_cells), "explanation": text,
            "hints": [f"Look at {region}." if region else "Look carefully at the whole board.",
                      f"There is a {tech} available."]}


def _names(cells): return ", ".join(cname(i) for i in cells)
def _digs(ds): return ", ".join(map(str, sorted(ds)))
def _box_of(i): return UNIT_NAMES[18 + (i // 27) * 3 + (i % 9) // 3]


def naked_single(g, c):
    for i in range(81):
        if not g[i] and len(c[i]) == 1:
            d = next(iter(c[i]))
            yield S("Naked Single", 1, [(i, d)], [], [i], _box_of(i),
                    f"{cname(i)} can only be {d}: every other digit already appears in its row, column or box.")


def hidden_single(g, c):
    for ui, u in enumerate(UNITS):
        for d in range(1, 10):
            cells = [i for i in u if d in c[i]]
            if len(cells) == 1:
                i = cells[0]
                yield S("Hidden Single", 1, [(i, d)], [], [i], UNIT_NAMES[ui],
                        f"In {UNIT_NAMES[ui]}, the digit {d} fits in only one cell: {cname(i)}. "
                        f"Every other cell of the unit is filled or blocked, so {cname(i)} = {d}.", u)


def locked(g, c):
    for li, L in enumerate(ROWS + COLS):
        for bi, B in enumerate(BOXES):
            if not set(L) & set(B):
                continue
            ln, bn = UNIT_NAMES[li], UNIT_NAMES[18 + bi]
            for d in range(1, 10):
                inB = [i for i in B if d in c[i]]
                inL = [i for i in L if d in c[i]]
                if inB and set(inB) <= set(L):
                    el = [(i, d) for i in L if i not in B and d in c[i]]
                    if el:
                        yield S("Pointing Pair/Triple", 2, [], el, inB, bn,
                                f"In {bn}, every possible {d} lies in {ln}. The box's {d} must be there, "
                                f"so no other cell of {ln} can be {d}.", B)
                if inL and set(inL) <= set(B):
                    el = [(i, d) for i in B if i not in L and d in c[i]]
                    if el:
                        yield S("Box/Line Reduction", 2, [], el, inL, ln,
                                f"In {ln}, every possible {d} lies inside {bn}. So that box's {d} is in this line, "
                                f"and {d} can be removed from the rest of {bn}.", L)


def naked(n):
    label = {2: "Naked Pair", 3: "Naked Triple"}[n]

    def f(g, c):
        for ui, u in enumerate(UNITS):
            cells = [i for i in u if 2 <= len(c[i]) <= n]
            for combo in combinations(cells, n):
                digs = set().union(*(c[i] for i in combo))
                if len(digs) == n:
                    el = [(i, d) for i in u if i not in combo for d in sorted(digs) if d in c[i]]
                    if el:
                        yield S(label, 2, [], el, combo, UNIT_NAMES[ui],
                                f"In {UNIT_NAMES[ui]}, the cells {_names(combo)} hold only the digits {_digs(digs)}. "
                                f"Those {n} digits must go in those {n} cells, so they can be removed from the rest of the unit.", u)
    return f


def hidden(n):
    label = {2: "Hidden Pair", 3: "Hidden Triple"}[n]

    def f(g, c):
        for ui, u in enumerate(UNITS):
            pos = {d: [i for i in u if d in c[i]] for d in range(1, 10)}
            digs = [d for d in pos if 2 <= len(pos[d]) <= n]
            for combo in combinations(digs, n):
                cells = sorted(set().union(*(pos[d] for d in combo)))
                if len(cells) == n:
                    el = [(i, d) for i in cells for d in sorted(c[i] - set(combo))]
                    if el:
                        yield S(label, 3, [], el, cells, UNIT_NAMES[ui],
                                f"In {UNIT_NAMES[ui]}, the digits {_digs(combo)} can only go in {_names(cells)}. "
                                f"Those cells must hold them, so every other candidate can be removed from those cells.", u)
    return f


def xwing(g, c):
    for lines, cross, kind, other in ((ROWS, COLS, "row", "column"), (COLS, ROWS, "column", "row")):
        for d in range(1, 10):
            cand = []
            for li, L in enumerate(lines):
                pos = tuple(k for k, i in enumerate(L) if d in c[i])
                if len(pos) == 2:
                    cand.append((li, pos))
            for (a, pa), (b, pb) in combinations(cand, 2):
                if pa == pb:
                    el = [(cross[k][j], d) for k in pa for j in range(9)
                          if j not in (a, b) and d in c[cross[k][j]]]
                    if el:
                        pat = [lines[x][k] for x in (a, b) for k in pa]
                        yield S("X-Wing", 3, [], el, pat, f"the {kind}s {a+1} and {b+1}",
                                f"The digit {d} has only two possible cells in each of {kind}s {a+1} and {b+1}, "
                                f"both in {other}s {pa[0]+1} and {pa[1]+1}. The {d}s must sit on opposite corners, "
                                f"so {d} can be removed from the rest of those two {other}s.")


# Ordered easiest -> hardest. Level: 1 Easy, 2 Medium, 3 Hard.
TECHS = [naked_single, hidden_single, locked, naked(2), naked(3), hidden(2), hidden(3), xwing]


def find_all(g, c):
    for f in TECHS:
        yield from f(g, c)


def next_step(g, c):
    return next(find_all(g, c), None)


def explain(g, c, kind, cell, d):
    """Easiest technique that justifies this placement ('place') or elimination ('elim')."""
    key = "placements" if kind == "place" else "eliminations"
    for s in find_all(g, c):
        if [cell, d] in s[key]:
            return s
    return None
