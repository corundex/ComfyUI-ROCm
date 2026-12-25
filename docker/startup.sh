#!/bin/bash
# Download the selected models, then start ComfyUI
set -e

python -u /workspace/download_models.py

args=(--listen 0.0.0.0 --port 8188)
case "${ENABLE_MANAGER:-0}" in
  1|true|yes) args+=(--enable-manager) ;;
esac

case "${ENABLE_MCP:-0}" in
  1|true|yes)
    echo "[ComfyUI] Starting the MCP server on port 8765 (no login: do not expose it)"
    (
      export COMFY_BIN=/opt/mcp/bin/comfy
      export COMFY_MCP_TRANSPORT=http COMFY_MCP_PORT=8765
      # All interfaces inside the container; the Docker port mapping decides who can connect
      export COMFY_MCP_HOST=0.0.0.0 COMFY_MCP_ALLOW_REMOTE_BIND=1
      while true; do
        /opt/mcp/bin/comfy-mcp || true
        echo "[ComfyUI] The MCP server stopped, starting it again in 5 seconds"
        sleep 5
      done
    ) &
    ;;
esac

# COMFYUI_ARGS is split on spaces on purpose
# shellcheck disable=SC2206
args+=(${COMFYUI_ARGS:-})

echo "[ComfyUI] Starting: main.py ${args[*]} $*"
exec python main.py "${args[@]}" "$@"
