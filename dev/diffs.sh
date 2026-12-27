#!/bin/bash
# Plays a stage at every difficulty at once: dev/diffs.sh c1 0
mkdir -p /tmp/walk; for d in 0 1 2 3; do (timeout 55 npx tsx tests/walk.ts $1 $2 d=$d w=45 ${@:3} 2>/dev/null > /tmp/walk/d$d.txt) & done; wait; for d in 0 1 2 3; do echo "== difficulty $d"; grep "!!\|checkpoint" /tmp/walk/d$d.txt | cut -c1-150; tail -1 /tmp/walk/d$d.txt | cut -c1-250; done
