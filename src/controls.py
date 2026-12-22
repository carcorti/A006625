"""Self-contained finite checks. No target enumeration."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations as C, combinations_with_replacement as CR, permutations
from pathlib import Path
from unittest.mock import patch
import os
import tempfile
import a006625 as p
import audit as a

if not __debug__:
    raise RuntimeError('controls require assertions')

# Rosero v4, then Corti A006622 w121 and w136 (first row deleted to get W).
ros="""011010110001111
101101111001100
010100101111110
101110000111101
100010110010100
111100111010001
011101001101011
110001011011101
111011100111000
000111110011011
110111100100101
011111010010110
001001101110111""".splitlines()
N="""111111111000000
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
001111100001101""".splitlines()
full="""1111111110000000
1111110001110001
1110001101101100
1101001011011010
1100100110110110
0011011100110110
0010110111011010
0001111011101100
1011000111000111
1010101010101011
1001101100011101
1000011111110001
0110011010011101
0101010110101011
0100111101000111""".splitlines()

W=full[1:]
def common(q):
    return sum(all(x=='1' for x in t) for t in zip(*q))
for rows,n,m,w in [(ros,13,15,114),(N,14,15,121),(full,15,16,136),(W,14,16,127)]:
    assert len(rows)==n and all(len(x)==m and set(x)<=set('01') for x in rows)
    assert sum(x.count('1') for x in rows)==w
    assert max(map(common,C(rows,3)))<=3
assert not any(all(common(q)<=2 for q in C(s,3)) for s in C(N,7))
for total,expected,relaxed in [(121,(3,13,17,7),62),(122,(3,10,11,4),50)]:
    wide=[v[::-1] for v in CR(range(7,13),14)
          if sum(v)==total and sum(v[-2:])<=22 and sum(v[-8:])<=75]
    narrow=sorted(v for v in wide if sum(v[:8])<=74)
    assert len(wide)==relaxed
    assert tuple(sum(v[0]==k for v in narrow) for k in range(9,13))==expected
    assert narrow==sorted(p.profiles(total))==sorted(a.profiles(total=total))
print('witnesses and profiles passed')
V=range(5)
E=list(C(V,2))
cy={frozenset(tuple(sorted(e)) for e in zip(p,p[1:]+p[:1])) for p in permutations(V)}
A=[{e for e in E if i not in e} for i in V]
h=Counter()
for O in C(cy,4):
 if any(sum(e in c for c in O)!=2 for e in E):continue
 R=A+list(cy.difference(O))
 def good(k,t):
  return sum(all(sum(e in r and f in r for r in s)<=2 for e,f in C(E,2)) if t else all(sum(e in r for r in s)<=2 for e in E) for s in C(R,k))
 h[good(5,0),good(5,1),good(6,1)]+=1
print(len(cy),h)
assert len(cy)==12 and h=={(0,5,0):15}
assert 4*15+5==65<9*6+4*3==66
a.verify(W,127)
for rows in [W[:-1],W+W[:1],[W[0][:-1]]+W[1:],['x'+W[0][1:]]+W[1:],['1'*16]*14]:
    try:a.verify(rows,127)
    except ValueError:pass
    else:raise AssertionError()
try:a.verify(['1'*16]*14,224)
except ValueError as e:assert str(e)=='triple violation'
else:raise AssertionError()
for f,step in [(p.extend,1),(a.extension,-1)]:
    assert f([int(x[::step],2) for x in N]) is None
    tests=0
    for j,col in enumerate(zip(*W)):
        if col.count('1')!=7:continue
        R=[x[:j]+x[j+1:] for x in W]
        X=f([int(x[::step],2) for x in R])
        assert [x[:-1] for x in X]==R
        a.verify(X,127)
        tests+=1
    assert tests==4
print('four positive deletions and one negative base per method')
for k in range(7,13):
    rows=p.parts(k)
    for mask in [0,1,7,15,127,255,511,1023,2047,4095,0x5555,0x7fff]:
        for cap in range(-1,9):
            assert p.bad(k,mask,cap)==sum(1<<i for i,x in enumerate(rows) if (x&mask).bit_count()>cap)
    for split in [0,1,0x1555,0x3fff]:
        expected=sum(1<<i for i,x in enumerate(rows) if all((split>>j)&1 or (x>>j)&3!=1 for j in range(14)))
        assert expected==p.ordered(k,split)
print('threshold and tie masks passed')
def flip(x):
    return int(format(x,'015b')[::-1],2)

for k in range(7,13):
    rows=a.table(k)[0]
    for mask in [0,7,15,127,0x5555,0x7fff]:
        assert a.clash(k,mask)==sum(1<<i for i,x in enumerate(rows)
                                    if (x&mask).bit_count()>3)
    for t in [0,1,0x1555,0x3fff]:
        assert a.lexmask(k,t)==sum(1<<i for i,x in enumerate(rows)
            if all(not (t>>j&1) or (x>>j)&3!=2 for j in range(14)))
    assert a.lexmask(k,16383).bit_count()==p.ordered(k,0).bit_count()==1
for off in range(24):
    prefix=tuple(p.parts(9)[-1-off-j*71] for j in range(4))
    for R in [prefix,tuple(int(x,2) for x in N[:4])]:
        assert p.canonical(R)==a.first4(tuple(map(flip,R)))
print('audit masks and prefix agreement passed')

# Exercise the real driver in isolation, using no DFS. Weight 127 is
# accepted ONLY in the patched test below, with the original verifier.
real_verify=a.verify
def fixture_check(rows,weight):
    assert weight==128 and rows==W
    real_verify(rows,127)

def exercise(args,rows,expected,source):
    out=StringIO()
    try:
        with redirect_stdout(out):
            a.driver(p.profiles,lambda w,t,f:f(rows),source,args)
    except BaseException as e:
        if not isinstance(e,expected):
            raise AssertionError(f'expected {expected.__name__}, got {e!r}') from e
        if isinstance(e,SystemExit):
            assert e.code==0
    else:
        raise AssertionError('missing stop')
    return [s.split()[0] for s in out.getvalue().splitlines()]

cwd=Path.cwd()
source=Path(p.__file__).resolve()
with tempfile.TemporaryDirectory() as work:
    os.chdir(work)
    try:
        dest=Path('w128.txt')
        args=['decision','99999999988888']
        before=['START','BEGIN','CANDIDATE']
        assert exercise(args,W,ValueError,source)==before
        assert not dest.exists()
        assert exercise(args+args[1:],W,ValueError,source)==[]
        assert exercise(['decision','bad'],W,ValueError,source)==[]
        with patch.object(a,'verify',fixture_check):
            with patch.object(os,'fsync',side_effect=OSError('injected')):
                assert exercise(args,W,OSError,source)==before
                assert not list(Path('.').iterdir())
            real_link=os.link
            def collide(tmp,path):
                dest.write_text('other writer')
                real_link(tmp,path)
            with patch.object(os,'link',side_effect=collide):
                assert exercise(args,W,FileExistsError,source)==before
                assert dest.read_text()=='other writer'
            dest.unlink()
            assert exercise(args,W,SystemExit,source)==before+['WITNESS']
            assert dest.read_text().splitlines()==W
            assert exercise(args,W,FileExistsError,source)==[]
            assert dest.read_text().splitlines()==W
    finally:
        os.chdir(cwd)
print('driver and publication controls passed with a weight-127 stand-in')
