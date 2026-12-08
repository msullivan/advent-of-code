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
    return tuple([int(c * y) for y in v2])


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

def add(off, v):
    match v:
        # case str():
        #     return ['from', v, off]
        # case ['from', v, off2]:
        #     return ['from', v, vadd(off, off2)]
        # case ['between', v1, v2]:
        #     return ['between', add(v1, off), add(v2, off)]
        case _:
            return vadd(v, off)

def between(v1, v2):
    # if not isinstance(v2, tuple):
    #     v1, v2 = v2, v1

    if isinstance(v1, tuple) and isinstance(v2, tuple):
        return vadd(v1, vscale(0.5, vsub(v2, v1)))

    return ['between', v1, v2]

    # match v1:
    #     case str():
    #         return ['from', v, off]
    #     case ['from', v, off2]:
    #         return ['from', v, vadd(off, off2)]
    #     case ['between', v1, v2]:
    #         return ['between', add(v1, off), add(v2, off)]
    #     case _:
    #         return vadd(v, off)


def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    # data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    data = [s.rstrip('\n') for s in file]

    m = {l.split(' ')[0]: l for l in data}

    missing = set()
    def go(v):
        if v not in m:
            # k = 10**(len(missing)+4)
            # missing[v] = (k, k)
            # return (k, k)
            missing.add(v)
            return (-1000000000, -100000000)
            return v

        instr = m[v]
        print(instr)
        parts = instr.split(' ')
        # print(instr)
        if 'is at' in instr:
            return tuple(extract(instr))
        elif 'from' in instr:
            off = tuple(extract(instr))
            # if parts[-1] not in m:
            #     print(instr)
            pos = go(parts[-1])
            return add(off, pos)
        else:
            # if parts[-3] not in m or parts[-1] not in m:
            #     print(instr)
            v0, v1 = go(parts[-3]), go(parts[-1])
            return between(v0, v1)

    go('X')

    for instr in list(m.values()):
        parts = instr.split(' ')
        if 'from' in instr and parts[-1] not in m:
            assert parts[0] in m, parts[0]
            tx, ty = vscale(-1, tuple(extract(instr)))
            reverse = f'{parts[-1]} is {tx},{ty} from {parts[0]}'
            if parts[-1] in missing:  # WAIT
                print("!!!!", reverse)
            # m[parts[-1]] = reverse
            # print("ADDED", parts[-1])

            # print(instr)
        elif 'between' in instr:
            if parts[-1] in missing or parts[-3] in missing:  # WAIT
                print("!!!!", instr)


    # tx, ty = go('SHOVEL')
    # print(f'{tx},{ty}')

    res = go('X')

    print(res)
    # print(f'{tx},{ty}')

    print("!!!", missing)



if __name__ == '__main__':
    main(sys.argv)

"""

X is between Q and PB
Q is -62,-62 from H
PB is between NQMB and PVPN
NQMB is between GWPS and HN
GWPS is +10,-152 from MRVGG

"""
