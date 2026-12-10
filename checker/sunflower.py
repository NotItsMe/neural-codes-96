"""Sunflower lower bounds on the embedding dimension (open convex case).

Jeffs, "Sunflowers of convex open sets" (arXiv:1810.03741), Corollary 2.1: if U_1, ..., U_n
are convex open sets in R^d forming a sunflower (every pairwise intersection U_i ∩ U_j is the
same nonempty set, the center), n >= d + 1, and p_i ∈ U_i, then conv{p_1, ..., p_n} meets
the center.

This script looks for petals of the form U_σ (σ a set of neurons) and one more set U_ρ such
that, read off the codewords alone:
  * the center U_S, S = σ_1 ∪ ... ∪ σ_n, is nonempty (some codeword contains S);
  * every codeword containing σ_i ∪ σ_j (i != j) contains S, so U_σi ∩ U_σj = U_S;
  * each petal has a point inside U_ρ (some codeword contains σ_i ∪ ρ);
  * U_ρ misses the center (no codeword contains ρ ∪ S).
Then conv of those points lies in the convex set U_ρ and misses the center, so by Jeffs'
corollary no open convex realization exists in dimension n - 1 or lower.

Usage:  python3 checker/sunflower.py            # summary over all 96 codes
        python3 checker/sunflower.py C5-086     # one code
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def mask(word):
    m = 0
    for ch in word:
        m |= 1 << int(ch)
    return m


def show(m):
    return ''.join(str(i) for i in range(1, 8) if m >> i & 1) or '∅'


def contains(C, s):
    return any(s & w == s for w in C)


def find(C, n):
    """Return (petals, rho) for an n-petal sunflower obstruction, or None."""
    subs = [s for s in range(2, 128, 2) if contains(C, s)]
    for petals in itertools.combinations(subs, n):
        S = 0
        for s in petals:
            S |= s
        if not contains(C, S):
            continue
        if any(contains([w for w in C if S & w != S], a | b)
               for a, b in itertools.combinations(petals, 2)):
            continue
        for rho in range(2, 128, 2):
            if contains(C, rho | S):
                continue
            if all(contains(C, s | rho) for s in petals):
                return petals, rho
    return None


def main():
    codes = json.load(open(os.path.join(HERE, '..', 'data', 'codes.json')))['codes']
    if len(sys.argv) > 1:
        codes = [c for c in codes if c['id'] in sys.argv[1:]]
    for c in codes:
        C = [mask(w) for w in c['codewords']]
        best = None
        for n in (4, 3):
            hit = find(C, n)
            if hit:
                best = (n, hit)
                break
        if best:
            n, (petals, rho) = best
            print(f"{c['id']}: no open convex realization in dimension <= {n - 1}. "
                  f"Petals {', '.join('U' + show(s) for s in petals)}; "
                  f"points inside U{show(rho)}. [{c['status']}]")
        elif len(sys.argv) > 1:
            print(f"{c['id']}: no sunflower obstruction of this form. [{c['status']}]")


if __name__ == '__main__':
    main()
