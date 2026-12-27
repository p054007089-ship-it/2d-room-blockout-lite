#!/usr/bin/env python3
"""2D Room Blockout Lite (MIT) - greedy rectangle collision merger & verifier (Python 3.9+ stdlib only).

  room_lite.py merge  ROOM.json [--out MERGED.json]
  room_lite.py verify ROOM.json

Reads a single-layer "roomblockout-1" room JSON, greedily merges solid (1), one-way (2), and hazard (3)
tiles into exact non-overlapping covering rectangles, and verifies bounds, spawn/goal counts, and coverage.
Exit codes: 0 ok, 1 verification errors, 2 usage / input error.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_verify as ver  # noqa: E402

SOLID, ONEWAY, HAZARD, SPAWN, GOAL, DOOR = 1, 2, 3, 4, 5, 6


def greedy_merge_rects(grid, tile_value: int, kind: str) -> list:
    h = len(grid)
    w = len(grid[0]) if h else 0
    used = [[False] * w for _ in range(h)]
    rects = []
    for y in range(h):
        for x in range(w):
            if used[y][x] or grid[y][x] != tile_value:
                continue
            rw = 0
            while x + rw < w and not used[y][x + rw] and grid[y][x + rw] == tile_value:
                rw += 1
            rh = 1
            while y + rh < h and all(not used[y + rh][x + dx] and grid[y + rh][x + dx] == tile_value for dx in range(rw)):
                rh += 1
            for dy in range(rh):
                for dx in range(rw):
                    used[y + dy][x + dx] = True
            rects.append({"x": x, "y": y, "w": rw, "h": rh, "kind": kind})
    return rects


def merge_room(doc: dict) -> dict:
    if doc.get("format") != "roomblockout-1":
        raise ValueError("unsupported format: %r" % (doc.get("format"),))
    g = doc["grid"]
    solids = greedy_merge_rects(g, SOLID, "solid")
    oneways = greedy_merge_rects(g, ONEWAY, "oneway")
    hazards = greedy_merge_rects(g, HAZARD, "hazard")
    raw = sum(1 for row in g for v in row if v in (SOLID, ONEWAY, HAZARD))
    mrg = len(solids) + len(oneways) + len(hazards)
    out = dict(doc)
    out["collisions"] = {"solid": solids, "oneway": oneways, "hazard": hazards}
    out["stats"] = {"raw_tiles": raw, "merged_rects": mrg, "reduction_pct": int((raw - mrg) * 100 // raw) if raw else 0}
    return out


def cmd_merge(a):
    doc = json.load(open(a.input, encoding="utf-8"))
    out = merge_room(doc)
    dest = a.out or a.input
    with open(dest, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=2) + "\n")
    st = out["stats"]
    print("merged %s: %d tiles -> %d rects (%d%% fewer) -> %s" % (out["id"], st["raw_tiles"], st["merged_rects"], st["reduction_pct"], dest))
    return 0


def cmd_verify(a):
    doc = json.load(open(a.input, encoding="utf-8"))
    errs, warns = ver.verify_room(doc)
    for w in warns:
        print("WARN  " + w)
    for e in errs:
        print("ERROR " + e)
    print("%s: %d errors, %d warnings" % (doc.get("id", "room"), len(errs), len(warns)))
    return 1 if errs else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("merge")
    p.add_argument("input")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_merge)
    p = sub.add_parser("verify")
    p.add_argument("input")
    p.set_defaults(fn=cmd_verify)
    a = ap.parse_args(argv)
    try:
        return a.fn(a)
    except (FileNotFoundError, json.JSONDecodeError, ValueError, KeyError) as exc:
        print("ERROR " + str(exc))
        return 2


if __name__ == "__main__":
    sys.exit(main())
