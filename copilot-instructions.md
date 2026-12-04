# Project rules
- All Sudoku logic lives in `core/`. Never put rules in `web/` or `index.html`.
- `core/` must not import anything from `web/`.
- Techniques are generators `f(grid, cands)` that yield step dicts built with `S(...)` in core/techniques.py.
- A technique must yield a step only if it removes at least one existing candidate or places a digit.
- Techniques are registered in order from easiest to hardest in `TECHS`.
- State is JSON-serializable. Do not add non-JSON fields (no sets) to the state.
- Every new technique needs tests with a fixed board and a check against the oracle solution.
- See REQUIREMENTS.md for the full specification.