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
    lpos = list(pos)
    for i in range(len(lpos)):
        v = lpos[i]
        for dir, v2 in gnbrs(v):
            if m[v2] != '#' and v2 not in lpos:
                lpos[i] = v2
                yield tuple(lpos), 1
        lpos[i] = v


def edges_fast(m, pos):
    target = m['TARGET']
    for i in range(len(pos)):
        if pos[i] != target[i]:
            break
    else:
        return

    lpos = list(pos)
    v = lpos[i]
    for dir, v2 in gnbrs(v):
        if m[v2] != '#' and v2 not in lpos:
            lpos[i] = v2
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


def go(data):
    m = {}
    for y, l in enumerate(data):
        for x, c in enumerate(l):
            m[x,y] = c

    spots = tuple(p for p, c in m.items() if c == '@')
    for p in spots:
        m[p] = '.'

    target = tuple(p for p, c in m.items() if c == 'S')
    m['TARGET'] = target


    cost, _ = dijkstra(m, edges_fast, spots, target=target)
    return cost[target]
    # # print(m)
    # draw(m)

def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # # data = [int(s.rstrip('\n')) for s in file]
    # data = [s.rstrip('\n') for s in file]

    results = [go(r) for r in data]
    res = 1
    for r in results:
        res *= r
    print(res)

if __name__ == '__main__':
    main(sys.argv)
