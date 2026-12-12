[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/HeyRdzy/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/HeyRdzy/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz — lazy-mode Dijkstra solver

Entry for the [make.fun bounty](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6): exact least-weight directed paths for up to 50,000 queries, fastest CPU time wins.

`main.py` reads the single case in `/input/<id>.in`, writes answers to `/output/<id>.out`, Python 3.13 standard library only. Small cases (≤32KB) run an inline solver in `main.py`; larger ones lazily import `_solve.py`, which stream-parses the input in 32KB line-aligned chunks with the C `_json` scanner fused straight into packed adjacency (`w<<15|v`) and query groups — no whole-file translate/decode, no giant int list, no slice copies — then lazily imports exactly one solver matched to the case shape:

- `_bidir.py` — bidirectional Dijkstra when there are few distinct query pairs but many queries (skipped for grid-like local graphs, where per-source SSSP wins; reverse adjacency is derived from the packed adjacency only when bidir is chosen)
- `_dial.py` — Dial bucket Dijkstra for tiny integer weights (max ≤ 64)
- `_touched.py` — encoded-edge Dijkstra with touched-list distance reset for many sources
- `_chain.py` — packed-edge Dijkstra with the best successor inlined (no heap round-trip) for long heavy chains
- `_hub.py` — encoded Dijkstra with bulk heapify for huge out-degree hubs
- `_enc.py` — plain encoded-edge/encoded-heap Dijkstra with target early-stop otherwise

Distances are exact Python integers (answers past 2^53 stay exact); unreachable targets answer `-1`, `s == t` answers `0`.

## Run

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```
