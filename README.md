# 2D Room Blockout Lite — Greedy Rectangle Collision Merger (MIT)

<p align="center"><a href="https://p054007089.itch.io/2d-room-blockout-editor"><img src="https://img.itch.zone/aW1nLzM1MDQwMTM3LmdpZg==/original/%2FiKyrI.gif" alt="2D Room Blockout & Collision Exporter preview" width="520" /></a></p>

[![License: MIT](https://img.shields.io/badge/License-MIT-brightgreen.svg)](LICENSE)
[![Python: 3.9+ stdlib](https://img.shields.io/badge/Python-3.9%2B_zero_deps-blue.svg)](#lite-vs-pro)

A zero-dependency, **100% local** Python CLI that merges adjacent solid, one-way, and hazard tiles in a single-layer 2D integer room grid into minimal axis-aligned collision rectangles — reducing bloated per-tile physics shapes down to clean bounding boxes.

<p align="center">
  <strong><a href="https://p054007089.itch.io/2d-room-blockout-editor" target="_blank" rel="noopener">▶ Paint &amp; Jump-Test a Room Free on itch.io (Live WASD Playtest)</a></strong>
  &nbsp;&middot;&nbsp;
  <a href="https://hocheung5.gumroad.com/l/2d-room-blockout-editor/LAUNCH" target="_blank" rel="noopener">Pro Studio: Multi-Room Maps + Godot 4 .tscn + Unity JSON + 6 Templates ($4.99 w/ Code LAUNCH, Reg. $6.99)</a>
</p>

## Lite vs. Pro

| Capability | Lite (this repo, MIT) | [Pro Studio ($4.99 w/ `LAUNCH`, Reg. $6.99)](https://hocheung5.gumroad.com/l/2d-room-blockout-editor/LAUNCH) |
| :--- | :---: | :---: |
| Single-layer greedy rectangle collision merger &amp; verifier CLI + 1 sample JSON | Included | Included |
| Browser room painter (`32×18`) + live WASD jump-test + JSON download | Free on itch.io | **Multi-room offline studio** |
| **6 CC0 genre room templates** + door-linked world map (`185–232` → `17–25` rects) | — | **Included** |
| **Godot 4 `.tscn`** (`CollisionShape2D` + `RectangleShape2D` + `Polygon2D` fills) | — | **Included** |
| **Unity 2D JSON** (`BoxCollider2D` + `PlatformEffector2D` + trigger `BoxCollider2D`) | — | **Included** |
| Full CLI (`merge / verify / export-godot / export-unity`) | `merge / verify` | **Included** |

## Quick start (Lite)

```bash
python3 room_lite.py merge samples/castle_courtyard.json --out out/merged.json
python3 room_lite.py verify out/merged.json
python3 -I -m unittest discover -s tests -v
```

`merge` collapses `solid` (1), `oneway` (2), and `hazard` (3) tiles into exact non-overlapping covering rectangles (sample `castle_courtyard`: `190` solid tiles → `19` merged rects, `-90%`). `verify` checks bounds, spawn/goal counts, and coverage integrity. Exit codes: `0` ok, `1` verification errors, `2` usage / input error.

## Honest Scope

Single-layer integer grid only. Written to documented Godot 4.x text-scene and Unity 2D collider conventions and verified via automated greedy-merge area equivalence, overlap, parity, and syntax tests (not opened or compiled in a live editor binary). Zero generative AI art, zero cloud uploads. AI coding and documentation assistants were used during authoring. MIT licensed.

Sample room JSON (`samples/castle_courtyard.json`) is an original layout released under CC0 1.0 Universal. Zero generative AI art was used.
