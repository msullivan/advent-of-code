#!/usr/bin/env python3

import sys
from collections import defaultdict, Counter, deque
# from parse import parse
import re
import math
import itertools
import heapq

def extract(s):
    return [int(x) for x in re.findall(r'(-?\d+).?', s)]

def vadd(v1, v2):
    if len(v1) == 2:
        return v1[0] + v2[0], v1[1] + v2[1]
    elif len(v1) == 3:
        return v1[0] + v2[0], v1[1] + v2[1], v1[2] + v2[2]
    else:
        # ... this is so slow.
        return tuple([x + y for x, y in zip(v1, v2)])

def vsub(v1, v2):
    return tuple([x - y for x, y in zip(v1, v2)])

def vscale(c, v2):
    return tuple([c * y for y in v2])

def dot(v1, v2):
    return sum([x * y for x, y in zip(v1, v2)])


def ichr(i):
    return chr(ord('a') + i)

def iord(c):
    return ord(c.lower()) - ord('a')

def optidx(d, opt=max, nth=0):
    if not isinstance(d, dict):
        d = dict(enumerate(d))
    rv = opt(d.values())
    return [i for i, v in d.items() if v == rv][nth], rv

LETTERS = "abcdefghijklmnopqrstuvwxyz"

UP, RIGHT, DOWN, LEFT = VDIRS = (0, -1), (1, 0), (0, 1), (-1, 0),
DIRS = {'N': UP, 'E': RIGHT, 'S': DOWN, 'W': LEFT }
ALL_DIRS = [(x, y) for x in [-1,0,1] for y in [-1,0,1] if not x == y == 0]

def gnbrs(s, dirs=VDIRS):
    return [(dir, vadd(s, dir)) for dir in dirs]

def turn(v, d='left'):
    n = -1 if d == 'left' else 1
    return VDIRS[(VDIRS.index(v) + n) % len(VDIRS)]


import heapq
# This is A* if you pass a heuristic and a target, otherwise Dijkstra's
# edges should return a sequence of (nbr, weight) pairs
def dijkstra(m, edges, start, heuristic=None, target=None):
    cost = {start: 0}
    path = {}
    todo = [(0, 0, start)]
    explored = 0

    while todo and todo[0][-1] != target:
        _, k, cur = heapq.heappop(todo)
        if k != cost[cur]:
            continue
        explored += 1

        nbrs = list(edges(m, cur))
        for nbr, weight in nbrs:
            ncost = cost[cur] + weight
            if nbr not in cost or ncost < cost[nbr]:
                cost[nbr] = ncost
                path[nbr] = cur
                hcost = ncost if not heuristic else ncost + heuristic(nbr)
                heapq.heappush(todo, (hcost, ncost, nbr))

    return cost, path

##############################

COORDS = [
    (47, 30),
    (29, 59),
    (56, 35),
]

# COORDS = [
#     (11, 20),
#     (10, 22),
#     (12, 20),
# ]

def getpath(paths, start, end):
    path = [end]
    while end != start:
        end = paths[end]
        path.append(end)

    path.reverse()
    return path

def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    # data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    data = [s.rstrip('\n') for s in file]

    m = defaultdict(list)
    for l in data:
        n, r = l.split('-')
        n = int(n)
        rs = extract(r)
        for r in rs:
            m[n].append(r)
            m[r].append(n)

    corners = [u for u, vs in m.items() if len(vs) == 2]

    def edges(m, u):
        return [(v, 1) for v in m[u]]

    outs, apaths = zip(*[dijkstra(m, edges, corner) for corner in corners])

    middle = [
        u
        for u in m
        if all(outs[0][u] == x[u] for x in outs)
    ]
    assert len(middle) == 1

    paths = apaths[0]

    ncorners = sorted(
        corners,
        key=lambda u: outs[0][u],
    )

    c0, c1, c2, _ = ncorners
    path0 = getpath(paths, c0, c1)
    path1 = getpath(paths, c0, c2)

    def getcoord(u):
        out, _ = dijkstra(m, edges, u)
        return (
            min(out[v] for v in path0),
            min(out[v] for v in path1),
        )

    coords = [getcoord(i) for i in (1,2,3)]

    bases_candidates = [(dx, dy) for dx in VDIRS for dy in VDIRS if not dot(dx, dy)]

    def transform(basis, v):
        return vadd(vscale(v[0], basis[0]), vscale(v[1], basis[1]))

    for cand in bases_candidates:
        spots = [transform(cand, v) for v in coords]
        offset = vsub(COORDS[0], spots[0])
        nspots = [vadd(offset, v) for v in spots]

        if nspots == COORDS:
            break
    else:
        assert 0


    tx, ty = vadd(offset, transform(cand, getcoord(2026)))
    print(middle[0])
    print(f'{tx},{ty}')


if __name__ == '__main__':
    main(sys.argv)
