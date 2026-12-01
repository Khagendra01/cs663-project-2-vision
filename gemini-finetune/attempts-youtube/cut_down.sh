#!/bin/bash
# usage: cut_down.sh <src> <prefix> <start> <dur> [<start> <dur> ...]
set -u
SRC="$1"; PFX="$2"; shift 2
i=1
while [ $# -ge 2 ]; do
  s="$1"; d="$2"; shift 2
  out=$(printf "clips/%s_attempt%02d.mp4" "$PFX" "$i")
  if [ ! -f "$out" ]; then
    ffmpeg -v error -y -ss "$s" -i "$SRC" -t "$d" -c:v libx264 -preset veryfast -crf 20 -c:a aac -movflags +faststart "$out" \
      && echo "OK $out (${s}s +${d}s)" || echo "FAIL $out"
  else echo "SKIP $out exists"; fi
  i=$((i+1))
done
