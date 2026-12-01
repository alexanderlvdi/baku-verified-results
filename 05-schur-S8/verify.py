#!/usr/bin/env python3
"""Standalone verification of S(8) >= 5382 and S(6) >= 538.

Convention: S(k) is the largest N such that [1,N] admits a k-colouring with
no monochromatic solution of x + y = z (x = y allowed).  A colouring of
[1,N] with k sum-free classes therefore proves S(k) >= N.

Claim: S8_5382_partition.txt is an 8-colouring of [1,5382] with no
monochromatic x + y = z, so S(8) >= 5382.  Prior live record: S(8) >= 5372
(arXiv:2610.31362, Cor. 2).

Supporting object: schur6-538.word is a 6-colouring of [1,538] with no
monochromatic x + y = z, so S(6) >= 538 (McKenna).  The 5382 partition is
the width-10 shifted template of arXiv:2607.15034 Table II applied to that
word; verify.py recomputes the template and compares it byte-for-byte.

Checks (stdlib only, relative paths only):
  * partition length 5382, digits 1..8, all eight colours used;
  * every colour class is sum-free (bitset check, x = y included);
  * 538 word length 538, digits 1..6, all six colours used, sum-free;
  * the width-10 template applied to the 538 word reproduces the partition;
  * negative control: the all-1 colouring of [1,538] is NOT sum-free.

usage: python3 verify.py   (exit 0 iff every check passes)
"""

import os
import sys

sys.dont_write_bytecode = True  # keep this folder free of __pycache__

HERE = os.path.dirname(os.path.abspath(__file__))
N8 = 5382
N6 = 538

# Bengone et al., arXiv:2607.15034, Table II.  Row L equals row M, so row M
# serves both.
ROW_F = ["B", "A", "P0", "P0", "B", "A", "A", "B", "P0", "P0"]
ROW_M = ["P-1", "B", "P0", "P0", "B", "A", "A", "B", "P0", "P0"]


def load(path):
    s = open(path).read().strip()
    return s


def masks_of(seq):
    masks = {}
    for i, ch in enumerate(seq, 1):
        masks[ch] = masks.get(ch, 0) | (1 << i)
    return masks


def sumfree(seq):
    """True iff no colour class contains x, y, x+y with x+y <= len(seq)."""
    masks = masks_of(seq)
    for col, M in masks.items():
        bits = M
        while bits:
            b = bits & -bits
            x = b.bit_length() - 1
            if (M << x) & M:
                return False, (col, x)
            bits ^= b
    return True, None


def shifted_template(g):
    """Width-10 template: colouring of 1..10p+2 from a colouring g of 1..p.

    g is a list with g[0] unused and g[1..p] the colours.
    """
    p = len(g) - 1
    a = max(g[1:]) + 1
    b = a + 1
    named = {"A": a, "B": b}
    c = [0]
    for row in range(1, p + 1):
        for lab in ROW_F if row == 1 else ROW_M:
            if lab == "P0":
                c.append(g[row])
            elif lab == "P-1":
                c.append(g[row - 1])
            else:
                c.append(named[lab])
    c += [a, b]
    return c


def main():
    ok = True

    part = load(os.path.join(HERE, "S8_5382_partition.txt"))
    if len(part) != N8:
        print("FAIL partition length %d != %d" % (len(part), N8))
        return 1
    if any(ch not in "12345678" for ch in part):
        print("FAIL partition contains a digit outside 1..8")
        return 1
    part_colours = sorted(set(part))
    if part_colours != list("12345678"):
        print("FAIL partition colours %s != 1..8" % part_colours)
        return 1
    sf8, bad8 = sumfree(part)
    if not sf8:
        print("FAIL partition has monochromatic x+y=z at colour/x = %s" % (bad8,))
        ok = False
    counts = {c: part.count(c) for c in part_colours}
    print("=== Schur S(8) >= 5382 and S(6) >= 538 ===")
    print(
        "S8_5382_partition.txt: length=%d colours=%s classes=%s"
        % (len(part), part_colours, counts)
    )
    print("  no monochromatic x+y=z: %s" % sf8)

    word = load(os.path.join(HERE, "schur6-538.word"))
    if len(word) != N6:
        print("FAIL word length %d != %d" % (len(word), N6))
        return 1
    if any(ch not in "123456" for ch in word):
        print("FAIL word contains a digit outside 1..6")
        return 1
    word_colours = sorted(set(word))
    if word_colours != list("123456"):
        print("FAIL word colours %s != 1..6" % word_colours)
        return 1
    sf6, bad6 = sumfree(word)
    if not sf6:
        print("FAIL word has monochromatic x+y=z at colour/x = %s" % (bad6,))
        ok = False
    print("schur6-538.word: length=%d colours=%s" % (len(word), word_colours))
    print("  no monochromatic x+y=z: %s" % sf6)

    g = [0] + [int(ch) for ch in word]
    c = shifted_template(g)
    rebuilt = "".join(str(c[i]) for i in range(1, len(c)))
    same = rebuilt == part
    print("partition reproduced from the 538 word by the width-10 template: %s" % same)
    if not same:
        ok = False

    neg, _ = sumfree("1" * N6)
    print("negative control all-1 on [1,%d]: sum-free=%s (must be False)" % (N6, neg))
    if neg:
        ok = False

    if ok:
        print(
            "VERIFY PASS: S(8) >= 5382 (8-colouring of [1,5382]) and "
            "S(6) >= 538 (6-colouring of [1,538])"
        )
    else:
        print("VERIFY FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
