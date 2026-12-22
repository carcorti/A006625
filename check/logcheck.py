"""Read-only cross-check of both decisions and both regression transcripts."""
from itertools import combinations_with_replacement
from hashlib import sha256
from pathlib import Path
if not __debug__: raise RuntimeError('Assertions required')
files=['a006625.py','audit.py']
hashes=[sha256((Path('src')/s).read_bytes()).hexdigest() for s in files]
for T,expected in [(121,[3185945,4650976]),(122,[2187260,3103269])]:
    P=sorted(''.join(format(i,'x') for i in p[::-1]) for p in combinations_with_replacement(range(7,13),14)
             if sum(p)==T and sum(p[-8:])<=74 and sum(p[-2:])<=22)
    assert len(P)==(40 if T==121 else 28)
    raw=''.join(p.read_text() for p in sorted(Path('runs/o14').glob('*.log'))) if T==121 else Path('outputs/reg2.log').read_text()
    events=iter([l.split()[:-3] for l in raw.splitlines()])
    for name,total in zip(files,expected):
        assert next(events)==['START','14',name,str(T),*hashes,'cpython','3.12.3','linux']
        calls=leaves=0
        for i,k in enumerate(P,1):
            assert next(events)==['BEGIN',str(i),str(len(P)),k]
            n=l=0
            while True:
                event,key,x,y=next(events)
                assert key==k and n<=int(x)<=n+500000 and l<=int(y)<=int(x)
                if event=='DONE':break
                assert event=='PROGRESS' and int(x)==n+500000
                n,l=int(x),int(y)
            assert int(y)==170*(T==121 and k=='99999999988888')
            calls+=int(x);leaves+=int(y)
        assert next(events)==['EXHAUSTED',str(T),str(len(P))]
        assert calls==total
        print('PASS',name,T,len(P),calls,leaves)
    assert not list(events)
