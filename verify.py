"""Bounded package checks. No full searches, Lean build or TeX compilation."""
import ast
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise SystemExit("FAIL " + message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inventory():
    manifest = ROOT / 'SHA256.txt'
    require(manifest.is_file() and not manifest.is_symlink(), 'manifest')
    expected = {}
    for line in manifest.read_text('ascii').splitlines():
        match = re.fullmatch(r'([a-f0-9]{64})  (.+)', line)
        require(match and match[2] not in expected, 'invalid manifest entry')
        expected[match[2]] = match[1]
    require(bool(expected), 'empty manifest')
    actual = {}
    def scan(folder):
        for p in folder.iterdir():
            key = p.relative_to(ROOT).as_posix()
            require(not p.is_symlink(), 'symbolic link ' + key)
            if p == manifest or (key == '.git' and p.is_dir()):
                continue
            if p.is_dir():
                require(any(k.startswith(key + '/') for k in expected), 'extra directory ' + key)
                scan(p)
            else:
                require(p.is_file(), 'special file ' + key)
                actual[key] = digest(p)
    scan(ROOT)
    require(expected.keys() == actual.keys(),
            'inventory difference ' + str(sorted(expected.keys() ^ actual.keys())))
    for key in expected:
        require(expected[key] == actual[key], 'changed file ' + key)
    print('PASS inventory and SHA-256', len(actual), 'entries', flush=True)


def data():
    # Historical OEIS data, then the two maximum avoiding weights plus one.
    values = [14, 21, 28, 36, 45, 55, 67, 79, 90, 103, 114 + 1, 127 + 1]
    table = ''.join(f'{n} {v}\n' for n, v in enumerate(values, 3)) + '\n'
    require((ROOT/'data/b006625.txt').read_bytes() == table.encode(), 'b-file')
    raw = (ROOT/'data/a006625.txt').read_bytes()
    require(raw.endswith(b'\n\n') and not raw.endswith(b'\n\n\n') and b'\r' not in raw,
            'a-file newline')
    blocks = raw.decode('ascii').rstrip('\n').split('\n\n')
    require(len(blocks) == 3 and all(s.startswith('#') for s in blocks[0].splitlines()),
            'a-file structure')
    controls = (ROOT/'src/controls.py').read_text('utf-8')
    witnesses = []
    for n, block in enumerate(blocks[1:], 13):
        v = values[n-3]
        header, *rows = block.splitlines()
        require(header == f'{n} {v} {v-1}', 'header')
        require(len(rows) == n and all(len(r) == n+2 and set(r) <= set('01') for r in rows),
                'binary dimensions')
        require(sum(r.count('1') for r in rows) == v-1, 'witness weight')
        require('\n'.join(rows) in controls, 'control fixture')
        masks = [int(r, 2) for r in rows]
        require(max((a & b & c).bit_count() for a,b,c in combinations(masks,3)) <= 3,
                'forbidden rectangle')
        witnesses.append(rows)
    print('PASS A006625(3..14), witnesses 114 and 127', flush=True)
    return witnesses[-1]


def matrices(w):
    tex = (ROOT/'paper/A006625_v3.tex').read_text('utf-8')
    rows = re.findall(r'^(\d+) & \\texttt\{([01]{16})\} & \\texttt\{([01]{15})\}', tex, re.M)
    require([int(i) for i,_,_ in rows] == list(range(14)) and
            [x for _,x,_ in rows] == w, 'printed witness')
    base = [x for _,_,x in rows]
    require('\n'.join(base) in (ROOT/'check/orbit.py').read_text('utf-8'), 'orbit input')
    lean = (ROOT/'formal/Extremal.lean').read_text('utf-8')
    for name, words in [('witness',w), ('base',base)]:
        supports = ast.literal_eval(lean.split('def '+name+' : Rows := ')[1].split('theorem')[0])
        require(supports == [[j for j,t in enumerate(x) if t=='1'] for x in words], name)
    def vector(symbol, size):
        line, = [x for x in tex.splitlines() if x.startswith(symbol) and '&=(' in x]
        p = list(map(int, line.split('&=(')[1].split(')')[0].split(',')))
        require(sorted(p) == list(range(size)), 'permutation')
        return p
    p, q = vector(r'\sigma',14), vector(r'\tau',15)
    require(all(base[p[i]][q[j]] == base[i][j] for i in range(14) for j in range(15)),
            'automorphism')
    print('PASS TeX, Lean and orbit inputs, 210 automorphism entries', flush=True)


def retained(w):
    # Restore the historical relative names required by the unmodified checkers.
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        run = root/'runs/o14'
        run.mkdir(parents=True)
        for folder in ('src','outputs','check'):
            (root/folder).mkdir()
        for name in ('a006625.py','audit.py'):
            shutil.copyfile(ROOT/'src'/name, root/'src'/name)
        sha = ''
        for old, new in [('1-primary.log','primary.log'), ('2-audit.log','audit.log')]:
            shutil.copyfile(ROOT/'evid'/new, run/old)
            sha += f'{digest(run/old)}  {old}\n'
        (run/'SHA256').write_bytes(sha.encode())
        (root/'outputs/w127.txt').write_bytes(('\n'.join(w)+'\n').encode())
        shutil.copyfile(ROOT/'evid/reg2.log', root/'outputs/reg2.log')
        for name in ('receipt.py','logcheck.py'):
            shutil.copyfile(ROOT/'check'/name, root/'check'/name)
            subprocess.run([sys.executable,'-IBS','check/'+name], cwd=root, check=True)


if __name__ == '__main__':
    require(sys.platform == 'linux' and sys.version_info >= (3,10), 'Linux and Python 3.10+')
    inventory()
    witness = data()
    matrices(witness)
    retained(witness)
    subprocess.run([sys.executable,'-IBS','check/orbit.py'], cwd=ROOT, check=True)
    subprocess.run([sys.executable,'-ESB','controls.py'], cwd=ROOT/'src', check=True)
    print('PASS bounded verification. No DFS replay.')
