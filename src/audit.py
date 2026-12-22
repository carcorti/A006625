"""A006625 audit adapted from A006622 audit14.py (see LICENSE)."""
from itertools import combinations, permutations
import os
import sys
import tempfile
if sys.version_info < (3,10):
    raise SystemExit('Python 3.10+ required')
from pathlib import Path
from functools import cache
from operator import and_, or_
from functools import reduce
J=range(15)
# Multiplicities of row sizes, recursively, largest first.
def profiles(r=12,left=14,total=122):
    if left==0:
        if total==0:yield ()
        return
    if r<7 or not 7*left<=total<=r*left:return
    for m in range(left+1):
        for rest in profiles(r-1,left-m,total-r*m):
            v=(r,)*m+rest
            if len(v)<14 or (sum(v[:8])<=74 and sum(v[:2])<=22):yield v

@cache
def table(k):
    # Smaller list indices put ones further to the left.
    rows=[sum(1<<j for j in c) for c in combinations(J,k)]
    cols=[sum(1<<i for i,x in enumerate(rows) if x>>j&1) for j in J]
    return rows,cols,(1<<len(rows))-1

@cache
def clash(k,p):
    # Union of candidates containing one of the quadruples of p.
    cols=table(k)[1]
    return reduce(or_,(reduce(and_,q) for q in combinations(
        [cols[j] for j in J if p>>j&1],4)),0)

@cache
def lexmask(k,ties):
    _,cols,v=table(k)
    for j in range(14):
        if ties>>j&1:v &= cols[j]|~cols[j+1]
    return v

@cache
def first4(R):
    words=tuple(format(x,'015b')[::-1] for x in R)
    for P in permutations(words):
        if any(s.count('1')!=t.count('1') for s,t in zip(P,words)):continue
        if tuple(map(''.join,zip(*sorted(zip(*P),reverse=True))))>words:return False
    return True


def extension(R):
    """Requires a valid 14 by 15 base, maintained by the DFS."""
    words=[format(x,'015b')[::-1] for x in R]
    saturated=[set(t) for t in combinations(range(14),3)
               if sum(all(words[i][j]=='1' for i in t) for j in J)>=3]
    for s in combinations(range(14),7):
        if not any(t.issubset(s) for t in saturated):
            return [r+str(int(i in s)) for i,r in enumerate(words)]
    return None

def search(w,tick,found):
    runs=[w[i:].count(k) for i,k in enumerate(w)]
    def dfs(R,ties,remain):
        d=len(R)
        tick(d)
        if d==14:
            if sum(w)==122:
                raise RuntimeError(('122 counterexample',R))
            witness=extension(R)
            if witness is not None:
                found(witness)
            return
        k=w[d]
        rows,_,allrows=table(k)
        left=runs[d]
        if remain is None:
            remain=allrows
            for x,y in combinations(R,2):
                remain &= ~clash(k,x&y)
        if remain.bit_count()<left:
            return
        options=remain & lexmask(k,ties)
        while options:
            bit=options&-options
            options-=bit
            # Keep all later indices, including temporary tie failures.
            remain &= -2*bit
            if remain.bit_count()<left-1:
                break
            x=rows[bit.bit_length()-1]
            T=R+(x,)
            if d==3 and not first4(T):
                continue
            nxt=None
            if left>1:
                nxt=remain
                for y in R:
                    nxt &= ~clash(k,x&y)
                if nxt.bit_count()<left-1:
                    continue
            dfs(T,ties&~(x^(x>>1)),nxt)
    dfs((),16383,None)

def verify(rows,weight):
    if (len(rows)!=14 or any(len(x)!=16 or set(x)-set('01') for x in rows)
        or sum(x.count('1') for x in rows)!=weight):
        raise ValueError('invalid dimensions, alphabet or weight')
    if any(sum(t==('1','1','1') for t in zip(*q))>3 for q in combinations(rows,3)):
        raise ValueError('triple violation')
    if any(sum(all(r[i]=='1' for i in q) for r in rows)>2
           for q in combinations(range(16),4)):
        raise ValueError('column violation')

def publish(rows,path):
    """Validate before exposing the final name. Never replace another file."""
    verify(rows,128)
    payload=('\n'.join(rows)+'\n').encode('ascii')
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.w128-',delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
            if tmp.read_bytes()!=payload:
                raise OSError('witness readback mismatch')
            os.link(tmp,path)
        finally:
            tmp.unlink(missing_ok=True)
    directory=os.open(path.parent,os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)

# Shared reporting only. A partial selection never reports global exclusion.
def driver(generate,solve,source,args):
    if sys.platform!='linux':
        raise SystemExit('Linux required for RSS accounting and witness publication')
    import time,hashlib,resource
    start=time.monotonic()
    def report(*a):
        print(*a, time.monotonic()-start,time.process_time(),
              resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    if not args or args[0] not in ('regression','decision'):
        raise SystemExit('usage: script regression|decision [profile ...]')
    total=122 if args[0]=='regression' else 121
    W=list(generate(total))
    jobs={''.join(format(n,'x') for n in w):w for w in W}
    if len(W)!=len(jobs) or len(W)!={121:40,122:28}[total]:
        raise ValueError('profile count')
    keys=args[1:] or sorted(jobs)
    if len(set(keys))!=len(keys):
        raise ValueError('duplicate profile')
    if set(keys)-jobs.keys():
        raise ValueError('unknown profile')
    path=Path('w128.txt')
    if total==121 and os.path.lexists(path):
        raise FileExistsError('inspect existing w128.txt before starting')
    here=Path(__file__).resolve()
    report('START',14,source.name,total,*(hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in (here.with_name('a006625.py'),here)),
           sys.implementation.name,sys.version.split()[0],sys.platform)
    def found(rows):
        try:
            report('CANDIDATE',key,*rows)
        finally:
            publish(rows,path)
        if path.read_bytes()!=('\n'.join(rows)+'\n').encode('ascii'):
            raise OSError('published witness mismatch')
        report('WITNESS',key)
        raise SystemExit(0)
    def tick(depth):
        nonlocal nodes,leaves
        nodes+=1
        leaves+=int(depth==14)
        if nodes%500000==0:
            report('PROGRESS',key,nodes,leaves)
    for i,key in enumerate(keys,1):
        nodes=leaves=0
        report('BEGIN',i,len(keys),key)
        solve(jobs[key],tick,found)
        report('DONE',key,nodes,leaves)
    report('PARTIAL' if len(keys)<len(W) else 'EXHAUSTED',total,len(keys))

if __name__=='__main__':
    driver(lambda n: profiles(total=n),search,Path(__file__),sys.argv[1:])
