#!/bin/bash
# Films several moments at once and joins them: dev/film.sh out.png "c1 0 4,8" "c1 0 17,23 bot god" ... (COLS, W, H, P can be set)
o=$1; shift; i=0; rm -f /tmp/film/J*; l=(); for a in "$@"; do set -- $a; (timeout 110 node dev/film.mjs $a p=${P:-high} w=${W:-1100} h=${H:-620} o=J$i 2>&1 | sed "s/^/[$a] /" | grep -v "loaded in" | cut -c1-420) & for t in ${3//,/ }; do l+=(/tmp/film/J${i}_$t.png); done; i=$((i+1)); done; wait; $(cat .cache/py) dev/grid.py $o ${COLS:-2} "${l[@]}" 2>/dev/null || echo grid failed
