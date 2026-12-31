#!/bin/bash
# Uso: bash reel.sh arte.png saida.mp4
# Reel 1080x1920, 7s: arte do kit inteira (sem corte) crescendo de leve sobre fundo desfocado da propria arte.
set -e
ffmpeg -y -loglevel error -loop 1 -t 7 -framerate 30 -i "$1" -f lavfi -t 7 -i anullsrc=r=44100:cl=stereo -filter_complex "\
[0:v]split[a][b];\
[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[bg];\
[b]scale=w='trunc((1000+80*t/7)/2)*2':h=-2:eval=frame[fg];\
[bg][fg]overlay=x='(W-w)/2':y='(H-h)/2':eval=frame,fade=t=in:st=0:d=0.5,format=yuv420p[v]" \
-map "[v]" -map 1:a -c:v libx264 -preset veryfast -crf 20 -r 30 -c:a aac -b:a 128k -shortest -movflags +faststart "$2"
