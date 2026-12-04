# Sudoku Tutor

A Sudoku game that teaches you how to solve Sudoku. You play on your own, and when you get stuck the app shows you the next logical step. It also tells you the reasoning behind it, always starting with the easiest technique that applies.

## Why this project exists

Most Sudoku apps do one of two things. They give you a puzzle and tell you whether you are right, or they solve it for you. Neither explains *why* a digit goes where it does. If you are stuck, the typical "hint" reveals a digit and leaves you no wiser.

Sudoku Tutor is built around three ideas:

1. **Learn the logic, not the answer.** A hint says which technique applies, then where, then the full reasoning, one level at a time.
2. **Keep the player in control.** You solve in your own order. The app never forces you down a fixed path, and it recognizes the technique behind the moves you make yourself.
3. **Be honest about guessing.** When logic runs out, you start a guess session on purpose, see the consequences, and the app helps you find the contradiction that disproves a wrong guess.

## What it does

- **Generates puzzles** at four levels: Easy, Medium, Hard and Insane. Difficulty comes from the techniques a puzzle needs, not from the number of clues.
- **Accepts puzzles you type or paste** from a newspaper or another app. It validates them and rates their difficulty.
- **Recognizes your moves.** Place a digit and the app tells you "Nice, that was a Hidden Single in Row 2", or "correct, but I can't find the logic, was it a guess?", or that it is wrong.
- **Gives progressive hints:** first the region, then the technique, then the highlighted pattern, then the full explanation with an *Apply* button.
- **Checks your pencil notes** and flags missing or impossible candidates.
- **Supports guess sessions:** your guesses show in red. You can cancel them (back to the earlier state) or keep them (checked against the solution). Contradictions are detected and explained.
- **Helps you spot hidden singles:** tap a digit with nothing selected and every copy of it lights up. Tapping an empty cell then enters it there.
- **Works on desktop, phone and tablet** through the browser.

See `TUTORIAL.md` for how to use it and `REQUIREMENTS.md` for the full specification.

## Quick start

```
python -m venv .venv
.venv\Scripts\activate            # Windows
source .venv/bin/activate         # macOS / Linux
pip install -r requirements.txt
python -m web.app
```

Open `http://127.0.0.1:8000`.

To play on a phone or tablet on the same Wi-Fi, run `python -m web.app --lan` and open the address it prints. Run it from the project root so the `core` package can be found.

## Architecture

```
Browser (index.html)                        Python (FastAPI)
────────────────────                        ────────────────
draws the board, highlights   ── state + action ──▶   core/game.act()
sends clicks and key presses  ◀── new state + feedback ──
keeps the game state and undo history
```

### Layers

```
core/puzzle.py      geometry, parsing, validation, backtracking oracle
core/techniques.py  human-style solving techniques (the tutor's knowledge)
core/game.py        game state, moves, hints, guess sessions, feedback
core/generator.py   difficulty rating and puzzle generation
web/app.py          HTTP API, no Sudoku logic
web/static/         the user interface, no Sudoku logic
```

`core/` has no web code, so it can be tested and reused without the server. The UI has no Sudoku rules, so there is only one copy of the rules to keep correct.

### Key design decisions

**A stateless solver instead of a precomputed solution path.**
A first idea was to solve the whole puzzle once and replay the steps. That breaks as soon as the player does something different. Instead, the solver looks only at the board as it is *now* and returns the easiest step that applies. Whatever the player has already done simply makes some steps disappear.

**Three layers of information.**
The *grid* holds placed digits. The *user marks* are the player's own pencil notes, which may be wrong or incomplete, so no technique depends on them. The *engine candidates* are computed by the app and hidden. They come from the grid plus the eliminations that have been justified by a technique. Keeping them separate is what makes "check my marks" and "was this move logical?" possible.

**Validated eliminations.**
Some candidates cannot be derived from the digits alone, such as one removed by a Naked Pair. The state keeps a list of such eliminations. A mark removed by the player is added to the list only if a technique proves it, so the engine never relies on an unproven guess.

**Matching the player's moves to techniques.**
Before applying a move, the app runs the techniques on the board as it was and asks, easiest first, whether any of them produces that exact placement or elimination. That is how it can say which technique the player used. Reporting the easiest explanation means a player who used a hard method is told when a simpler one existed.

**The oracle checks, the techniques teach.**
A fast backtracking solver (minimum-remaining-values heuristic with bitmasks) validates puzzles, proves uniqueness during generation, and supplies the solution used to judge moves. It never explains anything. Teaching comes only from the human-style techniques.

**Guess sessions as a stack of snapshots.**
Starting a guess pushes a copy of the state. Digits placed inside are tagged with the session level. Cancel pops the snapshot, so everything done in the session vanishes, including eliminations made under the assumption. Keep compares the guesses with the solution. Contradiction detection (a cell with no candidates, or a digit with nowhere to go) turns the session into a lesson in proof by contradiction.

**Difficulty from techniques, not clues.**
A puzzle is rated by solving it with the technique engine and recording the hardest technique needed. Anything the engine cannot finish is Insane. As more techniques are added, today's Insane puzzles can become Hard, so puzzles are not stored with a fixed label.

**The browser holds the state.**
The server keeps no sessions. Every request carries the whole game state, so the server can restart without losing the game, and Undo is just a stack of earlier states kept in the browser.

**Plain web technology for the UI.**
One HTML file with CSS and vanilla JavaScript. The hard part of the interface is highlighting cells, candidates and eliminations, which is simple in CSS and awkward in desktop GUI toolkits. There is no build step and no framework.

### How a hint is produced

```
POST /api/act {state, {type: "hint"}}
  1. any wrong digit?              -> tell the player, no hint
  2. compute engine candidates
  3. for each technique, easiest first:
       first step found?           -> return it
  4. nothing found                 -> "start a guess session", suggest a cell
```

The browser reveals the returned step one level at a time: region, technique, pattern, full explanation.

## Techniques implemented

| Level | Techniques |
|---|---|
| Easy | Naked Single, Hidden Single |
| Medium | Pointing Pair/Triple, Box/Line Reduction, Naked Pair, Naked Triple |
| Hard | Hidden Pair, Hidden Triple, X-Wing |
| Insane | anything the above cannot solve (guessing needed) |

Adding a technique means writing one generator function in `core/techniques.py` that yields steps, and placing it in the `TECHS` list in the right order.

## Limitations

- Y-Wing, Swordfish, coloring and chains are not implemented. Puzzles needing them are rated Insane.
- There is no automated test suite yet.
- Puzzle generation is not cached, so Hard puzzles can take a few seconds.
- The server has no authentication and trusts the state it receives, so it is meant for a trusted local network only.

## Roadmap

- More techniques (Y-Wing, XYZ-Wing, Swordfish, coloring).
- Unit tests for each technique.
- A cache of pre-generated puzzles and saving the current game.
- A TypeScript port of `core/` so the game runs fully on the device, enabling offline use as a home-screen web app and packaging as an iOS and Android app (for example with Capacitor).
