# A006625 · Forcing a three-by-four rectangle

Carlo Corti

[OEIS A006625](https://oeis.org/A006625) asks for the least weight forcing an
all-one submatrix on three distinct rows and four distinct columns in a binary
matrix with n rows and n+2 columns. Positions need not be consecutive. The
largest avoiding weight is one less than the threshold.

**At n = 14 the maximum is 127 and the threshold is 128.** The
[article (PDF)](paper/A006625.pdf) also proves uniqueness of the extremal
14 by 15 matrix up to row and column permutations. Its three maximum
column extensions are equivalent. A different extremal 14 by 16 example
contains no such base.

## Data and proof dependencies

- [b006625.txt](data/b006625.txt) contains consecutive decimal pairs
  of index and threshold, from 3 to 14. Indices 3 through 12 follow
  [OEIS revision 43](https://oeis.org/history/view?seq=A006625&v=43).
- [a006625.txt](data/a006625.txt) gives the two lower-bound witnesses.
  Each block starts with the index, threshold and avoiding weight,
  followed by n binary strings of width n+2.
  At 13, [Rosero, v4](https://doi.org/10.5281/zenodo.22018548)
  supplies weight 114 and [Howe et al., Theorem 1.1](https://hexagonmath.org/2611.00319v1)
  gives the upper bound, hence a(13) = 115. At 14, delete the first row of the weight-136
  example in [Corti, A006622 v1.0.1](https://doi.org/10.5281/zenodo.25385791).
- The upper bound at 14 uses the cited upper bound at 13 and
  [Kay, Tables A.3 and A.5](https://andrewkay.name/maths/Efficient_algorithms_for_the_Zarankiewicz_problem.pdf).
  The five external numerical bounds are collected in Table 1 of the
  article. The package checks the finite reductions and computation
  described below. The external theorems remain premises.

The first index beyond this table is 15. The witness file supplies
supporting data for two indices already in the table.

## Bounded verification

Use Linux with CPython 3.10 or later and its standard library. Run from a
clean copy of the repository root. No installation or network is needed for
the Python checks. Keep generated files outside the tree.
The [.gitignore](.gitignore) rules protect against committing local build
products. The verifier still rejects extra files, even if ignored by Git.

~~~sh
python3 -IBS verify.py
~~~

Expect exit status zero and `PASS bounded verification. No DFS replay.`
The driver checks the inventory and hashes in SHA256.txt, excluding the
manifest itself and a root .git directory. It compares all sequence entries,
tests both witnesses, matches the printed matrices to the Lean inputs and
checks the displayed automorphism on all 210 entries.

- The original decision transcripts are [primary.log](evid/primary.log)
  and [audit.log](evid/audit.log). [reg2.log](evid/reg2.log) contains the
  two weight-122 regressions. All four runs used CPython 3.12.3 on Linux.
- The driver restores the decision logs as 1-primary.log and 2-audit.log
  in a temporary runs/o14 directory, reconstructs their original SHA256
  list, and restores the weight-127 witness from the a-file.
  [receipt.py](check/receipt.py) checks the pinned receipt, profile coverage
  and the witness in both orientations. [logcheck.py](check/logcheck.py)
  checks all four transcripts against the program digests and expected
  jobs. Use the root driver for both checks.
- [orbit.py](check/orbit.py) generates 170 different images of the
  weight-121 base and verifies three six-row supports and no seven-row
  support. The article explains why the audit must visit each image.
  [controls.py](src/controls.py) checks the profile generators, the
  five-vertex calculation, extension fixtures, pruning primitives and
  error handling. The optional target `make -C src controls` requires GNU Make.

The transcript checks do not visit the search tree. The programs use
different representations and intersection tests but share mathematical
premises, development, a reporting driver and the Python runtime.

## Full computation

Both searches enumerate row supports by decreasing row weight.
The primary uses intersection masks and the audit excludes candidates
containing a forbidden four-subset. Both test admissible bases of weight
121 for an additional column of weight seven. The weight-122 runs test
the upper bound on the base itself. The constant-column case is handled
separately in the article.

The [primary](src/a006625.py) imports the [audit](src/audit.py) driver.
Both are adaptations of the A006622 programs. No build is needed.
For a fresh computation run the following separately from the bounded
check. Use one process at a time. The recorded searches each took less
than two minutes and peaked below 64 MiB of resident memory on the
original system. Allow for machine-dependent variation.

~~~sh
(
set -eu
work=$(mktemp -d)
cp src/a006625.py src/audit.py "$work/"
cd "$work"
python3 -BS a006625.py regression > reg-primary.log
python3 -BS audit.py regression > reg-audit.log
python3 -BS a006625.py decision > primary.log
python3 -BS audit.py decision > audit.log
for f in reg-primary.log reg-audit.log; do
    tail -1 "$f" | grep '^EXHAUSTED 122 28 '
done
for f in primary.log audit.log; do
    tail -1 "$f" | grep '^EXHAUSTED 121 40 '
done
printf 'Fresh logs in %s\n' "$work"
)
~~~

Compare DONE records by profile with the original logs. The key concatenates
hexadecimal row weights. The next two fields count calls and complete
matrices. Each event ends with elapsed seconds, CPU seconds and peak RSS
in KiB. Resource readings vary.

| Base weight | Profiles per run | Primary calls | Audit calls | Leaves per run |
|---|---:|---:|---:|---:|
| 122 | 28 | 2187260 | 3103269 | 0 |
| 121 | 40 | 3185945 | 4650976 | 170 |

Only profile 99999999988888 has leaves. No leaf admits a seven-row support.
A PARTIAL run, a candidate or witness event, an exception or a missing
completion is not an exclusion. Preserve unexpected results for inspection.

## Lean and LaTeX

For the optional formal checks install Lean 4.36.0 with elan, including
the bundled Std and leanchecker. With Bash, GNU coreutils and diff available,
run from the repository root in a fresh shell.

~~~sh
bash formal/check.sh
~~~

The script copies [Extremal.lean](formal/Extremal.lean) unchanged to a
temporary directory under the original module name Extremal625.lean.
It builds the module, replays it and compares the axiom reports with
[lean.log](formal/lean.log). Expect a final PASS. The proofs cover the
displayed matrices, the extension counts for the base and the finite
cycle representative. The searches, orbit and group arguments are outside
the formalization.

The monolithic [TeX source](paper/A006625.tex) includes its bibliography. Use pdfLaTeX with
T1 fonts, Latin Modern, geometry, AMS packages, booktabs, microtype and
hyperref. To rebuild the PDF in a temporary directory, run
from the repository root.

~~~sh
set -eu
out=$(mktemp -d)
for pass in 1 2 3; do
    pdflatex -interaction=nonstopmode -halt-on-error \
        -output-directory="$out" paper/A006625.tex
done
printf 'PDF in %s/A006625.pdf\n' "$out"
~~~

## Citation and license

Carlo Corti, *Uniqueness on 14 by 15 and the Zarankiewicz number z(14,16;3,4)* (2026).
The [Zenodo concept DOI](https://doi.org/10.5281/zenodo.25530504) covers all releases.
For reproducibility, specify [v1.0.1](https://github.com/carcorti/A006625/tree/v1.0.1)
(22 December 2026) when citing this package. See [CITATION.cff](CITATION.cff)
and the [MIT license](LICENSE).
