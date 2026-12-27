#!/bin/bash
# Plays several stages of a mission at once: dev/walk.sh c1 "0 1 2" god v
m=$1; s=$2; shift 2; o=/tmp/walk; mkdir -p $o; for i in $s; do (timeout 100 npx tsx tests/walk.ts $m $i "$@" 2>$o/e$i.txt > $o/w$i.txt) & done; wait; for i in $s; do echo "--- stage $i"; grep -v "^ *at \|node:\|Deprec" $o/e$i.txt | head -4; tail -n ${N:-6} $o/w$i.txt | cut -c1-260; done
