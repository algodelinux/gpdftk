#!/bin/sh
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

rsvg-convert -w 48 -h 48 "$root/icons/gpdftk.svg" -o "$root/gpdftk.png"
rsvg-convert -w 128 -h 128 "$root/icons/gpdftk.svg" -o "$root/icons/128x128/gpdftk.png"
rsvg-convert -w 256 -h 256 "$root/icons/gpdftk.svg" -o "$root/icons/256x256/gpdftk.png"

for source in "$root"/icons/operations/*.svg; do
    name=$(basename "$source" .svg)
    rsvg-convert -w 32 -h 32 "$source" -o "$root/imagenes/$name.png"
done
