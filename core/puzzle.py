"""Geometry, parsing, validation and the backtracking oracle."""
import random, re

ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
COLS = [[r * 9 + c for r in range(9)] for c in range(9)]
BOXES = [[(br * 3 + r) * 9 + bc * 3 + c for r in range(3) for c in range(3)]
         for br in range(3) for bc in range(3)]
UNITS = ROWS + COLS + BOXES
UNIT_NAMES = [f"Row {i+1}" for i in range(9)] + [f"Column {i+1}" for i in range(9)] + [f"Box {i+1}" for i in range(9)]
PEERS = [sorted({j for u in UNITS if i in u for j in u} - {i}) for i in range(81)]


def cname(i):
    return f"R{i // 9 + 1}C{i % 9 + 1}"


def parse(text):
    """Accepts 81 chars, 9 lines, or grids with | - + separators. Blanks: 0 . _ - *"""
    lines = [l for l in text.splitlines() if not re.fullmatch(r"[\s\-+|=]*", l)]
    s = re.sub(r"[\s|+]", "", "".join(lines))
    if len(s) != 81:
        raise ValueError(f"Found {len(s)} cells, expected 81.")
    bad = sorted({ch for ch in s if ch not in "0123456789._-*"})
    if bad:
        raise ValueError(f"Unexpected characters: {' '.join(bad)}")
    return "".join(ch if ch in "123456789" else "0" for ch in s)


def conflicts(p):
    out = []
    for ui, u in enumerate(UNITS):
        for d in "123456789":
            cells = [i for i in u if p[i] == d]
            if len(cells) > 1:
                out.append({"msg": f"Two {d}s in {UNIT_NAMES[ui]}.", "cells": cells})
    return out


def validate(p):
    """Returns a list of {msg, cells}; empty list means a valid, unique puzzle."""
    errs = conflicts(p)
    if errs:
        return errs
    if sum(ch != "0" for ch in p) < 17:
        errs.append({"msg": "Fewer than 17 clues: a puzzle cannot have a unique solution.", "cells": []})
    n = len(solve(p, 2))
    if n == 0:
        errs.append({"msg": "This puzzle has no solution. Check for a typo.", "cells": []})
    elif n > 1:
        errs.append({"msg": "This puzzle has multiple solutions. Check for a typo.", "cells": []})
    return errs


def solve(grid, limit=2, rnd=False):
    """Backtracking with minimum-remaining-values. Returns up to `limit` solutions (strings)."""
    g = [int(x) for x in grid]
    rows, cols, boxes = [0] * 9, [0] * 9, [0] * 9
    for i, v in enumerate(g):
        if v:
            b = 1 << v; r, c = divmod(i, 9); x = r // 3 * 3 + c // 3
            if rows[r] & b or cols[c] & b or boxes[x] & b:
                return []
            rows[r] |= b; cols[c] |= b; boxes[x] |= b
    sols = []

    def rec():
        best, bm, bn = None, 0, 10
        for i in range(81):
            if g[i] == 0:
                r, c = divmod(i, 9)
                m = ~(rows[r] | cols[c] | boxes[r // 3 * 3 + c // 3]) & 0x3FE
                n = bin(m).count("1")
                if n < bn:
                    best, bm, bn = i, m, n
                    if n <= 1:
                        break
        if best is None:
            sols.append("".join(map(str, g))); return
        if bn == 0:
            return
        ds = [d for d in range(1, 10) if bm >> d & 1]
        if rnd:
            random.shuffle(ds)
        r, c = divmod(best, 9); x = r // 3 * 3 + c // 3
        for d in ds:
            b = 1 << d
            g[best] = d; rows[r] |= b; cols[c] |= b; boxes[x] |= b
            rec()
            g[best] = 0; rows[r] &= ~b; cols[c] &= ~b; boxes[x] &= ~b
            if len(sols) >= limit:
                return

    rec()
    return sols
