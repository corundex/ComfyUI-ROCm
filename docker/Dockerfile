# ComfyUI on AMD ROCm, based on AMD's official ROCm PyTorch image.
ARG BASE_IMAGE=rocm/pytorch:rocm7.2.4_ubuntu24.04_py3.12_pytorch_release_2.10.0
FROM ${BASE_IMAGE}

ARG COMFYUI_VERSION=v0.50.0

WORKDIR /workspace

# ffmpeg, libgl1 and libglib2.0-0 are needed by many image and video custom nodes
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ffmpeg \
    git \
    libgl1 \
    libglib2.0-0 \
  && rm -rf /var/lib/apt/lists/*

# Pinned release, so that a rebuild gives the same ComfyUI
RUN git clone --depth 1 --branch "${COMFYUI_VERSION}" https://github.com/Comfy-Org/ComfyUI.git

WORKDIR /workspace/ComfyUI

# ComfyUI's own requirements, with the ROCm builds from the base image locked:
# pip fails instead of silently replacing them with CUDA builds from PyPI.
COPY docker/rocm_guard.py docker/constraints.txt /workspace/
RUN python /workspace/rocm_guard.py lock /workspace/rocm-lock.txt \
  && pip install --no-cache-dir \
      -c /workspace/rocm-lock.txt \
      -c /workspace/constraints.txt \
      -r requirements.txt \
      -r manager_requirements.txt \
  && python /workspace/rocm_guard.py check /workspace/rocm-lock.txt

COPY docker/startup.sh docker/download_models.py docker/models.yaml /workspace/
COPY docker/sample_workflow.json /workspace/ComfyUI/
RUN chmod +x /workspace/startup.sh

# Model set to download on start: see docker/models.yaml, or "all" / "none"
ENV MODEL_DOWNLOAD=default
# Set to 1 to enable ComfyUI-Manager
ENV ENABLE_MANAGER=0
# Extra ComfyUI options, e.g. "--reserve-vram 1 --preview-method auto"
ENV COMFYUI_ARGS=""

EXPOSE 8188

# The first start can spend a long time on downloads, before the server is up
HEALTHCHECK --interval=30s --timeout=10s --start-period=30m --retries=3 \
  CMD curl -fsS http://localhost:8188/api/system_stats > /dev/null || exit 1

CMD ["/workspace/startup.sh"]
