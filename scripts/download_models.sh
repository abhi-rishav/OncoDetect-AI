#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
model_root="${KOKORO_CACHE:-.cache/kokoro}"
repo=onnx-community/Kokoro-82M-v1.0-ONNX
ref=4685882
download() {
  local url="$1" dest="$2"
  [[ -s "$dest" ]] && return 0
  mkdir -p "$(dirname "$dest")"
  curl --fail --location --silent --show-error --retry 2 --connect-timeout 15 "$url" -o "$dest.download"
  mv "$dest.download" "$dest"
}
pids=()
for file in config.json tokenizer.json tokenizer_config.json onnx/model_quantized.onnx; do
  download "https://huggingface.co/$repo/resolve/$ref/$file" "$model_root/$repo/$file" &
  pids+=("$!")
done
if [[ "${AVATAR_MODE:-off}" = neural ]]; then
  engine="${AVATAR_ENGINE:-${WAV2LIP_MODEL:+wav2lip}}"
  case "${engine:-edtalk}" in
    edtalk) download 'https://github.com/facefusion/facefusion-assets/releases/download/models-3.3.0/edtalk_256.onnx' "${EDTALK_MODEL:-.cache/models/edtalk_256.onnx}" & ;;
    wav2lip) download 'https://github.com/facefusion/facefusion-assets/releases/download/models-3.0.0/wav2lip_gan_96.onnx' "${WAV2LIP_MODEL:-.cache/models/wav2lip_gan_96.onnx}" & ;;
    *) echo 'Invalid AVATAR_ENGINE. Use edtalk or wav2lip.' >&2; exit 1 ;;
  esac
  pids+=("$!")
fi
for pid in "${pids[@]}"; do wait "$pid"; done
