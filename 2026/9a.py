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


##############################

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

def flip(v):
    return turn(turn(v))

def could_go(m, pos, dir):
    npos = vadd(pos, dir)
    c = m.get(npos, "#")
    if c == '.':
        return True
    if c == '#':
        return False
    rdir = flip(dir)
    return rdir in CONNS[c]


def do_pass(in_m):
    m = in_m.copy()

    for pos in list(m):
        c = m.get(pos, "#")
        if c != '.':
            continue

        forced = frozenset([
            dir
            for dir in VDIRS
            if flip(dir) in CONNS[m.get(vadd(pos, dir), "#")]
        ])
        assert len(forced) <= 2
        if len(forced) == 2:
            m[pos] = RCONNS[forced]
            continue

        options = [
            conn
            for conn, dirs in CONNS.items()
            if all(could_go(m, pos, dir) for dir in dirs)
            if dirs
        ]
        # print("!!", len(options))
        if len(options) == 1:
            # print("!!!", options[0])
            m[pos] = options[0]

    return m


def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    # data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    data = [s.rstrip('\n') for s in file]
    #### Read grid
    # m = defaultdict(lambda: '#')
    m = {}
    for y, l in enumerate(data):
        for x, c in enumerate(l):
            m[x,y] = c


    # print(m)
    oldm = None
    while oldm != m:
        oldm = m
        m = do_pass(m)

    draw(m)

    score = 0
    for (x, y), c in m.items():
        scale = x*1000 + y + 1
        score += scale * COST.get(c, 0)

    print(score)


if __name__ == '__main__':
    main(sys.argv)
