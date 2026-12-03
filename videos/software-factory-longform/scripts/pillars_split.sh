#!/bin/zsh
# Split renders/pillars_all.mp4 (five 4 s beats) into the per-pillar MP4s, each with its reveal SFX (Be Gentle whoosh + Small Gears tick).
O=~/Music/Ocular_Sounds; TICK=$(find $O -name "MECHGear_SINGULAR-Small Gears 10_Ocular_Mechanica.wav" | head -1); WH=$(find $O -name "DSGNWhsh_WHOOSH-Be Gentle_Ocular_Foundation.wav" | head -1)
D=~/Movies/FCP/software-factory-longform/pillars; mkdir -p $D
names=(00_all_blurred_hook 01_what_it_is 02_hype_vs_reality 03_how_it_runs 04_build_yours)   # zsh: index 1..5
for k in 0 1 2 3 4; do st=$((k*4)); if [ $k -eq 0 ]; then dw=0; dt=450; else dw=150; dt=550; fi
  ffmpeg -v error -y -ss $st -t 4 -i renders/pillars_all.mp4 -i "$WH" -i "$TICK" -filter_complex "[1:a]volume=-12.3dB,atrim=0:1.6,adelay=${dw}|${dw}[w];[2:a]volume=-14.0dB,adelay=${dt}|${dt}[t];[w][t]amix=inputs=2:normalize=0,apad,atrim=0:4,aformat=channel_layouts=stereo,aresample=48000[a]" \
    -map 0:v -map "[a]" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -r 24 -c:a aac -b:a 256k -movflags +faststart "$D/pillar_${names[$((k+1))]}.mp4"
done
ls $D
