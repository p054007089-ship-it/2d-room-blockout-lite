#!/usr/bin/env python3
"""Room blockout & merged collision verifier (Python 3.9+ stdlib only). Shared by Lite and Pro."""

from __future__ import annotations

EMPTY, SOLID, ONEWAY, HAZARD, SPAWN, GOAL, DOOR = 0, 1, 2, 3, 4, 5, 6
KIND_TILE = {"solid": SOLID, "oneway": ONEWAY, "hazard": HAZARD}


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def verify_room(doc: dict):
    """Verify a roomblockout-1 dict (with optional embedded collisions/entities). Returns (errors, warnings)."""
    err, warn = [], []
    if doc.get("format") != "roomblockout-1":
        return ["unsupported format: %r" % (doc.get("format"),)], warn
    for k in ("id", "width", "height", "tile_size", "grid"):
        if k not in doc:
            err.append("missing key: " + k)
    if err:
        return err, warn
    w, h = doc["width"], doc["height"]
    if not (_is_int(w) and _is_int(h) and w > 0 and h > 0):
        return ["width and height must be positive integers"], warn
    grid = doc["grid"]
    if len(grid) != h or any(len(r) != w for r in grid):
        return ["grid dimensions do not match width x height"], warn
    spawns, goals, doors = 0, 0, []
    for y, row in enumerate(grid):
        for x, v in enumerate(row):
            if not _is_int(v) or not (0 <= v <= 6):
                err.append("invalid tile %r at (%d,%d)" % (v, x, y))
            elif v == SPAWN:
                spawns += 1
            elif v == GOAL:
                goals += 1
            elif v == DOOR:
                doors.append((x, y))
    if spawns == 0:
        err.append("room has no Spawn marker (tile 4)")
    elif spawns > 1:
        err.append("room has %d Spawn markers (expected exactly 1)" % spawns)
    if goals == 0:
        warn.append("room has no Goal marker (tile 5)")

    # Verify optional embedded merged collision rects against the raw grid
    if "collisions" in doc:
        cols = doc["collisions"]
        if not isinstance(cols, dict):
            err.append("collisions must be an object")
        else:
            for kind, tval in KIND_TILE.items():
                rects = cols.get(kind, [])
                cover = [[0] * w for _ in range(h)]
                for rc in rects:
                    for fk in ("x", "y", "w", "h"):
                        if not _is_int(rc.get(fk)):
                            err.append("%s rect has non-integer %s" % (kind, fk))
                            break
                    else:
                        rx, ry, rw, rh = rc["x"], rc["y"], rc["w"], rc["h"]
                        if rw <= 0 or rh <= 0 or rx < 0 or ry < 0 or rx + rw > w or ry + rh > h:
                            err.append("%s rect out of bounds: (%d,%d,%d,%d)" % (kind, rx, ry, rw, rh))
                            continue
                        for dy in range(rh):
                            for dx in range(rw):
                                cover[ry + dy][rx + dx] += 1
                for y in range(h):
                    for x in range(w):
                        want = 1 if grid[y][x] == tval else 0
                        got = cover[y][x]
                        if got != want:
                            if got > 1:
                                err.append("%s overlap at (%d,%d)" % (kind, x, y))
                            elif want == 1 and got == 0:
                                err.append("%s tile uncovered at (%d,%d)" % (kind, x, y))
                            else:
                                err.append("%s rect covers wrong tile at (%d,%d)" % (kind, x, y))
    return err, warn


def verify_world(world: dict):
    """Verify a multi-room roomblockout-world-1 dict."""
    err, warn = [], []
    if world.get("format") != "roomblockout-world-1":
        return ["unsupported world format: %r" % (world.get("format"),)], warn
    rooms = world.get("rooms", [])
    if not rooms:
        return ["world has no rooms"], warn
    ids = [r.get("id") for r in rooms]
    if len(set(ids)) != len(ids):
        err.append("duplicate room IDs in world")
    known = set(ids)
    coords = set()
    for r in rooms:
        re_, rw_ = verify_room(r)
        rid = r.get("id", "?")
        err.extend("%s: %s" % (rid, e) for e in re_)
        warn.extend("%s: %s" % (rid, w) for w in rw_)
        wp = r.get("world_pos", {"x": 0, "y": 0})
        pos = (wp.get("x", 0), wp.get("y", 0))
        if pos in coords:
            err.append("world grid overlap at %s (%s)" % (pos, rid))
        coords.add(pos)
        for d in r.get("doors", []):
            tgt = d.get("target_room")
            if tgt and tgt not in known:
                err.append("%s: door targets unknown room %s" % (rid, tgt))
    return err, warn
