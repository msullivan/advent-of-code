#!/usr/bin/env python3
# needs 3.15 because I used unpacking in a comprehension!!

import sys
from collections import defaultdict, Counter, deque
import re
import heapq
import operator
import dataclasses

def extract(s):
    return [int(x) for x in re.findall(r'(-?\d+).?', s)]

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

def mk_range(lo, hi):
    return Range(lo, hi) # if lo <= hi else None

@dataclasses.dataclass(frozen=True)
class Range:
    # I AM DOING INCLUSIVE I DON'T KNOW WHY [lo, hi]
    lo: int
    hi: int

    def size(self):
        return self.hi - self.lo + 1

    def __add__(self, n):
        assert isinstance(n, int)
        return Range(self.lo + n, self.hi + n)

    def __sub__(self, n):
        assert isinstance(n, int)
        return Range(self.lo - n , self.hi - n)

    def __rsub__(self, n):
        assert isinstance(n, int)
        return Range(n - self.hi, n - self.lo)

    def split(self, cmp, n):
        if cmp == "<":
            if self.hi < n:
                return self, None
            elif self.lo >= n:
                return None, self
            else:
                assert self.lo < n <= self.hi
                return mk_range(self.lo, n - 1), mk_range(n, self.hi)
        else:
            if self.lo > n:
                return self, None
            elif self.hi <= n:
                return None, self
            else:
                return mk_range(n + 1, self.hi), mk_range(self.lo, n)


def merge(r1, r2):
    if r2.lo <= r1.hi + 1:
        x = Range(r1.lo, max(r1.hi, r2.hi))
        return x
    else:
        return None


def apply(op, cmp, nums, acc):
    paccs = []
    racc = acc - nums[0] if op == "+" else nums[0] - acc
    if cmp:
        tp, _ = racc.split(cmp, nums[1])
        if tp:
            paccs.append(tp)

        _, fp = acc.split(cmp, nums[1])
        if fp:
            paccs.append(fp)
    else:
        paccs.append(racc)

    return paccs


def run(prog, acc):
    accs = [Range(2026, 2026)]
    for i, line in enumerate(reversed(prog)):
        nums = extract(line)
        op = "+" if " + " in line else "-"
        if " if " in line:
            cmp = "<" if "<" in line else ">"
        else:
            cmp = None

        accs = {*apply(op, cmp, nums, acc) for acc in accs}
        saccs = sorted(accs, key=lambda x: x.lo)
        accs = [saccs[0]]
        # print('====', saccs)
        for r in saccs[1:]:
            if nr := merge(accs[-1], r):
                accs[-1] = nr
            else:
                accs.append(r)

        print('===')
        print(line)
        # print(accs)
        print(i, len(accs), sum(x.size() for x in accs))
        # print(i, len(accs), max(accs) - min(accs))

    return accs

def main(args):
    file = open(args[1]) if len(args) > 1 else sys.stdin
    # data = [x.rstrip('\n').split('\n') for x in file.read().split('\n\n')]
    # data = [int(s.rstrip('\n')) for s in file]
    data = [s.rstrip('\n') for s in file]

    res = run(data, 2026)
    # print(res)
    print(len(res))
    print(sum(x.size() for x in res))
    print(res[0], res[-1])


if __name__ == '__main__':
    main(sys.argv)
