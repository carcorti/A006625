"""Finite orbit calculation for A006625. Python 3.10+ standard library."""
from itertools import permutations, groupby, product, combinations

def images(M):
    def top(P):
        return tuple(zip(*sorted(zip(*P), reverse=True)))
    out = set()
    for P in permutations(M[:9], 4):
        C = top(P)
        if any(top(Q) > C for Q in permutations(P)):
            continue
        def key(j):
            return tuple(r[j] for r in P)
        order = sorted(range(15), key=key, reverse=True)
        groups = [tuple(g) for _, g in groupby(order, key)]
        for blocks in product(*(permutations(g) for g in groups)):
            idx = sum(blocks, ())
            def row(r):
                return ''.join(r[j] for j in idx)
            B = tuple(sorted(map(row, M[:9]), reverse=True))
            if B[:4] != tuple(map(row, P)):
                continue
            R = B + tuple(sorted(map(row, M[9:]), reverse=True))
            if tuple(zip(*R)) == tuple(sorted(zip(*R), reverse=True)):
                out.add(R)
    return out

M = """
111111111000000
111110000111100
111001100110011
111000011001111
100111010101011
100110101010111
010101110011110
010011011110101
001100111111001
101011001011010
101010110100110
011101001100110
010010101101011
001111100001101
""".split()

def check():
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert len(M)==14 and all(len(r)==15 and set(r)<=set('01') for r in M)
    assert [r.count('1') for r in M]==[9]*9+[8]*5
    def common(t):
        return sum(all(M[i][j]=='1' for i in t) for j in range(15))
    heights = {t:common(t) for t in combinations(range(14),3)}
    assert [list(heights.values()).count(i) for i in range(4)]==[1,24,159,180]
    for k in (6,7):
        good=[s for s in combinations(range(14),k)
              if all(heights[t]<3 for t in combinations(s,3))]
        print(k,good)
        assert len(good)==(3 if k==6 else 0)
    words=images(M)
    assert len(words)==170
    print('PASS 170 distinct images')

if __name__=='__main__':
    check()
