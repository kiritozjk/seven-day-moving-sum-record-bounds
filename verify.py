"""Sharp bounds on a terminal three-term record with a specified wet-day count.

Run with Python >= 3.10. No external packages. All geometric operations are integer
operations. Nonidentical comparisons tie with probability zero under atomless
wet amounts. Comparisons tied for all wet amounts are discarded as strict wins.
This research note certifies the seven-day case only.
"""

import argparse
from fractions import Fraction
from itertools import permutations
from math import comb, factorial, gcd


def comparison(terminal, earlier, dim):
    """Coefficients of terminal minus earlier in the positive level gaps."""
    return tuple(sum(j > i for j in terminal) - sum(j > i for j in earlier)
                 for i in range(dim))


def comparison_rules(orders, dim):
    """Initial candidates and the permutations ruled out by each sign choice."""
    candidates = []
    normals = set()
    for order in orders:
        tests = set()
        for start in range(len(order) - 3):
            normal = comparison(order[-3:], order[start:start+3], dim)
            if max(normal) <= 0:
                break
            if min(normal) >= 0:
                continue
            orientation = next(x for x in normal if x) > 0
            if not orientation:
                normal = tuple(-x for x in normal)
            tests.add((normal, orientation))
        else:
            candidates.append(tests)
            normals.update(normal for normal, _ in tests)

    normal_list = sorted(normals)
    forbidden = {normal: [0, 0] for normal in normal_list}
    for i, tests in enumerate(candidates):
        for normal, positive_required in tests:
            forbidden[normal][not positive_required] |= 1 << i
    rules = [(normal, *forbidden[normal]) for normal in normal_list]
    # Early splits with many contradictions speed pruning; this order has no
    # effect on the set of cases inspected.
    rules.sort(key=lambda r: -min(r[1].bit_count(), r[2].bit_count()))
    return (1 << len(candidates)) - 1, rules


def split_rays(rays, values, plane_bit, dim):
    """Extreme rays of each sign half of a full-dimensional pointed cone.

    A ray stores all active bounding hyperplanes. Two distinct extreme rays
    are adjacent if and only if no third extreme ray belongs to every facet
    common to them. All facets are among the processed inequalities. In a
    genuine cut, new extreme rays lie on crossed two-dimensional faces.
    """
    neg, pos, shared = [], [], []
    for ray, value in zip(rays, values):
        if value < 0:
            neg.append((ray, value))
        elif value > 0:
            pos.append((ray, value))
        else:
            shared.append((ray[0], ray[1] | plane_bit))
    for (a, ma), va in neg:
        for (b, mb), vb in pos:
            common = ma & mb
            if common.bit_count() < dim-2:
                continue
            if any((mc & common) == common for c, mc in rays if c != a and c != b):
                continue
            new = tuple(vb*x - va*y for x, y in zip(a, b))
            scale = gcd(*new)
            shared.append((tuple(x//scale for x in new), common | plane_bit))
    assert shared
    return ([ray for ray, _ in neg] + shared, [ray for ray, _ in pos] + shared)


def certify(initial, rules, dim, target, upper):
    rays = [(tuple(int(i == j) for j in range(dim)), ((1 << dim)-1) ^ (1 << i))
            for i in range(dim)]
    unresolved = [0] * (len(rules) + 1)
    for i in reversed(range(len(rules))):
        _, forbid_neg, forbid_pos = rules[i]
        unresolved[i] = unresolved[i + 1] | forbid_neg | forbid_pos
    leaves = splits = 0

    def examine(current, active, start):
        nonlocal leaves, splits
        for i in range(start, len(rules)+1):
            if upper:
                certified = active.bit_count() <= target
            else:
                certified = (active & ~unresolved[i]).bit_count() >= target
            if certified:
                leaves += 1
                return
            if i == len(rules):
                raise AssertionError(f"Counterexample chamber of size {active.bit_count()}")
            normal, forbid_neg, forbid_pos = rules[i]
            values = [sum(x*y for x, y in zip(normal, ray)) for ray, _ in current]
            if min(values) >= 0:
                active &= ~forbid_pos
            elif max(values) <= 0:
                active &= ~forbid_neg
            else:
                splits += 1
                sides = split_rays(current, values, 1 << (dim+i), dim)
                examine(sides[0], active & ~forbid_neg, i+1)
                examine(sides[1], active & ~forbid_pos, i+1)
                return

    examine(rays, initial, 0)
    assert leaves == splits+1
    return splits, leaves


def count_wins(orders, values):
    count = 0
    for order in orders:
        sample = [values[r] for r in order]
        totals = [sum(sample[i:i+3]) for i in range(len(sample)-2)]
        count += totals[-1] > max(totals[:-1])
    return count


def verify_row(n, wet, upper_only=False):
    # Seven different wet levels can be translated to start at zero.
    # If a dry day is present, its value is already fixed at zero.
    dim = min(wet, n-1)
    ranks = [0] * (n-dim) + list(range(1, dim+1))
    orders = sorted(set(permutations(ranks)))
    total = len(orders)
    assert total == factorial(n) // factorial(n-dim)
    if not dim:
        return 0, 0, total
    initial, rules = comparison_rules(orders, dim)
    # For equal wet counts the smallest differing rank determines the low
    # witness. A sufficiently high common wet level prioritizes wet counts.
    low_values = [0] + [4**(dim+2) - 4**(dim-i) for i in range(1, dim+1)]
    high_values = [0] + [4**i for i in range(1, dim+1)]
    low = count_wins(orders, low_values)
    high = count_wins(orders, high_values)
    high_tree = certify(initial, rules, dim, high, upper=True)
    low_tree = None if upper_only else certify(initial, rules, dim, low, upper=False)
    print(f"n={n} wet={wet} planes={len(rules)} orders={total} "
          f"low={low} high={high} lower_tree={low_tree} upper_tree={high_tree}")
    return low, high, total


def verify():
    expected = [(0, 0, 1), (1, 1, 7), (8, 8, 42), (47, 47, 210),
                (201, 207, 840), (624, 657, 2520), (1215, 1350, 5040)]
    rows = [verify_row(7, wet) for wet in range(7)]
    assert rows == expected
    # For seven wet days, translating the smallest value to zero yields
    # exactly the same comparison problem as the seven distinct levels above.
    rows.append(rows[-1])
    half_dry = [sum(Fraction(comb(7, k)*row[side], 128*row[2])
                    for k, row in enumerate(rows)) for side in (0, 1)]
    print(f"Seven wet days: {Fraction(rows[-1][0], 5040)} to "
          f"{Fraction(rows[-1][1], 5040)}. Half dry: {half_dry[0]} to {half_dry[1]}.")


def lp_small():
    """Numerical cross-check of full-dimensional strict-sign chambers, k<=5."""
    import numpy as np
    from scipy.optimize import linprog
    for wet in range(1,6):
        dim=wet
        orders=sorted(set(permutations([0]*(7-dim)+list(range(1,dim+1)))))
        active,rules=comparison_rules(orders,dim)
        minwin=100000; maxwin=-1; leaves=0; calls=0
        def rec(i,active,rows):
            nonlocal minwin,maxwin,leaves,calls
            if i==len(rules):
                leaves+=1; val=active.bit_count()
                minwin=min(minwin,val);maxwin=max(maxwin,val);return
            normal,fn,fp=rules[i]
            for sign,forbid in [(-1,fn),(1,fp)]:
                rr=rows+[[-sign*x for x in normal]]
                calls+=1
                result=linprog(np.zeros(dim),A_ub=rr,b_ub=-np.ones(len(rr)),bounds=[(1,None)]*dim,method="highs")
                if result.status==0:rec(i+1,active&~forbid,rr)
                else:assert result.status==2,result.message
        rec(0,active,[])
        expected=[(1,1),(8,8),(47,47),(201,207),(624,657)][wet-1]
        assert (minwin,maxwin)==expected
        print('LP',wet,minwin,maxwin,leaves,calls)
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lp-small", action="store_true", help="also run numerical LP corroboration for k<=5 (requires SciPy)")
    args=parser.parse_args()
    verify()
    if args.lp_small:lp_small()
