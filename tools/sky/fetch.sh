#!/bin/bash
# Downloads candidate skies (Poly Haven, CC0)
mkdir -p .cache/hdr; for a in "$@"; do ( [ -s .cache/hdr/$a.hdr ] || curl -s -m 80 -o .cache/hdr/$a.hdr "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/${a}_4k.hdr" ) & done; wait
