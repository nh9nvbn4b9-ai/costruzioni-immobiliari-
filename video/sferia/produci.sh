#!/bin/bash
# Produzione completa dei render (riprende da dove si era fermata). Serve SPOT_TMP.
cd "$(dirname "$0")"; S=$SPOT_TMP; sh() { python3 shots.py $1 720 1280 10 $S/r_$1 $2 $3 $4 2>&1 | grep --line-buffered -E "FOTO|rror:|line"; }
mkdir -p $S/pano; for k in living kitchen bed bath; do [ -f $S/pano/$k.jpg ] || { python3 pano.py $k 5120 14 $S/pano/$k.jpg 2>&1 | grep -E "PANO|rror:"; date; }; done
sh s1 0 62 1; sh s1 62 136 2; sh s1 135 136 1; sh s3b 0 90 1; sh s3c 0 90 1; sh s3a 0 60 2; sh s3a 59 60 1
python3 mkseq.py thumbs mon dash; sh s2 0 50 2; sh s2 49 50 1; sh s4 0 120 2; sh s4 119 120 1
python3 shots.py logo 800 800 24 $S/r_logo 0 999 1 2>&1 | grep --line-buffered -E "FOTO|rror:"; echo TUTTO FATTO
