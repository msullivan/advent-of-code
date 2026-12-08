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


##############################

def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    # data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    data = [s.rstrip('\n') for s in file]

    seed = data[0].split(' ')[1]
    start, = extract(data[1])
    length, = extract(data[2])
    print(seed, start, length)

    start += 100000000000000

    L = len(seed)
    N = 1
    while L < start + length:
        L += N
        N += 1
    print(L, N)

    total = N

    L = len(seed)
    N = 1
    first = 1
    while N < total - 2:
        if len(seed) < 2 * total:
            seed += ''.join(reversed(seed[N-1:N+N-1]))
        L += N
        N += 1

    # print(seed, N)

    extra = ''.join(reversed(seed[N-1:N+N-1]))
    N += 1
    extra += ''.join(reversed(seed[N-1:N+N-1]))
    print("LEN", len(extra))
    rs = start - 1 - L

    print(L, N, len(seed), start)
    print(extra[rs:rs+length])

if __name__ == '__main__':
    main(sys.argv)
