#!/usr/bin/env bash
# Müzik yatağı + geçiş sesleri üretir, ElevenLabs seslendirmesiyle mikslenip videoya basar.
# Kullanım: bash scripts/build_audio.sh   (önce python3 scripts/render.py çalışmış olmalı)
set -euo pipefail
cd "$(dirname "$0")/.."
D=35.2
TMP=$(mktemp -d)

# Karanlık ambiyans müziği (düşük frekanslı akor + kahverengi gürültü)
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.20*sin(2*PI*55*t)*(0.7+0.3*sin(2*PI*0.25*t))+0.12*sin(2*PI*82.41*t)*(0.6+0.4*sin(2*PI*0.17*t))+0.08*sin(2*PI*110*t+sin(2*PI*0.5*t))+0.05*sin(2*PI*164.8*t)*(0.5+0.5*sin(2*PI*0.33*t))':s=44100:d=$D" \
  -f lavfi -i "anoisesrc=c=brown:a=0.08:d=$D:r=44100" \
  -filter_complex "[1]lowpass=f=400[n];[0][n]amix=inputs=2:normalize=0,lowpass=f=900,afade=t=in:d=1.5,afade=t=out:st=33.2:d=2,volume=0.55[m]" \
  -map "[m]" -ac 2 "$TMP/bed.wav"

# Sahne geçişi "whoosh" ve başlık "boom" efekti
ffmpeg -v error -y -f lavfi -i "anoisesrc=c=pink:a=0.6:d=0.45:r=44100" \
  -af "highpass=f=600,lowpass=f=6000,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.15,volume=0.6" -ac 2 "$TMP/whoosh.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.9*sin(2*PI*(60-30*t)*t)*exp(-4*t)':s=44100:d=1.2" -ac 2 "$TMP/boom.wav"

# Sahne kesme zamanları (saniye) — render.py içindeki SCENES ile aynı
CUTS=(6.1 12.0 19.5 24.45 27.9)
INPUTS=(-i assets/voiceover.mp3 -i "$TMP/bed.wav")
F="[0]volume=1.0[v];[1]volume=1.0[b]"; L="[v][b]"; i=2
for t in "${CUTS[@]}"; do
  ms=$(python3 -c "print(int(($t-0.3)*1000))")
  INPUTS+=(-i "$TMP/whoosh.wav"); F="$F;[$i]adelay=${ms}|${ms}[w$i]"; L="$L[w$i]"; i=$((i+1))
done
INPUTS+=(-i "$TMP/boom.wav"); F="$F;[$i]adelay=9300|9300[bm]"; L="$L[bm]"; i=$((i+1))

ffmpeg -v error -y "${INPUTS[@]}" -filter_complex "$F;${L}amix=inputs=$i:normalize=0,alimiter=limit=0.95[a]" \
  -map "[a]" -ac 2 -ar 44100 "$TMP/mix.wav"
ffmpeg -v error -y -i output/video.mp4 -i "$TMP/mix.wav" -c:v copy -c:a aac -b:a 192k -shortest videolar/001-buyuk-ikramiye/video.mp4
rm -rf "$TMP"
echo "Hazır: videolar/001-buyuk-ikramiye/video.mp4"
