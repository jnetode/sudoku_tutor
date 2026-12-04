"""Rating (hardest technique needed) and puzzle generation."""
import random, time
from .puzzle import solve
from .game import new_state, cands, apply_step
from .techniques import next_step

NAMES = {1: "Easy", 2: "Medium", 3: "Hard", 4: "Insane"}
LEVELS = {"easy": 1, "medium": 2, "hard": 3, "insane": 4}
CLUE_FLOOR = {"easy": 38, "medium": 32, "hard": 26, "insane": 0}


def rate(p):
    s = new_state(p, "")
    top, steps, hardest = 1, 0, "Naked Single"
    while 0 in s["grid"]:
        st = next_step(s["grid"], cands(s))
        if not st:
            return 4, steps, "needs guessing"
        if st["level"] > top or (st["level"] == top and hardest == "Naked Single"):
            top, hardest = st["level"], st["technique"]
        apply_step(s, st); steps += 1
    return top, steps, hardest


def _make(floor):
    full = solve("0" * 81, 1, rnd=True)[0]
    g, n = list(full), 81
    for i in random.sample(range(81), 81):
        if n <= floor:
            break
        old, g[i] = g[i], "0"
        if len(solve(g, 2)) == 1:
            n -= 1
        else:
            g[i] = old
    return "".join(g), full


def generate(level, timeout=40):
    target, t0, best = LEVELS[level], time.time(), None
    while True:
        p, full = _make(CLUE_FLOOR[level])
        lv, steps, hardest = rate(p)
        if best is None or abs(lv - target) < abs(best[2] - target):
            best = (p, full, lv, steps, hardest)
        if lv == target or time.time() - t0 > timeout:
            return best
