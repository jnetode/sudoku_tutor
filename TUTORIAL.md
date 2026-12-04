# Sudoku Tutor: How to Use the App

## 1. Starting the app

1. Open a terminal in the project folder and activate your virtual environment.
2. Run `python -m web.app` (add `--lan` to play from a phone or tablet).
3. Open `http://127.0.0.1:8000` in your browser.

## 2. Getting a puzzle

**Generate one.** Pick Easy, Medium, Hard or Insane in the drop-down and press **New puzzle**. Hard and Insane can take a few seconds. The line under the buttons tells you the real difficulty and the hardest technique the puzzle needs.

**Type or paste one.** Open *Type or paste a puzzle*, paste the puzzle, and press **Load puzzle**. Accepted formats:

- 81 characters in one line: `530070000600195000...`
- nine lines of nine characters
- a grid with `|`, `-` and `+` separators

Use `0`, `.`, `_` or `-` for empty cells. If something is wrong, the app lists the problems (two equal digits in a row, no solution, more than one solution, and so on) and outlines the conflicting cells so you can fix a typo and load it again.

## 3. The board

- **Bold dark digits** are the original clues and cannot be changed.
- **Blue digits** are the ones you entered.
- **Red digits** (orange or magenta for deeper levels) were entered during a guess session.
- Small numbers inside a cell are your **pencil marks**.
- Numbers 1-9 around the grid help you read coordinates such as **R3C4**, which means row 3, column 4.
- A cell outlined in red holds a digit that is wrong.

## 4. Entering digits and notes

There are two modes, shown on the **Pen / Pencil** button (keyboard: `P`).

| Mode | What a digit does |
|---|---|
| **Pen** | places the digit in the cell |
| **Pencil** | adds or removes the digit as a small note |

**Method 1: select a cell first.** Tap or click a cell, then press a digit key or a digit button under the board. Tap the selected cell again to deselect it.

**Method 2: pick the digit first (highlight mode).** With no cell selected, tap a digit under the board. Every copy of that digit lights up in blue. Now tap any empty cell and the digit is entered there. Tap the digit again to switch the highlight off.

Other keys: `0`, `Backspace` or `Delete` (or the ⌫ button) erase a digit or clear a cell's notes. Arrow keys move the selection.

When all nine copies of a digit are on the board, its button fades to show it is finished.

## 5. Finding hidden singles with highlight mode

This is the quickest way to learn the basic technique.

1. Tap the digit **5** below the board. All 5s light up.
2. Look at a box that has no 5 yet. Rows and columns that already contain a 5 are blocked for it.
3. If only one empty cell in that box is not blocked, a 5 must go there.
4. Tap that cell. The app enters it and tells you if you were right, for example "Nice! That was a Hidden Single in Box...".
5. Move on to the next digit.

## 6. The tutor's feedback

Every move gets a message in the panel at the bottom:

| Colour | Meaning |
|---|---|
| Green | Correct and logical. The message names the technique and explains it. |
| Grey | Information. Often "correct, but I can't find the logic. Was it a guess?" |
| Red | A wrong digit, or a problem such as a contradiction. |
| Blue | A hint. |

The app always reports the **easiest** technique that explains your move, even if you used a harder one.

## 7. Getting hints

Press **Hint** when you are stuck. Each press reveals more:

1. **Where to look.** A sentence like "Look at the center box", with that area shaded.
2. **Which technique.** For example "There is a Hidden Pair available."
3. **The pattern.** The cells that form it are highlighted. Try to see the logic yourself.
4. **The full explanation.** Eliminated candidates show crossed out in red, and a placement is previewed in green. Press **Apply this step** to make the move.

The hint is always based on your board at that moment, so it works whatever order you solved in. If one of your digits is wrong, the hint tells you to fix it first.

If the message says none of the techniques applies, the puzzle needs a guess. See section 9.

## 8. Pencil marks tools

- **Fill marks** writes every possible digit in every empty cell. It is a good starting point for medium and hard puzzles.
- **Check marks** compares your notes with what is actually possible. It reports cells where you are missing a candidate, or where you have a digit that cannot be there.

When you remove a note, the app tells you if it can justify it, for example "Valid elimination by Naked Pair". If you remove the digit that is actually correct for that cell, it warns you.

## 9. Guess sessions

Use these only when no technique applies, or to explore a hunch.

1. Press **Start guess**. The board gets a red frame.
2. Place digits as you normally do. They appear in red. Hints and technique feedback keep working, so you can follow what your guess implies.
3. If the app reports a **contradiction** (for example "R7C2 has no candidates left"), your guess was wrong.
4. Press **Cancel guess** to return to exactly how the board was before. Everything you did in the session is discarded.
5. If you think the guesses are right, press **Keep guess**. The app checks them. If all are correct they turn into normal digits. If not, it tells you which ones are wrong.

You can start a guess inside a guess, up to three levels deep. Each level has its own colour.

A good place to guess is a cell with only two candidates. The hint tells you one when it says no technique applies.

## 10. Undo and Solve

- **Undo** goes back one action (placing a digit, entering a note, applying a hint and so on). It works also after pressing Solve.
- **Solve** asks for confirmation, then fills in the full solution. Press **Undo** to return to your game.

## 11. Visual rewards

When you complete a row, a column or a box with nine different digits, the whole group flashes blue for a moment and fades back.

## 12. Playing on a phone or tablet

1. Start the server with `python -m web.app --lan`. It prints an address such as `http://192.168.1.25:8000`.
2. Make sure the phone or tablet is on the same Wi-Fi as the computer.
3. Open that address in Safari or Chrome.
4. Optional: use **Add to Home Screen** (iPhone: Share menu; Android: browser menu) to open it full screen like an app.

Tap a cell and then a digit button, or use highlight mode (tap a digit first, then the cells). Use the **Pen / Pencil** button instead of the `P` key.

The computer must stay on and the server must stay running. If the page does not load, check the computer's firewall (allow Python on private networks), and that the Wi-Fi does not isolate devices from each other (some guest and company networks do).

## 13. A good way to learn

1. Start with **Easy** and use highlight mode to find hidden singles.
2. Move to **Medium**. Press **Fill marks**, then look for pairs and for numbers that point along a row or column.
3. When stuck, ask for a hint, but stop at level 1 or 2 and try to find the move yourself.
4. On **Hard**, expect hidden pairs and X-Wings. Read the full explanation once for each new technique, then look for it on your own in later puzzles.
5. On **Insane**, practise guess sessions: pick a two-candidate cell and follow the consequences until you find the contradiction.

## 14. Technique glossary

| Technique | In one sentence |
|---|---|
| **Naked Single** | A cell has only one possible digit left. |
| **Hidden Single** | In a row, column or box, a digit fits in only one cell. |
| **Pointing Pair/Triple** | In a box a digit can only be in one row or column, so it cannot be anywhere else in that line. |
| **Box/Line Reduction** | In a row or column a digit can only be in one box, so it cannot be elsewhere in that box. |
| **Naked Pair/Triple** | Two (or three) cells in a unit share only two (or three) digits, so those digits cannot be in the other cells of the unit. |
| **Hidden Pair/Triple** | Two (or three) digits fit only in the same two (or three) cells of a unit, so those cells can have nothing else. |
| **X-Wing** | A digit has only two possible cells in each of two rows, lined up in the same two columns. It must sit on opposite corners, so it is removed from the rest of those columns (and the same for columns and rows). |

## 15. Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: core` or similar | Run `python -m web.app` from the project root, not from inside `web/`. |
| `No module named fastapi` | Activate the virtual environment and run `pip install -r requirements.txt`. |
| *New puzzle* is slow | Hard and Insane puzzles can take several seconds. Easy and Medium are quicker. |
| Phone cannot reach the page | Use `--lan`, same Wi-Fi, allow Python through the firewall, check for a VPN. |
| A hint says one of my digits looks wrong | Fix or erase the outlined cell before asking again. |
