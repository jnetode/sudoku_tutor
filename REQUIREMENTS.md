# Sudoku Tutor: Requirements

This document specifies everything needed to rebuild the project from scratch, exactly as it exists today. It covers functional behavior, data models, algorithms, the HTTP API and the user interface.

## 1. Product summary

A teaching-oriented Sudoku application. The player solves a puzzle on their own, and the app acts as a tutor. It checks each move against human solving techniques, gives progressive hints from the easiest applicable technique, and supports guess sessions for puzzles that cannot be solved by logic alone.

- **Language:** Python 3.10+ for all Sudoku logic. HTML, CSS and vanilla JavaScript for the UI.
- **Delivery:** a local web server (FastAPI) serving one page. It is usable on a desktop browser, and on phones and tablets over the local network.
- **Dependencies:** `fastapi`, `uvicorn` (plus `httpx` only if running API tests).

## 2. Core principles

1. **All Sudoku rules live in Python.** JavaScript only draws and sends requests.
2. **The solver is stateless.** It receives the current board and returns the next step for that board. It never follows a precomputed path, so the player can solve in any order.
3. **Three separate layers of information:**
   - the **grid** (digits placed by the player or given),
   - the **user marks** (pencil notes entered by the player, possibly wrong or incomplete),
   - the **engine candidates** (computed, hidden from the player, used by techniques).
4. **The oracle is not the tutor.** A backtracking solver provides the solution to validate moves. It never produces explanations. Only the human-style techniques explain.
5. **The server holds no session.** The browser keeps the full game state and sends it with every action.

## 3. Functional requirements

### 3.1 Puzzle sources

**FR-1 Generate.** The player chooses a difficulty (Easy, Medium, Hard, Insane) and presses *New puzzle*. The app generates a puzzle with a unique solution.

**FR-2 Type or paste.** The player pastes text into a text box and presses *Load puzzle*. Accepted formats:
- one line of 81 characters,
- nine lines of nine characters,
- grids with separators (`|`, `-`, `+`, `=`) and spaces, which are stripped. Lines made only of separators are ignored.
- Blank cells: `0 . _ - *`. Digits: `1`-`9`.

**FR-3 Validation.** Before starting, report each problem in plain language:

| Condition | Message |
|---|---|
| Not 81 cells | `Found N cells, expected 81.` |
| Unexpected characters | `Unexpected characters: ...` |
| Duplicate digit in a unit | `Two Ns in Row/Column/Box X.` and the two cells are highlighted |
| Fewer than 17 clues | `Fewer than 17 clues: a puzzle cannot have a unique solution.` |
| No solution | `This puzzle has no solution. Check for a typo.` |
| More than one solution | `This puzzle has multiple solutions. Check for a typo.` |

When validation fails because of a parsable grid, the grid is shown as a preview with conflicting cells outlined. The game does not start.

**FR-4 Rating shown on start.** After a puzzle is accepted, show `Difficulty: <level> (<clues> clues, hardest technique: <name>)`. If the generator could not match the requested level within its time budget, append ` - closest match found`.

### 3.2 Difficulty rating

A puzzle is rated by solving it with the technique engine, always applying the easiest available step, and recording the hardest technique level used.

| Level | Name | Meaning |
|---|---|---|
| 1 | Easy | only Naked and Hidden Singles |
| 2 | Medium | needs Pointing/Box-Line reduction or Naked Pair/Triple |
| 3 | Hard | needs Hidden Pair/Triple or X-Wing |
| 4 | Insane | the engine gets stuck (a guess is needed) |

The result also includes the number of steps and the name of the hardest technique (`needs guessing` for Insane). Difficulty is derived from the techniques, not from the clue count. Because the technique list can grow, puzzles are stored as strings and re-rated, never with a fixed label.

### 3.3 Puzzle generation

1. Build a full valid grid with the backtracking solver using randomly shuffled digit order.
2. Visit all 81 cells in random order. Remove a clue only if the puzzle still has exactly one solution (count solutions, stopping at 2). Stop removing when the clue count reaches the floor for the requested level.
3. Rate the result. Accept it if its level equals the requested level.
4. Otherwise repeat. Keep the attempt whose level is closest to the target. Stop after a **40-second timeout** and return the best attempt (flagged as not exact).

Clue floors: Easy 38, Medium 32, Hard 26, Insane 0 (remove as many as possible).

### 3.4 Game state

State is a JSON-serializable object:

| Field | Type | Meaning |
|---|---|---|
| `puzzle` | string(81) | original puzzle, `0` for blanks |
| `solution` | string(81) | oracle solution |
| `grid` | int[81] | current digits, 0 = empty |
| `given` | bool[81] | true for original clues |
| `marks` | int[81][] | the player's pencil marks per cell |
| `elim` | int[81][] | **validated eliminations**: candidates removed with a logical justification |
| `glevel` | int[81] | guess level at which each digit was placed (0 = normal) |
| `level` | int | current guess depth (0 = normal play) |
| `stack` | state[] | snapshots taken when guess sessions start (without their own `stack`) |

Cells are indexed 0-80 (`row*9 + col`). Display names are `R<row>C<col>`, 1-based.

**Engine candidates** for an empty cell = digits 1-9, minus digits already in the cell's 20 peers (row, column, box), minus that cell's `elim` entries. Filled cells have no candidates.

### 3.5 Techniques

Each technique is a generator `f(grid, cands)` yielding step objects. Techniques are tried in this order, easiest to hardest, and the first step found is used:

| # | Technique | Level | Effect |
|---|---|---|---|
| 1 | Naked Single | 1 | a cell has one candidate, so place it |
| 2 | Hidden Single | 1 | a digit has one possible cell in a unit, so place it |
| 3 | Pointing Pair/Triple | 2 | in a box, a digit's candidates all lie in one row/column, so remove it elsewhere in that line |
| 3 | Box/Line Reduction | 2 | in a row/column, a digit's candidates all lie in one box, so remove it elsewhere in that box |
| 4 | Naked Pair | 2 | two cells in a unit share only two candidates, so remove those digits from the rest of the unit |
| 5 | Naked Triple | 2 | same with three cells and three digits |
| 6 | Hidden Pair | 3 | two digits fit only in the same two cells of a unit, so remove all other candidates from those cells |
| 7 | Hidden Triple | 3 | same with three |
| 8 | X-Wing | 3 | a digit has exactly two cells in each of two rows (or columns) with the same two columns (rows), so remove it from the rest of those columns (rows) |

A **step** object contains:

```json
{
  "technique": "Hidden Single",
  "level": 1,
  "placements": [[cell, digit]],
  "eliminations": [[cell, digit]],
  "pattern": [cells],
  "unit_cells": [cells],
  "explanation": "human-readable reasoning",
  "hints": ["region hint", "technique hint"]
}
```

Rules:
- Elimination techniques only yield a step if it removes at least one existing candidate.
- Naked and Hidden Single steps can have empty `unit_cells` (Naked Single). The UI derives the box.
- `explain(grid, cands, kind, cell, digit)` returns the easiest technique that produces the given placement (`kind="place"`) or elimination (`kind="elim"`), or nothing.
- `next_step(grid, cands)` returns the first step overall, or nothing when stuck.

### 3.6 Move handling and feedback

Every request returns a **feedback** object with a `kind`: `ok` (green), `info`, `warn` and `error` (red), `hint` (blue), `stuck`.

**Placing a digit** (pen mode):
- Given cells cannot be changed (`error`).
- A digit placed before the current guess session cannot be changed inside it (`error`).
- Digit `0` erases: removes the digit if present, otherwise clears the cell's marks.
- The easiest technique that justifies the placement is looked up before the placement is applied.
- Normal play (level 0):
  - wrong against the solution: `error` ("... is not right. Undo it, or press Hint for help."). The digit is still placed, and the cell is outlined in red.
  - justified: `ok` ("Nice! That was a <technique>. <explanation>").
  - correct but unexplained: `info` ("Correct, but I can't find a logical technique that gives it. Was it a guess?").
- Inside a guess session: never judged against the solution. Justified placements are praised as above; otherwise `info` ("Guess placed...").
- After placing, the digit is removed from the marks of all peers and the cell's own marks are cleared.

**Toggling a pencil mark:**
- Adding a mark: no feedback.
- Removing a mark:
  - if the digit is already impossible (peer conflict or earlier elimination): `ok`.
  - if a technique justifies the elimination: it is recorded in `elim` and the response is `ok` with the explanation.
  - if it is the true solution digit (normal play): `warn` ("Careful: ... is actually the right digit").
  - otherwise: `info` ("Removed, but I can't verify this elimination...") and it is not recorded in `elim`.

**Contradiction detection** runs after every action. It reports (max 4 messages): a duplicate digit in a unit, a digit with no possible cell in a unit, a cell with no candidates. Inside a guess session, a contradiction appends "This contradicts the rules, so one of your guesses must be wrong."

**Errors** (cells to outline in red) are digits placed at guess level 0 that differ from the solution.

**Solved**: normal play, grid full and equal to the solution. Feedback becomes `ok`: "Solved! Well done."

### 3.7 Hints

Pressing *Hint* requests the next step:
1. If any wrong digits exist (level 0), respond with an `error` listing them. No step is given.
2. If a contradiction exists inside a guess session, respond with an `error` telling the player to cancel.
3. Otherwise run `next_step`. If found, return it in `feedback.step`.
4. If none: `stuck`. The text says no technique applies and suggests starting a guess session, naming the empty cell with the fewest candidates (at least 2) as a good place to guess.

The UI reveals the step progressively, one level per press:

| Level | Shown |
|---|---|
| 1 | the region sentence, and the region (unit cells) is shaded |
| 2 | the technique name |
| 3 | the pattern cells highlighted |
| 4 | the full explanation; eliminated candidates are shown struck through in red; a placement is previewed in green; an **Apply this step** button appears |

*Apply this step* sends the step back to the server (`apply_hint`), which places digits and records the eliminations.

Box numbers are never shown to the player as "Box N". The UI rewrites them as "the top-left box", "the top-middle box", "the top-right box", "the middle-left box", "the center box", "the middle-right box", "the bottom-left box", "the bottom-middle box", "the bottom-right box".

### 3.8 Pencil marks tools

- **Fill marks:** sets every empty cell's marks to its full engine candidates.
- **Check marks:** compares the player's marks to the engine candidates for cells that have at least one mark. Reports up to 6 "missing" and 6 "impossible" findings (`warn`), or confirms consistency (`ok`) with the number of cells that still have no marks.

### 3.9 Guess sessions

- **Start guess:** pushes a deep snapshot (without `stack`) and increments `level`. Maximum depth 3.
- **Digits placed in a session** carry the session's level and are drawn in a distinct color per level: red (1), orange (2), magenta (3). The board gets a red outline while a session is active.
- **Cancel guess:** pops the snapshot and restores it completely. Everything done in the session, including validated eliminations, is discarded.
- **Keep guess:** every digit placed at the current level is compared with the solution. If all are correct, they become the previous level's digits (level 0 means normal digits), one snapshot is discarded, and `level` decreases. If any is wrong, nothing changes and the wrong cells are listed (`warn`).
- Hints and techniques keep working inside a session, treating guess digits as givens.

### 3.10 Solution reveal and undo

- **Solve:** after a browser confirmation, fills the grid with the solution, clears marks, and ends any guess session (`level=0`, empty stack). The feedback is `info`: "Here is the solution. Press Undo to go back to your game." The "Solved" message is suppressed for this action.
- **Undo:** the browser keeps a history of previous states (references to earlier server responses) and *Undo* restores the previous one. Hints and mark checks are not added to the history. History is cleared when a new puzzle starts.

## 4. User interface requirements

### 4.1 Layout
- A 9x9 board with thick 3x3 box borders, 1-9 coordinate labels along the top and left, a row of digit buttons (1-9 and an erase button) below the board, and a side panel with controls.
- Side panel (top to bottom): title; level selector and *New puzzle*; collapsible paste area with *Load puzzle*; difficulty line; *Pen/Pencil*, *Undo*, *Fill marks*, *Check marks*; *Hint*, *Solve*, *Apply this step* (visible only on hint level 4); guess box (current level label and *Start guess / Cancel guess / Keep guess*); feedback panel.
- Responsive: the board is `min(92vw, 504px)` wide. Wrapping layout for narrow screens.
- Light and dark themes through `prefers-color-scheme`.

### 4.2 Cell rendering
- Big digit or a 3x3 mini-grid of pencil marks (digit k sits in position k).
- Colors: given digits dark and bold, the player's digits blue, guess digits red/orange/magenta by level, previewed placements green.
- Classes: selected, region (unit), pattern, highlight, error outline, flash.

### 4.3 Input
- **Click or tap a cell** to select it. Clicking the selected cell deselects it.
- **Digits 1-9 (keyboard or button):** in pen mode place the digit; in pencil mode toggle the mark.
- **0, Backspace, Delete, or the erase button:** erase digit or clear marks.
- **P:** toggle pen/pencil. **Arrow keys:** move the selection.
- **Highlight mode** (no cell selected): pressing a digit highlights every cell that holds it (blue), and bolds that digit in pencil marks. Pressing it again turns it off. While a digit is highlighted, clicking an empty cell enters that digit there (placed in pen mode, toggled as a mark in pencil mode). Filled cells ignore clicks in this mode. Selecting a cell by other means clears the highlight.
- **Completed digit buttons:** when a digit appears nine times on the board, its button is greyed (still clickable for highlighting).

### 4.4 Completion flash
After any action, compare the set of complete units (rows, columns, boxes with nine distinct digits and no empties) before and after. Newly completed units flash all their cells with a blue background that fades to transparent over about 1.3 seconds. Multiple units flash together.

### 4.5 Mobile and tablet
- Touch targets: digit buttons at least 44 px tall. No double-tap zoom on cells and buttons.
- Meta tags for full-screen "Add to Home Screen" on iOS and Android.
- `python -m web.app --lan` binds to `0.0.0.0`, and prints the URL `http://<lan-ip>:8000` for other devices on the same Wi-Fi. Without the flag, the server binds to `127.0.0.1`.

## 5. HTTP API

Base: `http://127.0.0.1:8000`. All bodies are JSON.

| Method and path | Request | Response |
|---|---|---|
| `GET /` | | the page (`web/static/index.html`) |
| `POST /api/new` | `{ "level": "easy" \| "medium" \| "hard" \| "insane" }` | `{ ok, state, rating }` |
| `POST /api/start` | `{ "text": "<puzzle text>" }` | on success `{ ok: true, state, rating }`. On failure `{ ok: false, errors: [{msg, cells}], preview? }` |
| `POST /api/act` | `{ state, action }` | `{ state, feedback, errors, contradictions, solved }` |

`rating` = `{ name, steps, hardest, exact, clues }`.

Actions (`action.type`):

| Type | Extra fields |
|---|---|
| `place` | `cell`, `digit` (0 = erase) |
| `mark` | `cell`, `digit` |
| `hint` | none |
| `apply_hint` | `step` |
| `check_marks` | none |
| `fill_marks` | none |
| `guess_start`, `guess_cancel`, `guess_commit` | none |
| `reveal` | none |

`feedback` = `{ kind, text, step?, cells? }`.

## 6. Algorithms

- **Oracle:** backtracking over bitmasks per row, column and box. Choose the empty cell with the fewest candidates (minimum remaining values) and stop early on a cell with a single candidate. It accepts a solution limit (1 or 2) and a randomize flag for generation. It returns an empty list immediately if the given clues already conflict.
- **Units:** 9 rows, 9 columns, 9 boxes (27 total). Peers of a cell are the union of its three units minus itself (20 cells).
- **Locked candidates:** for each line (row/column) and each box that intersects it, per digit: if the box's candidates are all in the line, eliminate from the line outside the box (pointing). If the line's candidates are all in the box, eliminate from the box outside the line (box/line).
- **Naked subset (n = 2, 3):** among cells with 2..n candidates, any combination of n cells whose candidate union has n digits eliminates those digits from the other cells of the unit.
- **Hidden subset (n = 2, 3):** among digits with 2..n possible cells in the unit, any combination of n digits whose cells union has n cells eliminates all other candidates from those cells.
- **X-Wing:** for rows (then columns) and each digit, take lines with exactly two possible cells. Two lines with the same pair of positions eliminate the digit from those positions' cross-lines in all other rows (columns).

## 7. Project structure

```
sudoku_tutor/
├── requirements.txt          # fastapi, uvicorn
├── README.md  REQUIREMENTS.md  TUTORIAL.md
├── core/                     # all logic, no web imports
│   ├── puzzle.py             # units, peers, parse, validate, oracle solver
│   ├── techniques.py         # step builder, all techniques, next_step, explain
│   ├── game.py               # state, candidates, moves, hints, guess sessions, act()
│   └── generator.py          # rate(), generate()
└── web/
    ├── app.py                # FastAPI app: /, /api/new, /api/start, /api/act; --lan flag
    └── static/index.html     # the entire UI (HTML + CSS + JS in one file)
```

Run from the project root with `python -m web.app` (so the `core` package resolves). A virtual environment is recommended.

## 8. Non-functional requirements

- **Performance:** a normal move is answered in milliseconds. Easy and Medium puzzles generate in about a second. Hard may take several seconds. Insane is usually fast.
- **Portability:** no build step, no npm. Works in current Safari, Chrome and Firefox.
- **Statelessness:** any request can be answered from its own state, so the server can be restarted at any time without losing the player's game (the browser holds it).
- **Security:** the server is for trusted local networks. It has no authentication, and it trusts the state sent by the client (including the solution). Do not expose it to the internet as is.
- **Testing:** the project has no automated test suite. Verification so far consisted of smoke tests (generate one puzzle per level and check uniqueness and rating, parse and validate a known puzzle, run hint/place/guess actions, call the API with a test client). A rebuild should add unit tests per technique with known positions.

## 9. Known limitations

- Techniques stop at X-Wing. Y-Wing, XYZ-Wing, Swordfish, coloring, chains and uniqueness techniques are not implemented. Puzzles needing them are rated Insane.
- Typed puzzles are entered through a text box, not by clicking cells in an empty grid.
- Erasing a digit does not restore the marks that its placement removed from peers.
- Puzzle generation is not cached, so Hard puzzles can take several seconds.
- Hint level 0 ("your marks are incomplete") is not implemented. Marks are checked only on request.
- The UI has not been covered by automated tests.

## 10. Possible extensions

Y-Wing, XYZ-Wing and Swordfish; clicking cells to enter a puzzle; a cache of pre-generated puzzles per level; a seed for shareable puzzles; saving the game; statistics; an optional timer; porting the core to TypeScript to run fully on-device (for a PWA or Capacitor app on iOS and Android).
