#!/bin/bash
# SPDX-License-Identifier: MIT
# Run in a directory with old/ and new/ from rooms.py (film option), with ffmpeg
# (libx264 + drawtext) and the DejaVu family installed.
set -euo pipefail
scenes=(hall hearth gallery dining vault works ward nursery nave east glass rear altar)
names=("I     The entrance hall" "I     The drawing room" "I     The long gallery" "I     The dining room" "II     The cellar vaults" "II     The generator" "III     The ward" "III     The nursery" "IV     The nave" "IV     The east aisle" "IV     The stained glass" "IV     The choir" "IV     The altar")
left=2.0
right=2.1
if [[ ${2:-} == details ]]; then
  left=2.1
  right=2.1.1
  scenes=(clock curtains piano bottles ward glass altar)
  names=("I     The hall clock" "I     The drawing room" "I     The piano" "II     The wine cellar" "III     The ward" "IV     The stained glass" "IV     The altar")
fi
fonts=/usr/share/fonts/truetype/dejavu
serif=$fonts/DejaVuSerif.ttf
sans=$fonts/DejaVuSans.ttf
gold=0xd9b376
ivory=0xf1e8d6
args=()
filter="[0:v]scale=720:480:flags=neighbor,pad=1600:900:60:212:color=0x0c0c12[base];[1:v]scale=720:480:flags=neighbor[b];[base][b]overlay=820:212:format=auto,drawbox=x=59:y=211:w=722:h=482:color=0x595461:t=1,drawbox=x=819:y=211:w=722:h=482:color=0x92744e:t=1"
filter+=",drawtext=fontfile=$serif:text='H O L L O W M E R E':fontcolor=$ivory:fontsize=46:x=(w-tw)/2:y=49,drawbox=x=60:y=77:w=395:h=1:color=0x605440:t=fill,drawbox=x=1145:y=77:w=395:h=1:color=0x605440:t=fill"
filter+=",drawtext=fontfile=$sans:text='v$left   /   PREVIEW':fontsize=25:fontcolor=0xb4b1bd:x=420-tw/2:y=155,drawtext=fontfile=$sans:text='v$right   /   PREVIEW':fontsize=25:fontcolor=$gold:x=1180-tw/2:y=155"
filter+=",drawtext=fontfile=$sans:text='GAME BOY ADVANCE     /     mGBA     /     240 × 160     /     PREVIEW AUDIO':fontsize=19:fontcolor=0xb4b1bd:x=(w-tw)/2:y=830"
sounds=""
for i in "${!scenes[@]}"; do
  args+=(-i "new/${scenes[i]}.wav")
  filter+=",drawtext=fontfile=$serif:text='${names[i]}':fontsize=38:fontcolor=$ivory:x=(w-tw)/2:y=743:enable='between(n,$((90*i)),$((90*i+89)))'"
done
filter+="[out]"
for i in "${!scenes[@]}"; do
  end=$(awk -v n=90 'BEGIN{print n*561792/16777216-.055}')
  filter+=";[$((i+2)):a]afade=t=in:d=0.035,afade=t=out:st=$end:d=0.05[a$i]"
  sounds+="[a$i]"
done
filter+=";${sounds}concat=n=${#scenes[@]}:v=0:a=1,volume=1.4,alimiter=limit=0.88:level=false[audio]"
ffmpeg -hide_banner -loglevel error -filter_complex_threads 2 -y -framerate 16777216/561792 -i old/%04d.ppm -framerate 16777216/561792 -i new/%04d.ppm "${args[@]}" -filter_complex "$filter" -map '[out]' -map '[audio]' -c:v libx264 -threads 3 -pix_fmt yuv420p -crf 15 -preset fast -c:a aac -ar 48000 -b:a 192k -movflags +faststart "${1:-Hollowmere-$right-Comparison.mp4}"
