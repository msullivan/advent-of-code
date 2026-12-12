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


def flip(v):
    return turn(turn(v))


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

# position at a recursive level is

def solve_mundane(name, m):
    edges = {0, max(m)[0]}
    exits = sorted(
        [p for p, c in m.items() if c == '.' and (p[0] in edges or p[1] in edges)]
    )
    dirs = LEFT, UP, DOWN, RIGHT

    def edges(m, p):
        for _, nbr in gnbrs(p):
            if m.get(nbr) == '.':
                yield nbr, 1

    outs = {}
    for ex, dir in zip(exits, dirs):
        outs[dir] = {}
        cost, _ = dijkstra(m, edges, ex)
        for ex2, dir2 in zip(exits, dirs):
            if ex == ex2:
                continue
            if ex2 in cost:
                outs[dir][dir2] = cost[ex2]

    # print(m)
    # print(name, exits)
    # print(len(m))
    # print(name, outs)
    return outs


def solve_recursive(map, substrate):
    M = max(map)[0]
    def edges(m, pos_edge):
        p, edge = pos_edge
        sub = substrate[map[p]]
        for nbr, cost in sub[edge].items():
            yield (p, nbr), cost
        p2 = vadd(p, edge)
        if p2 in m:
            yield (p2, flip(edge)), 1

    sides = {
        RIGHT: [((M, y), RIGHT) for y in range(M+1)],
        LEFT: [((0, y), LEFT) for y in range(M+1)],
        UP: [((x, 0), UP) for x in range(M+1)],
        DOWN: [((x, M), DOWN) for x in range(M+1)],
    }

    outs = {}
    for dir1, side1 in sides.items():
        outs[dir1] = {}
        for spot in side1:
            cost, _ = dijkstra(map, edges, spot)

            for dir2, side2 in sides.items():
                if dir1 == dir2:
                    continue
                for spot2 in side2:
                    # XXX: I think it *must* be only one or we are cooked
                    if spot2 in cost:
                        print("GOT IT!!", spot2, cost[spot2])
                        outs[dir1][dir2] = cost[spot2]

    return outs


def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    s = file.read().replace('\n\n\n', '\n\n')

    data = [x.rstrip('\n').split('\n') for x in s.split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    # data = [s.rstrip('\n') for s in file]

    maps = {}
    for i in range(0, len(data), 3):
        hdr, recursive, mundane = data[i:i+3]

        m_m = {}
        for y, l in enumerate(mundane):
            for x, c in enumerate(l):
                m_m[x,y] = c
        m_r = {}
        for y, l in enumerate(recursive):
            for x, c in enumerate(l):
                m_r[x,y] = c
        name = hdr[0].split('"')[1]

        maps[name] = (m_m, m_r)

    base = {}
    for name, (mundane, recursive) in maps.items():
        base[name] = solve_mundane(name, mundane)

    for _ in range(8):
        new = {}
        for name, (mundane, recursive) in maps.items():
            new[name] = solve_recursive(maps[name][1], base)
        base = new

    res = solve_recursive(maps['T'][1], base)
    print(res)
    print(res[LEFT][RIGHT])


if __name__ == '__main__':
    main(sys.argv)
