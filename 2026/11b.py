#!/usr/bin/env python3
# needs 3.15 because I used unpacking in a comprehension!!

import sys
from collections import defaultdict, Counter, deque
# from parse import parse
import re
import math
import itertools
import heapq
import operator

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

###

def run(prog, acc):
    for line in prog:
        nums = extract(line)
        if " if " in line:
            n = nums[-1]
            cond = acc < n if "<" in line else acc > n
            if not cond:
                continue
        x = nums[0]
        if " + " in line:
            acc = acc + x
        else:
            acc = x - acc

    return acc


##############################

"""

acc2 = acc + X if acc OP Y
* acc = acc2 - X if acc2 - X OP Y
* acc = acc2 if acc2 NOT OP Y


acc2 = X - acc if acc OP Y
* acc = X - acc2 if X - acc2 OP Y
* acc = acc2 if acc2 NOT OP Y



backwards it is 'acc - X'


"""

def apply(op, cmp, nums, acc):
    paccs = []
    racc = acc - nums[0] if op == "+" else nums[0] - acc
    if cmp:
        if cmp(racc, nums[1]):
            paccs.append(racc)
        if not cmp(acc, nums[1]):
            paccs.append(acc)
    else:
        paccs.append(racc)

    return paccs


def run(prog, acc):
    accs = {2026}
    for i, line in enumerate(reversed(prog)):
        nums = extract(line)
        op = "+" if " + " in line else "-"
        if " if " in line:
            # cmp = "<" if "<" in line else ">"
            cmp = operator.lt if "<" in line else operator.gt
        else:
            cmp = None

        accs = {*apply(op, cmp, nums, acc) for acc in accs}

        print(line)
        print(accs)
        # print(i, len(accs), max(accs) - min(accs))

    return accs

def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    # data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    data = [s.rstrip('\n') for s in file]

    print(len(run(data, 2026)))

if __name__ == '__main__':
    main(sys.argv)
