#!/bin/bash
# Montaggio di tutti i fotogrammi e codifica finale. Serve SPOT_TMP.
cd "$(dirname "$0")"; S=$SPOT_TMP; rm -rf $S/fin; P=()
for p in 0 1 2 3; do python3 comp.py $p 9999 $S/fin 4 & P+=($!); done; for p in "${P[@]}"; do wait $p || { echo "MONTAGGIO FALLITO"; exit 1; }; done
ffmpeg -y -loglevel error -framerate 24 -i $S/fin/%04d.jpg -i $S/mix.wav -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 17 -maxrate 6M -bufsize 10M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $S/sferia_spot_9x16.mp4 && echo "MONTAGGIO FATTO"
