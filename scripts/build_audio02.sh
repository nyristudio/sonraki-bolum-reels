#!/usr/bin/env bash
# Bölüm 2 sesi: müzik yatağı + geçişler + kapı vuruşları + ElevenLabs seslendirmesi
set -euo pipefail
cd "$(dirname "$0")/.."
D=34.0; TMP=$(mktemp -d); OUT=videolar/002-kirmizi-araba/video.mp4
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.20*sin(2*PI*55*t)*(0.7+0.3*sin(2*PI*0.25*t))+0.12*sin(2*PI*82.41*t)*(0.6+0.4*sin(2*PI*0.17*t))+0.08*sin(2*PI*110*t+sin(2*PI*0.5*t))+0.05*sin(2*PI*164.8*t)*(0.5+0.5*sin(2*PI*0.33*t))':s=44100:d=$D" \
  -f lavfi -i "anoisesrc=c=brown:a=0.08:d=$D:r=44100" \
  -filter_complex "[1]lowpass=f=400[n];[0][n]amix=inputs=2:normalize=0,lowpass=f=900,afade=t=in:d=1.5,afade=t=out:st=32:d=2,volume=0.55[m]" -map "[m]" -ac 2 "$TMP/bed.wav"
ffmpeg -v error -y -f lavfi -i "anoisesrc=c=pink:a=0.6:d=0.45:r=44100" -af "highpass=f=600,lowpass=f=6000,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.15,volume=0.6" -ac 2 "$TMP/whoosh.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.9*sin(2*PI*(60-30*t)*t)*exp(-4*t)':s=44100:d=1.2" -ac 2 "$TMP/boom.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='(0.9*sin(2*PI*95*t)+0.4*sin(2*PI*180*t))*exp(-28*t)':s=44100:d=0.3" -f lavfi -i "anoisesrc=c=brown:a=0.5:d=0.3:r=44100" \
  -filter_complex "[1]lowpass=f=700,afade=t=out:d=0.08[n];[0][n]amix=inputs=2:normalize=0,volume=1.6" -ac 2 "$TMP/knock.wav"
CUTS=(2.35 6.05 12.2 13.55 21.8 26.35); KNOCKS=(27.75 28.0 28.25 29.9 30.15)
IN=(-i assets/voiceover-02.mp3 -i "$TMP/bed.wav"); F="[0]volume=1.0[v];[1]volume=1.0[b]"; L="[v][b]"; i=2
for t in "${CUTS[@]}"; do ms=$(python3 -c "print(int(($t-0.3)*1000))"); IN+=(-i "$TMP/whoosh.wav"); F="$F;[$i]adelay=${ms}|${ms}[x$i]"; L="$L[x$i]"; i=$((i+1)); done
for t in "${KNOCKS[@]}"; do ms=$(python3 -c "print(int($t*1000))"); IN+=(-i "$TMP/knock.wav"); F="$F;[$i]adelay=${ms}|${ms}[x$i]"; L="$L[x$i]"; i=$((i+1)); done
IN+=(-i "$TMP/boom.wav"); F="$F;[$i]adelay=0|0[x$i]"; L="$L[x$i]"; i=$((i+1))
ffmpeg -v error -y "${IN[@]}" -filter_complex "$F;${L}amix=inputs=$i:normalize=0,alimiter=limit=0.95[a]" -map "[a]" -ac 2 -ar 44100 "$TMP/mix.wav"
ffmpeg -v error -y -i output/video02.mp4 -i "$TMP/mix.wav" -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
rm -rf "$TMP"; echo "Hazır: $OUT"
