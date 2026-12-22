#!/usr/bin/env bash
# Fails if the brand files are missing, broken, or not reproducible.
set -euo pipefail
cd "$(dirname "$0")/.."
fail=0
tools/build.sh
before=$(shasum -a 256 ./*.svg)
tools/build.sh
[ "$before" = "$(shasum -a 256 ./*.svg)" ] || { echo "FAIL rebuild changed an SVG"; fail=1; }
for f in serevon-mark-bone-on-black.svg serevon-mark-black-on-bone.svg serevon-mark-bone.svg serevon-mark-black.svg \
         banner.svg banner-light.svg banner-animated.svg banner-animated-light.svg serevon-avatar-1024.png serevon-mark-64.png serevon-mark-16.png; do
  [ -f "$f" ] || { echo "FAIL missing $f"; fail=1; }
done
for f in ./*.svg; do
  xmllint --noout "$f" || { echo "FAIL $f is not valid XML"; fail=1; }
  if grep -q '<text' "$f"; then echo "FAIL $f uses <text>; outlines only"; fail=1; fi
done
size=$(sips -g pixelWidth -g pixelHeight serevon-avatar-1024.png | awk '/pixel/{print $2}' | tr '\n' x)
[ "$size" = "1024x1024x" ] || { echo "FAIL avatar is $size"; fail=1; }
[ $fail -eq 0 ] && echo "brand ok"
exit $fail
