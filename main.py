"""Fastest multi-source shortest paths over up to 32 road networks.

Reads the single .in file from MAKEFUN_INPUT_DIR (fallback /input) and
writes the matching .out file to MAKEFUN_OUTPUT_DIR (fallback /output).
Each map is answered with one Dijkstra run seeded with all of its hubs
at distance 0; the answer line is the number of reachable nodes and the
sum of their shortest distances.

Speed notes (the run is timed, Python start included):
- The input is all decimal integers separated by single spaces and LFs,
  so swapping those separators for commas turns it into a JSON array,
  which the C scanner in _json parses about twice as fast as
  map(int, bytes.split()). Any surprise falls back to the plain parse.
- Roads are packed into one int each, (target << 20) | length, since
  targets are below 8192 and lengths at most 1,000,000 < 2**20.
- Heap entries are packed too, (distance << 13) | node, so the C heap
  in _heapq compares plain ints instead of tuples. Importing heapq
  would compile a Python module on every run; _heapq is already C.
- Self-loops never shorten anything and are dropped while building the
  adjacency lists; the search stops as soon as every node is settled.
"""

import os
from _heapq import heapify, heappop, heappush

INF = 1 << 62
MASK_W = (1 << 20) - 1


def parse_ints(data):
    """All integers in the input, as a list."""
    try:
        from _json import make_scanner

        class Context:
            object_hook = None
            object_pairs_hook = None
            parse_int = int
            parse_float = float
            parse_constant = None
            strict = True
            memo = {}

        body = data[:-1] if data.endswith(b"\n") else data
        text = "[" + body.decode().replace(" ", ",").replace("\n", ",") + "]"
        return make_scanner(Context())(text, 0)[0]
    except Exception:
        return list(map(int, data.split()))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = next(e for e in os.listdir(in_dir) if e.endswith(".in"))
    with open(in_dir + "/" + name, "rb") as fh:
        nums = parse_ints(fh.read())

    pos = 1
    lines = []
    for _ in range(nums[0]):
        n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        if s == n:
            # Every node is a hub: all distances are 0.
            pos += 3 * m
            lines.append("%d 0" % n)
            continue
        if m == 0:
            lines.append("%d 0" % s)
            continue

        adj = [[] for _ in range(n)]
        appends = [lst.append for lst in adj]
        seg = iter(nums[pos:pos + 3 * m])
        pos += 3 * m
        for u, v, w in zip(seg, seg, seg):
            if u != v:
                appends[u]((v << 20) | w)

        dist = [INF] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)  # packed entry: distance 0, node h
        heapify(heap)

        reachable = 0
        total = 0
        while heap:
            entry = heappop(heap)
            d = entry >> 13
            u = entry & 8191
            if d != dist[u]:
                continue  # outdated entry, a shorter one settled u
            reachable += 1
            total += d
            if reachable == n:
                break
            for road in adj[u]:
                v = road >> 20
                nd = d + (road & MASK_W)
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd << 13) | v)
        lines.append("%d %d" % (reachable, total))

    with open(out_dir + "/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
