#!/bin/bash
# Build the ComfyUI ROCm image. Usage: ./build.sh [tag]
set -e
cd "$(dirname "$0")"

IMAGE_NAME="${IMAGE_NAME:-corundex/comfyui-rocm}"
VERSION="${1:-latest}"

COMFYUI=$(sed -n 's/^ARG COMFYUI_VERSION=v//p' docker/Dockerfile)
BASE=$(sed -n 's/^ARG BASE_IMAGE=rocm\/pytorch://p' docker/Dockerfile)
DETAILED_TAG="comfyui_${COMFYUI}__${BASE/_release/}"

echo "Building ${IMAGE_NAME}: ${VERSION}, ${DETAILED_TAG}"
docker build -f docker/Dockerfile \
  -t "${IMAGE_NAME}:${VERSION}" \
  -t "${IMAGE_NAME}:${DETAILED_TAG}" .
