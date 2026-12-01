#!/bin/bash
# Une clips y mezcla voz (-18 LUFS) + música (-32 LUFS, paso bajo 9 kHz), final a -14 LUFS.
# Uso: mezclar_video.sh lista.txt voz.wav musica.wav final.mp4     (lista.txt: líneas  file 'clip.mp4')
set -e
T=$(mktemp -d)
ffmpeg -y -loglevel error -f concat -safe 0 -i "$1" -an -vf "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p" -c:v libx264 -crf 17 $T/v.mp4
lufs(){ ffmpeg -hide_banner -i "$1" -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}'; }
gan(){ awk -v o="$1" -v m="$(lufs "$2")" 'BEGIN{printf "%.2f", o-m}'; }
ffmpeg -y -loglevel error -i "$2" -af "highpass=f=70,volume=$(gan -18 "$2")dB,aresample=48000" $T/voz.wav
ffmpeg -y -loglevel error -i "$3" -af "lowpass=f=9000,aresample=48000" $T/mlp.wav
ffmpeg -y -loglevel error -i $T/mlp.wav -af "volume=$(gan -32 $T/mlp.wav)dB,alimiter=limit=0.5:level=false" $T/mus.wav
ffmpeg -y -loglevel error -i $T/voz.wav -i $T/mus.wav -filter_complex "[0:a][1:a]amix=inputs=2:duration=longest:normalize=0" $T/suma.wav
ffmpeg -y -loglevel error -i $T/suma.wav -af "volume=$(gan -14 $T/suma.wav)dB,alimiter=limit=0.84:level=false,aresample=48000" $T/mezcla.wav
ffmpeg -y -loglevel error -i $T/v.mp4 -i $T/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$4"
echo "OK $4 · $(lufs "$4") LUFS"; rm -rf $T
