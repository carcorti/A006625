"""Read-only validation of Carlo Corti's A006625(14) receipt, independent of session.py."""
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from collections import Counter
import math
if not __debug__:
    raise RuntimeError('Assertions required')
root=Path(__file__).resolve().parents[1]
run=root/'runs/o14'
def digest(path):
    return sha256(path.read_bytes()).hexdigest()
files=['1-primary.log','2-audit.log']
assert {p.name for p in run.iterdir()}==set(files+['SHA256'])
assert digest(run/'SHA256')=='c42a9ef4adbc8f0887eb1ae8bb9362484b06a9ac38f59aa1bf41b7d8053ccd9e'
assert (run/'SHA256').read_bytes()==''.join(f'{digest(run/f)}  {f}\n' for f in files).encode()
# Partition 121 - 14*7 into at most fourteen parts each at most five.
def split(left,parts=()):
    if not left:
        yield tuple(x+7 for x in parts)+(7,)*(14-len(parts))
    elif len(parts)<14:
        for i in range(1,min(left,parts[-1] if parts else 5)+1):
            yield from split(left-i,parts+(i,))
profiles=[w for w in split(23) if sum(w[:2])<=22 and sum(w[:8])<=74]
assert Counter(w[0] for w in profiles)=={9:3,10:13,11:17,12:7}
keys=sorted(''.join('%x'%n for n in w) for w in profiles)
assert len(set(keys))==40
sources=['a006625.py','audit.py']
hashes=[digest(root/'src'/s) for s in sources]
for f,s in zip(files,sources):
    raw=(run/f).read_bytes()
    assert raw.endswith(b'\n')
    events=[]
    prev=[0]*3
    for line in raw.decode('ascii').splitlines():
        *e,t,c,m=line.split()
        curr=[float(t),float(c),int(m)]
        assert all(math.isfinite(x) and x>=y for x,y in zip(curr,prev))
        events.append(e)
        prev=curr
    it=iter(events)
    assert next(it)==['START','14',s,'121',*hashes,'cpython','3.12.3','linux']
    counts={}
    for i,k in enumerate(keys,1):
        assert next(it)==['BEGIN',str(i),'40',k]
        n=l=0
        while True:
            kind,key,nodes,leaves=next(it)
            a,b=int(nodes),int(leaves)
            assert key==k and l<=b<=a and a>=max(n,1)
            if kind=='DONE':
                assert a<n+500000
                counts[k]=(a,b)
                break
            assert kind=='PROGRESS' and a==n+500000
            n,l=a,b
    assert next(it)==['EXHAUSTED','121','40'] and not list(it)
    assert {k:b for k,(a,b) in counts.items() if b}=={'99999999988888':170}
    print(s,len(counts),sum(a for a,b in counts.values()),sum(b for a,b in counts.values()),prev)
rows=(root/'outputs/w127.txt').read_text('ascii').splitlines()
assert len(rows)==14 and all(len(r)==16 and set(r)<=set('01') for r in rows)
assert sum(r.count('1') for r in rows)==127
def histogram(words,n):
    return Counter(sum(all(c=='1' for c in col) for col in zip(*ss)) for ss in combinations(words,n))
h=histogram(rows,3)
g=histogram(list(zip(*rows)),4)
assert h=={1:28,2:140,3:196} and sum(g.values())==1820 and max(g)<=2
print('w127',h,g)
print('PASS receipt, coverage and lower witness. No DFS replay.')
