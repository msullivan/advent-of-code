#!/usr/bin/env python3
# needs 3.15 because I used unpacking in a comprehension!!


"""
need to make
g(n) = f(n + k)

lt_k st lt_k(n) iff n < k (as a signed N-bit two's complement int)


"""

import sys
from collections import defaultdict, Counter, deque
import re
import heapq
import operator
from functools import lru_cache
from dataclasses import dataclass

def memoize[T](x: T) -> T:
    """lru_cache wrapper to pass maxsize and give the right type"""
    return lru_cache(maxsize=None)(x)  # type: ignore


def extract(s):
    return [int(x) for x in re.findall(r'-?\d+', s)]


@dataclass(eq=False, frozen=True)
class Node:
    var: int
    false: Node
    true: Node

    @classmethod
    @memoize
    def new(cls, var: int, false: Node, true: Node) -> Node:
        if false is true:
            return false
        return Node(var, false, true)


class LeafNode(Node):
    def __init__(self, val: bool) -> None:
        object.__setattr__(self, 'var', 1000000000)
        self.val = val

    def __repr__(self) -> str:
        return f'<{self.val}>'


TrueLeaf = LeafNode(True)
FalseLeaf = LeafNode(False)


def addr_mask_to_bdd(addr: Tuple[int, int], nbits: int) -> Node:
    val_bits, mask_bits = addr

    node: Node = TrueLeaf
    for i in range(nbits-1, -1, -1):
        # generate no node if the bit is an X
        if not (mask_bits & (1 << i)):
            if val_bits & (1 << i):
                node = Node.new(var=i, false=FalseLeaf, true=node)
            else:
                node = Node.new(var=i, false=node, true=FalseLeaf)

    return node


def var_bdd(var: int) -> Node:
    return Node.new(var, FalseLeaf, TrueLeaf)


# not actually used anymore (because I implemented andn directly)
@memoize
def negate_bdd(bdd: Node) -> Node:
    if bdd is TrueLeaf:
        return FalseLeaf
    elif bdd is FalseLeaf:
        return TrueLeaf
    else:
        return Node.new(
            bdd.var, false=negate_bdd(bdd.false), true=negate_bdd(bdd.true))


def merge_bdds(lhs: Node, rhs: Node, f: Callable[[Node, Node], Node]) -> Node:
    """Handle the non-base-case portion of common binary ops"""
    # If both nodes have the same variable, recurse on both of them
    if lhs.var == rhs.var:
        return Node.new(lhs.var,
                        false=f(lhs.false, rhs.false),
                        true=f(lhs.true, rhs.true))
    # If one variable is earlier than the other, only recurse on the
    # subtrees of the earlier node.
    elif lhs.var < rhs.var:
        return Node.new(lhs.var,
                        false=f(lhs.false, rhs),
                        true=f(lhs.true, rhs))
    else:
        return Node.new(rhs.var,
                        false=f(lhs, rhs.false),
                        true=f(lhs, rhs.true))


# not actually used anymore (because I implemented andn directly)
@memoize
def and_bdds(lhs: Node, rhs: Node) -> Node:
    if lhs is TrueLeaf and rhs is TrueLeaf:
        return TrueLeaf
    elif lhs is FalseLeaf or rhs is FalseLeaf:
        return FalseLeaf
    else:
        return merge_bdds(lhs, rhs, and_bdds)


@memoize
def andn_bdds(lhs: Node, rhs: Node) -> Node:
    if lhs is TrueLeaf and rhs is FalseLeaf:
        return TrueLeaf
    elif lhs is FalseLeaf or rhs is TrueLeaf:
        return FalseLeaf
    else:
        return merge_bdds(lhs, rhs, andn_bdds)


@memoize
def or_bdds(lhs: Node, rhs: Node) -> Node:
    if lhs is TrueLeaf or rhs is TrueLeaf:
        return TrueLeaf
    elif lhs is FalseLeaf and rhs is FalseLeaf:
        return FalseLeaf
    else:
        return merge_bdds(lhs, rhs, or_bdds)


@memoize
def add_to(bdd: Node, k: int, nbits: int, carry: bool=False, i: int=0) -> Node:
    """Produce g(n) such that g(n) == f(n + k)"""

    if isinstance(bdd, LeafNode):
        return bdd

    k_bit = bool(k & (1 << i))
    toggle = carry ^ k_bit

    if bdd.var == i:
        # If this bit is set, this position is toggled so we flip
        of, ot = (bdd.false, bdd.true) if not toggle else (bdd.true, bdd.false)
    else:
        of = ot = bdd

    tf = add_to(of, k, nbits, carry and k_bit, i+1)
    tt = add_to(ot, k, nbits, carry or k_bit, i+1)

    if tf == tt:
        return tt

    return Node(i, tf, tt)


def count_bdd_orig(bdd: Node, nbits: int) -> int:
    def gvar(bdd: Node) -> int:
        return nbits if isinstance(bdd, LeafNode) else bdd.var

    @lru_cache(maxsize=None)
    def count(bdd: Node) -> int:
        if isinstance(bdd, LeafNode):
            return int(bdd.val)
        fsols, tsols = count(bdd.false), count(bdd.true)
        # if there are gaps in the variables, we need to scale up by powers of two
        fsols *= 1 << (gvar(bdd.false) - bdd.var - 1)
        tsols *= 1 << (gvar(bdd.true) - bdd.var - 1)
        return fsols + tsols

    return count(bdd) * (1 << gvar(bdd))


# implementing as excercise 31 from Knuth 7.1.4
# I did peek though.
def annot_truth_table(
    bdd: Node,
    nbits: int,
    bot: T,
    top: T,
    xs: Sequence[T],
    nxs: Sequence[T],
    add: Callable[[T, T], T],  # open circ
    mul: Callable[[T, T], T],  # closed circ
) -> T:
    def gvar(bdd: Node) -> int:
        return nbits if isinstance(bdd, LeafNode) else bdd.var

    @memoize
    def build(bdd: Node, i: int) -> T:
        if i < gvar(bdd):
            return mul(add(xs[i], nxs[i]), build(bdd, i+1))
        elif bdd is FalseLeaf:
            return bot
        elif bdd is TrueLeaf:
            return top
        else:
            return add(
                mul(nxs[i], build(bdd.false, i+1)),
                mul(xs[i], build(bdd.true, i+1)),
            )

    return build(bdd, 0)

import operator
def count_bdd(bdd: Node, nbits: int) -> int:
    xs = nxs = (1,) * nbits
    return annot_truth_table(bdd, nbits, 0, 1, xs, nxs, operator.add, operator.mul)


# eval and enum aren't actually used in the solution but I used them
# for testing and also they are cool
def eval_bdd(nobe: Node, bits: int) -> bool:
    if isinstance(nobe, LeafNode):
        return nobe.val

    if bits & (1 << nobe.var):
        return eval_bdd(nobe.true, bits)
    else:
        return eval_bdd(nobe.false, bits)


def enum_bdd(bdd: Node, nbits: int) -> Iterator[int]:
    def gvar(bdd: Node) -> int:
        return nbits if isinstance(bdd, LeafNode) else bdd.var

    def enum(bdd: Node, i: int) -> Iterator[int]:
        if bdd is FalseLeaf:
            return

        if i < gvar(bdd):
            for v in enum(bdd, i + 1):
                yield v
            for v in enum(bdd, i + 1):
                yield v | (1 << i)
        else:
            if isinstance(bdd, LeafNode):
                if bdd.val:
                    yield 0
            else:
                for v in enum(bdd.false, i + 1):
                    yield v
                for v in enum(bdd.true, i + 1):
                    yield v | (1 << i)

    return enum(bdd, 0)


def bdd_nodes(bdd: Node) -> Set[Node]:
    nobes = set()
    def find(node: Node) -> None:
        if node in nobes:
            return
        nobes.add(node)
        if not isinstance(node, LeafNode):
            find(node.true)
            find(node.false)

    find(bdd)
    return nobes


def bdd_size(bdd: Node) -> int:
    return len(bdd_nodes(bdd))



def test():
    bdd = addr_mask_to_bdd((0b100, 0b010), 3)
    # bdd = addr_mask_to_bdd((0b101, 0b0), 3)
    print(bdd)

    print(list(enum_bdd(bdd, 3)))

    nbdd = add_to(bdd, -1, 3)
    print(nbdd)
    print(list(enum_bdd(nbdd, 3)))




###############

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

@dataclass(frozen=True)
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


if __name__ == '__main__':
    test()
    # main(sys.argv)
