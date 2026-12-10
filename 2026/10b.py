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


def draw(painted):
    minx = min(x for x, y in painted)
    miny = min(y for x, y in painted)
    maxx = max(x for x, y in painted)
    maxy = max(y for x, y in painted)

    l = ""
    # XXX: add reversed if needed
    for y in list((range(miny, maxy+1))):
        for x in range(minx, maxx+1):
            l += painted.get((x,y), "#")
        l += "\n"
    print(l)


# def set(t, i, v):
#     lt = list(t)
#     lt[i] = v
#     return tuple(lt)


def edges(m, pos):
    # XXX: CHAIN ROBOT COLLISIONS???
    for dir in VDIRS:
        lpos = list(pos)
        for i, v in enumerate(lpos):
            v2 = vadd(lpos[i], dir)
            if m[v2] != '#':
                lpos[i] = v2

        if len(set(lpos)) == len(lpos):
            yield tuple(lpos), 1



# This is A* if you pass a heuristic and a target, otherwise Dijkstra's
# edges should return a sequence of (nbr, weight) pairs
def dijkstra(m, edges, start, heuristic=None, target=None):
    cost = {start: 0}
    path = {}
    todo = [(0, 0, start)]
    explored = 0

    while todo and todo[0][-1] != target:
        _, k, cur = heapq.heappop(todo)
        # print(cur)
        if k != cost[cur]:
            continue
        explored += 1
        if explored % 100000 == 0:
            print(explored)

        nbrs = list(edges(m, cur))
        for nbr, weight in nbrs:
            ncost = cost[cur] + weight
            if nbr not in cost or ncost < cost[nbr]:
                cost[nbr] = ncost
                path[nbr] = cur
                hcost = ncost if not heuristic else ncost + heuristic(nbr)
                heapq.heappush(todo, (hcost, ncost, nbr))

    return cost, path

def dist(v1, v2):
    return abs(v1[0] - v2[0]) + abs(v1[1] - v2[1])


def go(data):
    m = {}
    for y, l in enumerate(data):
        for x, c in enumerate(l):
            m[x,y] = c

    # XXX: there is no guarantee really that the spots and targets
    # will line up right!!!
    # but they do.
    spots = tuple(p for p, c in m.items() if c == '@')
    for p in spots:
        m[p] = '.'

    target = tuple(p for p, c in m.items() if c == 'S')

    # run the "dijkstra" (really just BFS) once for each shelter in
    # isolation to find the actual maze distance to each square
    costs = []
    for t in target:
        cost, _ = dijkstra(
            m,
            edges,
            (t,),
        )
        costs.append(cost)

    # heuristic is the maximum distance that any robot must go
    # has to be maximum because an A* heuristic must not overestimate
    def h(p):
        return max(c[(pi,)] for c, pi in zip(costs, p))

    # this "dijkstra" is A*
    cost, _ = dijkstra(
        m,
        edges,
        spots,
        heuristic=h,
        target=target,
    )
    print("===", cost[target])
    return cost[target]


def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]

    results = [go(r) for r in data]
    res = 1
    for r in results:
        print(r)
        res *= r
    print(res)

if __name__ == '__main__':
    main(sys.argv)
