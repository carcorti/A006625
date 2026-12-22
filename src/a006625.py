"""A006625 decision. Adapted from A006622 core14.py (see LICENSE)."""
from functools import lru_cache
from itertools import combinations as C
from pathlib import Path
import sys
if sys.version_info < (3,10):
    raise SystemExit('Python 3.10+ required')
b=int.bit_count
@lru_cache(None)
def parts(k):return sorted(sum(1<<j for j in c) for c in C(range(15),k))
@lru_cache(None)
def allmask(k):return (1<<len(parts(k)))-1
@lru_cache(None)
def forbidden(k):
    return [sum(1<<i for i,x in enumerate(parts(k)) if (x>>j)&3==1) for j in range(14)]
@lru_cache(None)
def ordered(k,split):
    v=allmask(k)
    for i,f in enumerate(forbidden(k)):
        if not (split>>i)&1:v&=~f
    return v
@lru_cache(None)
def bad(k,p,m):
    if b(p)<=m:return 0
    if m<0:return allmask(k)
    j=p&-p
    return bad(k,p-j,m) | (col(k,j)&bad(k,p-j,m-1))
@lru_cache(None)
def col(k,j):
    return sum(1<<i for i,x in enumerate(parts(k)) if x&j)
def add(L,k,R,x,t):
    L &= ~bad(k,x,t)
    for y in R:
        if not L:break
        L &= ~bad(k,x&y,3)
    return L

# For any permutation of equal-weight rows compare the maximum
# column-sorted tuple with the given one. Split only tied column classes.
def canonical(R):
    """Compare a prefix of distinct rows, guaranteed by strict run order."""
    def follow(i,rem,groups):
        if i==len(R):return True
        goal=R[i]
        for x in rem:
            if b(x)!=b(goal):continue
            val=0
            for g in groups:
                val=(val<<b(g))+(1<<b(g))-(1<<(b(g)-b(x&g)))
            if val>goal:return False
            if val==goal:
                sub=[h for g in groups for h in (g&x,g&~x) if h]
                if not follow(i+1,rem-{x},sub):return False
        return True
    return follow(0,set(R),[32767])

def mask(k,R,t=7):
    v=allmask(k)
    for i,x in enumerate(R):
        v=add(v,k,R[:i],x,t)
        if not v:break
    return v

# Each bit denotes one possible support of the added column.
indices = range(14)
supports = tuple(C(indices, 7))
through = [sum(1 << j for j,s in enumerate(supports) if i in s) for i in indices]
triples = [(i,j,k,through[i]&through[j]&through[k]) for i,j,k in C(indices,3)]

def extend(R):
    """Requires a valid 14 by 15 base. Only saturated triples matter."""
    possible = (1 << len(supports))-1
    for i,j,k,ban in triples:
        if b(R[i]&R[j]&R[k]) == 3:
            possible &= ~ban
            if not possible:
                return None
    S = supports[possible.bit_length()-1]
    return [format(x,'015b')+str(int(i in S)) for i,x in enumerate(R)]

def profiles(total):
    from itertools import combinations_with_replacement
    for v in combinations_with_replacement(range(7,13),14):
        if sum(v)==total and sum(v[-8:])<=74 and sum(v[-2:])<=22:
            yield v[::-1]

def search(w, tick, found):
    regression = sum(w)==122
    def visit(R,L,s):
        d=len(R)
        tick(d)
        if d==14:
            if regression:
                raise RuntimeError(('122 counterexample', R))
            witness=extend(R)
            if witness is not None:
                found(witness)
            return
        k=w[d]
        need=w[d:].count(k)
        # M is temporary. Later rows must inherit L, even when tied now.
        M=L&ordered(k,s)
        while M:
            i=M.bit_length()-1
            if i+1<need:
                break
            M^=1<<i
            x=parts(k)[i]
            T=R+(x,)
            if 3<=d+1<=4 and not canonical(T):
                continue
            if need>1:
                # W >= 121. Kay A.5 gives 24+36+60 < W for t >= 8,
                # and 18+36+65 < W for t >= 7 between two rows <= 9.
                cap=7 if k>=10 else 6
                if k==9 and w[0]==9 and d:
                    cap=b(T[0]&T[1])
                U=add(L&((1<<i)-1),k,R,x,cap)
                if b(U)<need-1:
                    continue
            elif d+1<14:
                h=w[d+1]
                U=mask(h,T)
                if b(U)<w.count(h):
                    continue
            else:
                U=0
            visit(T,U,s|((x^(x>>1))&16383))
    visit((),allmask(w[0]),0)

if __name__=='__main__':
    from audit import driver
    driver(profiles,search,Path(__file__),sys.argv[1:])
