# Project rules
- All Sudoku logic lives in `core/`. Never put rules in `web/` or `index.html`.
- `core/` must not import anything from `web/`.
- Techniques are generators `f(grid, cands)` that yield step dicts built with `S(...)` in `core/techniques.py`.
- A technique must yield a step only if it removes at least one existing candidate or places a digit.
- Techniques are registered in order from easiest to hardest in `TECHS`.
- State is JSON-serializable. Do not add non-JSON fields (no sets) to the state.
- Every new technique needs tests with a fixed board and a check against the oracle solution.
- See `REQUIREMENTS.md` for the full specification.

## Git workflow
- Before implementing a request, check the worktree and current branch. Do not implement directly on `main`.
- Create a focused branch from an up-to-date `main` for each independent task. Fetch and fast-forward `main` first; do not overwrite or discard existing work.
- Keep each branch and commit focused on one small task. Use a conventional prefix such as `test:`, `feat:`, `fix:`, `docs:`, or `chore:`.
- Run the smallest relevant tests or checks before committing. If a test fails, determine whether the test or implementation is wrong; never weaken a valid test just to make the suite pass.
- Push the branch and open a pull request against `main` for review. Do not merge the pull request without the user's approval.
- If a task depends on unmerged work, explain the dependency and use an appropriate branch rather than silently basing work on incomplete or stale changes.
