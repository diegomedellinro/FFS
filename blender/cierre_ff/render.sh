#!/usr/bin/env bash
# Cierre de reel: balon que pica y enciende el logo. bash render.sh -> out/final.mp4 (3 s, 1080x1920, 30 fps)
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out build
python3 audio.py
blender -b --python-exit-code 1 -P scene.py -a
ffmpeg -v error -y -framerate 30 -start_number 0 -i build/f%04d.png -i build/audio.wav \
  -vf scale=1080:1920:flags=lanczos:out_color_matrix=bt709:out_range=tv -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p \
  -color_primaries bt709 -colorspace bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart out/final.mp4
rm -r build
