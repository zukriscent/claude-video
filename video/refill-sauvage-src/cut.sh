#!/bin/bash
# Cut segments from the 4K HLG source, tonemap to SDR (hable), soft premium grade, 1080x1920, apply speed.
set -e
SRC=/tmp/claude-0/-home-user-claude-video/f495e2aa-81ab-59c9-b06e-ea4b3be73451/scratchpad/img4956/IMG_4956.MOV
OUT=/tmp/claude-0/-home-user-claude-video/f495e2aa-81ab-59c9-b06e-ea4b3be73451/scratchpad/edit/seg
mkdir -p "$OUT"
# n start end speed
SEGS="
01 0.0 2.3 1.0
02 4.0 9.5 1.5
03 23.0 38.5 4.0
04 39.0 44.5 1.25
05 47.0 56.0 2.5
06 60.0 67.0 2.5
07 94.0 111.0 3.0
08 115.5 124.0 1.5
09 125.0 162.0 10.0
10 163.0 176.0 3.0
11 177.0 190.0 2.5
12 190.0 197.0 2.0
13 201.5 207.5 1.0
"
echo "$SEGS" | while read n s e sp; do
  [ -z "$n" ] && continue
  d=$(echo "$e - $s" | bc)
  ffmpeg -nostdin -v error -y -ss "$s" -t "$d" -i "$SRC" -an \
    -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.85:contrast=1.08:brightness=-0.015,curves=all='0/0 0.2/0.16 0.5/0.49 0.8/0.83 1/0.97',colorbalance=rs=-0.01:bs=0.025:rh=0.03:gh=0.01:bh=-0.03,scale=1080:1920:flags=lanczos,vignette=PI/5,setpts=(PTS-STARTPTS)/$sp,fps=30" \
    -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
    "$OUT/$n.mp4"
  echo "$n $(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/$n.mp4)"
done
