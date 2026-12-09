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
    return v1[0] + v2[0], v1[1] + v2[1]


UP, RIGHT, DOWN, LEFT = VDIRS = (0, -1), (1, 0), (0, 1), (-1, 0),
DIRS = {'N': UP, 'E': RIGHT, 'S': DOWN, 'W': LEFT }

def gnbrs(s, dirs=VDIRS):
    return [(dir, vadd(s, dir)) for dir in dirs]

def nbrs(s, dirs=VDIRS):
    return [nbr for _, nbr in gnbrs(s, dirs=dirs)]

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
            l += painted.get((x,y), "#").replace(".", " ")
        l += "\n"
    print(l)


##############################


# union-find??
def uf_create(uf, k):
    assert k not in uf, (k, uf[k])
    uf[k] = k
    return k


def uf_find(uf, k):
    k2 = uf[k]
    if k2 == k:
        return k
    else:
        k3 = uf_find(uf, k2)
        uf[k] = k3
        return k3


def uf_union(uf, k1, k2):
    k1 = uf_find(uf, k1)
    uf[k1] = uf_find(uf, k2)
    return uf[k1]


#####

COST = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}
_CONNECTIONS = {
    '-': 'EW',
    '|': 'NS',
    'F': 'SE',
    'L': 'NE',
    '7': 'SW',
    'J': 'NW',
    '.': '',
    '#': '',
}
CONNS = {
    k: frozenset([DIRS[v] for v in vs])
    for k, vs in _CONNECTIONS.items()
}
RCONNS = {v: k for k, v in CONNS.items()}

FLIP = {v: turn(turn(v)) for v in VDIRS}

def could_go(m, pos, dir):
    npos = vadd(pos, dir)
    c = m.get(npos, "#")
    if c == '.':
        return True
    if c == '#':
        return False
    rdir = FLIP[dir]
    return rdir in CONNS[c]


def get_options(m, pos):
    forced = frozenset([
        dir
        for dir in VDIRS
        if FLIP[dir] in CONNS[m.get(vadd(pos, dir), "#")]
    ])

    return [
        conn
        for conn, dirs in CONNS.items()
        if all(could_go(m, pos, dir) for dir in dirs)
        if forced <= dirs
        if dirs
    ]

class BackTrack(Exception):
    pass


def connected(m, start=(0,0)):
    seen = set()
    q = [start]
    while q:
        node = q.pop()
        for _, nbr in gnbrs(node, CONNS[m[node]]):
            if (
                nbr not in seen
                # and ...
            ):
                q.append(nbr)
                seen.add(nbr)

    return seen


def draw_masked(m, s):
    nm = {k: ' ' if k not in s and c != '#' else c for k, c in m.items() }
    draw(nm)


backtracks = 0
choices = 0
def backtrack():
    global backtracks
    backtracks += 1
    raise BackTrack


def place(m, uf, pos, c, setup=False):
    m[pos] = c

    if c in '.':  # just for setup
        return

    k = uf_create(uf, pos)
    for dir, nbr in gnbrs(pos, CONNS[c]):
        # if not setup:
        #     assert could_go(m, pos, dir), (pos, c, dir, m.get(nbr))
        if nbr not in uf:
            continue
        nk = uf_find(uf, nbr)
        if k == nk:
            if len(uf) != len(m):
                backtrack()
        k = uf_union(uf, k, nk)

    if not setup and len(uf) == len(m):
        live = {k for k, c2 in m.items() if c2 != '#'}
        total = {uf_find(uf, k) for k in live}
        # assert len(total) == 1, total
        if len(total) != 1:
            print("END BACKTRACKING!!!", len(total))
            draw(m)

            print(total)
            for x in total:
                print('=====', x)
                print(draw_masked(m, connected(m, x)))
                print()
                print()

            raise AssertionError("THIS IS FUCKED UP")


def go(m, uf, q):
    while q:
        pos = q.pop()
        c = m.get(pos, "#")
        if c != '.':
            continue

        options = get_options(m, pos)
        if len(options) == 0:
            backtrack()

        # print("!!", len(options))
        if len(options) == 1:
            # print("!!!", options[0])
            place(m, uf, pos, options[0])
            q.extend(nbrs(pos))


def search(m, uf):
    global choices
    fst = next((pos for pos, c in m.items() if c == '.'), None)
    if fst == None:
        return m
    options = get_options(m, fst)
    for opt in options:
        choices += 1
        nm = m.copy()
        nuf = uf.copy()
        try:
            place(nm, nuf, fst, opt)
            go(nm, nuf, nbrs(fst))
            return search(nm, nuf)
        except BackTrack:
            pass
    backtrack()

def get_score(m):
    score = 0
    for (x, y), c in m.items():
        scale = x*1000 + y + 1
        score += scale * COST.get(c, 0)
    return score


def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    # data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    data = [s.rstrip('\n') for s in file]
    #### Read grid
    # m = defaultdict(lambda: '#')
    m = {}
    uf = {}
    for y, l in enumerate(data):
        for x, c in enumerate(l):
            place(m, uf, (x,y), c, setup=True)

    trace_squares = sum(c != '#' for c in m.values())

    go(m, uf, list(m))
    part1 = get_score(m)

    # draw(m)

    m = search(m, uf)
    # draw(m)

    # seen = connected(m)
    # assert len(seen) == trace_squares, len(seen)

    print("BACKTRACKS:", backtracks)
    print("CHOICES:", choices)
    print(part1)
    print(get_score(m))


if __name__ == '__main__':
    main(sys.argv)
