#!/usr/bin/env bash
# Pelota roja que pica tres veces: bash render.sh -> out/final.mp4 (3 s, 1280x720, 30 fps)
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out build
python3 audio.py
blender -b --python-exit-code 1 -P scene.py -a
ffmpeg -v error -y -framerate 30 -start_number 0 -i build/f%04d.png -i build/audio.wav \
  -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart out/final.mp4
rm -r build
