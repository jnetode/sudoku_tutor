from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from core.puzzle import parse, validate, solve
from core.game import new_state, act
from core.generator import generate, rate, NAMES

app = FastAPI()
STATIC = Path(__file__).parent / "static"


def _started(p, sol, lv, steps, hardest, exact=True):
    return {"ok": True, "state": new_state(p, sol),
            "rating": {"name": NAMES[lv], "steps": steps, "hardest": hardest, "exact": exact,
                       "clues": sum(ch != "0" for ch in p)}}


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.post("/api/new")
def new(body: dict):
    level = body.get("level", "easy")
    p, sol, lv, steps, hardest = generate(level)
    return _started(p, sol, lv, steps, hardest, exact=NAMES[lv].lower() == level)


@app.post("/api/start")
def start(body: dict):
    try:
        p = parse(body.get("text", ""))
    except ValueError as e:
        return {"ok": False, "errors": [{"msg": str(e), "cells": []}]}
    errs = validate(p)
    if errs:
        return {"ok": False, "errors": errs, "preview": p}
    lv, steps, hardest = rate(p)
    return _started(p, solve(p, 1)[0], lv, steps, hardest)


@app.post("/api/act")
def do_act(body: dict):
    return act(body["state"], body["action"])


if __name__ == "__main__":
    import socket, sys
    import uvicorn
    lan = "--lan" in sys.argv
    if lan:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]
        except OSError:
            ip = "<your-computer-ip>"
        finally:
            s.close()
        print(f"\n  Open on your phone/tablet (same Wi-Fi): http://{ip}:8000\n")
    uvicorn.run(app, host="0.0.0.0" if lan else "127.0.0.1", port=8000)
