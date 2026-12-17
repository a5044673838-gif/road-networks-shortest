# road-networks-shortest

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/a5044673838-gif/road-networks-shortest/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/a5044673838-gif/road-networks-shortest/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest-Python entry for the "32 Road Networks" bounty: for each of up to
32 directed, weighted road networks (up to 5,000 nodes, 25,000 roads and
10 dispatch hubs per map), report how many nodes are reachable from any
hub and the sum of their shortest distances.

Each map gets one multi-source Dijkstra run seeded with all of its hubs
at distance 0, so hub count does not multiply the work. The timed run
includes Python's start, so the implementation leans on C where it can:

- The input is plain decimal integers separated by single spaces and
  line feeds; swapping those separators for commas turns it into a JSON
  array, which the C scanner in `_json` parses about twice as fast as
  `map(int, bytes.split())`. Any surprise falls back to the plain parse.
- Roads are packed into a single int each, `(target << 20) | length`,
  and heap entries are packed as `(distance << 13) | node`, so the C
  heap in `_heapq` compares plain ints instead of tuples. Importing the
  Python `heapq` module would cost its compile time on every run.
- Self-loops are dropped while building the adjacency lists, outdated
  heap entries are skipped by comparing against the settled distance,
  and the search stops as soon as every node is settled.
- Distances and their sum stay in exact Python integers, so sums past
  10^13 are written out digit for digit.

## Run it

The program reads the single `<id>.in` file from the input directory and
writes `<id>.out` to the output directory, one line per map:
`<reachable nodes> <sum of shortest distances>`. Standard input is not
read and nothing is printed.

The directories come from the environment variables `MAKEFUN_INPUT_DIR`
and `MAKEFUN_OUTPUT_DIR`, falling back to `/input` and `/output` when
they are unset:

```sh
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output \
    python3 -P -s main.py
```

Python 3.13, standard library only.
