#!/usr/bin/env python3

import sys
from collections import defaultdict, Counter, deque
# from parse import parse
import re
import math
import itertools

from z3 import Int, Real, Solver, Optimize, sat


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




##############################



def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    # data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    data = [s.rstrip('\n') for s in file]

    def vec(s):
        return Real(f'{s}_x'), Real(f'{s}_y')

    opt = Solver() # ??
    opt.set(unsat_core=True)

    # WRONG!!!!??!?!?!?
    m = {l.split(' ')[0]: l for l in data}

    graph = defaultdict(set)
    for i, instr in enumerate(data):
        parts = instr.split(' ')
        start = parts[0]
        parts = instr.split(' ')
        if 'from' in instr:
            graph[parts[0]].add(parts[-1])
        elif 'between' in instr:
            graph[parts[0]].add(parts[-1])
            graph[parts[0]].add(parts[-3])


    for u, vs in list(graph.items()):
        for v in vs:
            graph[v].add(u)

    target = 'X'
    # target = 'SHOVEL'

    todo = [target]
    seen = set()
    while todo:
        u = todo.pop()
        if u in seen:
            continue
        seen.add(u)
        for v in graph[u]:
            todo.append(v)

    print(len(seen))
    print(len(graph))

    # for i, instr in enumerate(m.values()):
    for i, instr in enumerate(data):
        parts = instr.split(' ')
        if parts[0] not in seen:
            assert parts[-1] not in seen
            assert parts[-3] not in seen
            continue
        spot = x, y = vec(parts[0])
        if 'is at' in instr:
            ix, iy = tuple(extract(instr))
            opt.add(x == ix)
            opt.add(y == iy)
        elif 'from' in instr:
            dx, dy = tuple(extract(instr))
            x2, y2 = vec(parts[-1])
            # opt.add(x == x2 + dx)
            # opt.add(y == y2 + dy)
            opt.assert_and_track(x == x2 + dx, parts[0] + '_x' + str(i))
            opt.assert_and_track(y == y2 + dy, parts[0] + '_y' + str(i))
        else:
            v0x, v0y = vec(parts[-3])
            v1x, v1y = vec(parts[-1])
            opt.add(x - v0x == v1x - x)
            opt.add(y - v0y == v1y - y)


    res = opt.check()
    print("Conflicting constraints:", opt.unsat_core())
    assert res == sat, res
    model = opt.model()
    print(model)

    x, y = vec(target)
    tx, ty = model[x].as_long(), model[y].as_long()
    print(f'{tx},{ty}')


if __name__ == '__main__':
    main(sys.argv)
