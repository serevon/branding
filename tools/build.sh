#!/usr/bin/env bash
# Rebuild every brand file from tools/mark.py. macOS only (Core Text, qlmanage, sips).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build
swiftc -O tools/outline.swift -o .build/outline 2>/dev/null
python3 -I tools/mark.py .build/outline
png() { # <svg> <size> <out.png>
  qlmanage -t -s "$2" -o .build "$1" >/dev/null 2>&1
  mv ".build/$1.png" "$3"
  sips -z "$2" "$2" "$3" >/dev/null
}
png serevon-mark-bone-on-black.svg 1024 serevon-avatar-1024.png
png serevon-mark-bone-on-black.svg 64 serevon-mark-64.png
png serevon-mark-bone-on-black.svg 16 serevon-mark-16.png
