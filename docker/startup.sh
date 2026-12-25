#!/bin/bash
# Download the selected models, then start ComfyUI
set -e

python -u /workspace/download_models.py

args=(--listen 0.0.0.0 --port 8188)
case "${ENABLE_MANAGER:-0}" in
  1|true|yes) args+=(--enable-manager) ;;
esac

# COMFYUI_ARGS is split on spaces on purpose
# shellcheck disable=SC2206
args+=(${COMFYUI_ARGS:-})

echo "[ComfyUI] Starting: main.py ${args[*]} $*"
exec python main.py "${args[@]}" "$@"
