#!/bin/bash
# Monta el vídeo final: fotogramas de Blender + voz + música + subtítulos
set -e
cd "$(dirname "$0")"
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
in=""; mix=""
for i in 1 2 3 4 5 6 7 8; do
  d=$(( (i-1)*6000 + 300 ))
  in="$in -i audio/l$i.wav"; mix="$mix[$i:a]adelay=$d|$d,volume=2.2[v$i];"
done
musica="aevalsrc='0.05*sin(2*PI*t*(220+110*floor(mod(t*4,4))))*lt(mod(t*4,1),0.5)+0.04*sin(2*PI*55*t*(1+floor(mod(t,2))))':d=48:s=22050[m];"
subs=""; i=0
while IFS= read -r l; do
  i=$((i+1)); t0=$(( (i-1)*6 )); t1=$(( i*6 ))
  txt=$(echo "$l" | sed "s/'/’/g; s/:/\\\\:/g" | fold -s -w 24)
  printf '%s' "$txt" > audio/s$i.txt
  subs="$subs,drawtext=fontfile=$F:textfile=audio/s$i.txt:fontsize=34:fontcolor=white:borderw=4:bordercolor=black:line_spacing=8:x=(w-text_w)/2:y=h*0.72:enable='between(t,$t0,$t1)'"
done < lineas.txt
titulo="drawtext=fontfile=$F:text='¡TODOS TIENEN UNA COPIA!':fontsize=30:fontcolor=yellow:borderw=5:bordercolor=black:x=(w-text_w)/2:y=60:enable='lt(t,6)'"
ffmpeg -y -loglevel error -framerate 12 -pattern_type glob -i 'frames/f_*.png' $in \
 -filter_complex "[0:v]fps=24,$titulo$subs[v];$mix$musica[m][v1][v2][v3][v4][v5][v6][v7][v8]amix=inputs=9:normalize=0,atrim=0:48[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -b:a 160k -t 48 pueblo_copias.mp4
echo OK
