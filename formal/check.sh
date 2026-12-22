#!/usr/bin/env bash
# Replay the original module name without writing build products here.
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cp Extremal.lean "$work/Extremal625.lean"
cp lean.log "$work/expected"
cd "$work"
export LEAN_PATH="$PWD"
ulimit -s 65536
tool=+leanprover/lean4:v4.36.0
{
  sha256sum Extremal625.lean
  lean "$tool" --version
  lean "$tool" -s 65536 -DwarningAsError=true -o Extremal625.olean Extremal625.lean
  "$(lean "$tool" --print-prefix)/bin/leanchecker" -v Extremal625
} >actual 2>&1
cat actual
# Platform labels may vary. Require the same Lean release and theorem reports.
grep -Fq 'Lean (version 4.36.0,' actual
diff -u <(sed '2d' expected) <(sed '2d' actual)
echo 'PASS Lean build, axiom reports and replay'
