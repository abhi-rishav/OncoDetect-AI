#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for tool in node npm python3 ffmpeg ffprobe; do
  command -v "$tool" >/dev/null || { echo "$tool is required." >&2; exit 1; }
done
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm run models
