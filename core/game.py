"""Game state (JSON-serializable dict), moves, feedback and guess sessions."""
import copy
from .puzzle import UNITS, UNIT_NAMES, PEERS, cname
from .techniques import next_step, explain


def new_state(puzzle, solution):
    return {"puzzle": puzzle, "solution": solution, "grid": [int(x) for x in puzzle],
            "given": [ch != "0" for ch in puzzle], "marks": [[] for _ in range(81)],
            "elim": [[] for _ in range(81)], "glevel": [0] * 81, "level": 0, "stack": []}


def cands(s):
    g = s["grid"]
    return [set() if g[i] else set(range(1, 10)) - {g[j] for j in PEERS[i]} - set(s["elim"][i])
            for i in range(81)]


def place(s, i, d):
    s["grid"][i] = d; s["glevel"][i] = s["level"]; s["marks"][i] = []
    for j in PEERS[i]:
        if d in s["marks"][j]:
            s["marks"][j].remove(d)


def eliminate(s, i, d):
    if d not in s["elim"][i]:
        s["elim"][i].append(d)
    if d in s["marks"][i]:
        s["marks"][i].remove(d)


def apply_step(s, st):
    for i, d in st["placements"]:
        place(s, i, d)
    for i, d in st["eliminations"]:
        eliminate(s, i, d)


def contradictions(s):
    g, c, out = s["grid"], cands(s), []
    for ui, u in enumerate(UNITS):
        vals = [g[i] for i in u if g[i]]
        for d in set(vals):
            if vals.count(d) > 1:
                out.append(f"Two {d}s in {UNIT_NAMES[ui]}.")
        for d in range(1, 10):
            if d not in vals and not any(d in c[i] for i in u):
                out.append(f"{d} has nowhere to go in {UNIT_NAMES[ui]}.")
    out += [f"{cname(i)} has no candidates left." for i in range(81) if not g[i] and not c[i]]
    return out[:4]


def errors(s):
    return [i for i in range(81) if s["grid"][i] and not s["given"][i] and s["glevel"][i] == 0
            and str(s["grid"][i]) != s["solution"][i]]


def _snap(s):
    return copy.deepcopy({k: v for k, v in s.items() if k != "stack"})


def fb(kind, text, **kw):
    return {"kind": kind, "text": text, **kw}


def _place_move(s, i, d):
    if s["given"][i]:
        return fb("error", "That cell is a given clue.")
    if s["grid"][i] and s["glevel"][i] != s["level"]:
        return fb("error", "That digit was placed before this guess session. Cancel or keep the session first.")
    if d == 0:
        if s["grid"][i]:
            s["grid"][i] = 0; s["glevel"][i] = 0
            return fb("info", "Digit erased.")
        s["marks"][i] = []
        return fb("info", "Marks cleared.")
    s["grid"][i] = 0
    st = explain(s["grid"], cands(s), "place", i, d)
    place(s, i, d)
    if s["level"] == 0 and str(d) != s["solution"][i]:
        return fb("error", f"{cname(i)} = {d} is not right. Undo it, or press Hint for help.")
    if st:
        return fb("ok", f"Nice! That was a {st['technique']}. {st['explanation']}")
    if s["level"] == 0:
        return fb("info", "Correct, but I can't find a logical technique that gives it. Was it a guess?")
    return fb("info", "Guess placed. Follow the logic from here: look for a contradiction or for progress.")


def _mark_move(s, i, d):
    if s["grid"][i]:
        return fb("error", "That cell already has a digit.")
    if d not in s["marks"][i]:
        s["marks"][i].append(d); s["marks"][i].sort()
        return fb("info", "")
    s["marks"][i].remove(d)
    c = cands(s)
    if d not in c[i]:
        return fb("ok", f"Right, {d} cannot go in {cname(i)}.")
    st = explain(s["grid"], c, "elim", i, d)
    if st:
        eliminate(s, i, d)
        return fb("ok", f"Nice! Valid elimination by {st['technique']}. {st['explanation']}")
    if s["level"] == 0 and str(d) == s["solution"][i]:
        return fb("warn", f"Careful: {d} is actually the right digit for {cname(i)}. Put the mark back.")
    return fb("info", "Removed, but I can't verify this elimination with my techniques, so I won't rely on it.")


def _hint(s):
    bad = errors(s)
    if bad:
        return fb("error", f"{', '.join(cname(i) for i in bad)} look wrong. Fix them before I can help.", cells=bad)
    if contradictions(s) and s["level"] > 0:
        return fb("error", "This guess already leads to a contradiction. Cancel the guess session.")
    c = cands(s)
    st = next_step(s["grid"], c)
    if st:
        return fb("hint", "", step=st)
    opts = [(len(c[i]), i) for i in range(81) if len(c[i]) >= 2]
    gc = min(opts)[1] if opts else None
    extra = f" A good cell to guess in is {cname(gc)} (candidates {sorted(c[gc])})." if gc is not None else ""
    return fb("stuck", "None of my techniques applies. You need to start a guess session." + extra)


def _check_marks(s):
    c, missing, extra, empty = cands(s), [], [], 0
    for i in range(81):
        if s["grid"][i]:
            continue
        m = set(s["marks"][i])
        if not m:
            empty += 1; continue
        if c[i] - m:
            missing.append(f"{cname(i)} is missing {sorted(c[i] - m)}")
        if m - c[i]:
            extra.append(f"{cname(i)} has impossible {sorted(m - c[i])}")
    probs = missing[:6] + extra[:6]
    if not probs:
        return fb("ok", f"Your marks are consistent. ({empty} cells have no marks yet.)")
    return fb("warn", "Check your marks:\n" + "\n".join(probs))


def _guess(s, t):
    if t == "guess_start":
        if s["level"] >= 3:
            return fb("error", "Maximum guess depth reached.")
        s["stack"].append(_snap(s)); s["level"] += 1
        return fb("info", "Guess session started. Digits you place now are red. Press Cancel to go back, or Keep to check them.")
    if s["level"] == 0:
        return fb("error", "No guess session is active.")
    if t == "guess_cancel":
        stack = s["stack"]; prev = stack.pop()
        s.clear(); s.update(prev); s["stack"] = stack
        return fb("info", "Guess session cancelled. Back to the state before it.")
    wrong = [i for i in range(81) if s["glevel"][i] == s["level"] and str(s["grid"][i]) != s["solution"][i]]
    if wrong:
        return fb("warn", f"Not all guesses are right: {', '.join(cname(i) + '=' + str(s['grid'][i]) for i in wrong)}. "
                          "Look for the contradiction they cause, or cancel the session.")
    for i in range(81):
        if s["glevel"][i] == s["level"]:
            s["glevel"][i] -= 1
    s["stack"].pop(); s["level"] -= 1
    return fb("ok", "All guesses were correct, so they are now normal digits.")


def act(s, a):
    t = a["type"]
    if t == "place": f = _place_move(s, a["cell"], a["digit"])
    elif t == "mark": f = _mark_move(s, a["cell"], a["digit"])
    elif t == "hint": f = _hint(s)
    elif t == "apply_hint":
        apply_step(s, a["step"]); f = fb("ok", f"Applied: {a['step']['technique']}.")
    elif t == "reveal":
        s["grid"] = [int(x) for x in s["solution"]]; s["glevel"] = [0] * 81
        s["marks"] = [[] for _ in range(81)]; s["level"] = 0; s["stack"] = []
        f = fb("info", "Here is the solution. Press Undo to go back to your game.")
    elif t == "check_marks": f = _check_marks(s)
    elif t == "fill_marks":
        c = cands(s)
        for i in range(81):
            s["marks"][i] = sorted(c[i])
        f = fb("info", "Marks filled with every digit that is still possible.")
    elif t.startswith("guess_"): f = _guess(s, t)
    else: f = fb("error", "Unknown action.")
    ct = contradictions(s)
    if ct and s["level"] > 0 and t not in ("hint", "check_marks"):
        f["text"] += "\nThis contradicts the rules, so one of your guesses must be wrong."
    solved = s["level"] == 0 and 0 not in s["grid"] and "".join(map(str, s["grid"])) == s["solution"]
    if solved and t != "reveal":
        f = fb("ok", "Solved! Well done.")
    return {"state": s, "feedback": f, "errors": errors(s), "contradictions": ct, "solved": solved}
