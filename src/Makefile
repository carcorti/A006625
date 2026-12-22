# Linux, Python 3.10+. Consistency checks assume the cited profile bounds.
.PHONY: check controls regression
check:
	python3 -B -c 'import a006625 as p, audit as q; exit(int(any(sorted(p.profiles(n)) != sorted(q.profiles(total=n)) or len(set(p.profiles(n))) != k for n,k in [(121,40),(122,28)])))'
controls: check
	python3 -B controls.py
regression: controls
	python3 -B a006625.py regression
	python3 -B audit.py regression
