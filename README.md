# ComfyUI ROCm Docker Image

🔥 **ComfyUI with AMD ROCm support** - Run ComfyUI on AMD GPUs with optimized ROCm-compatible dependencies.

[![Docker Pulls](https://img.shields.io/docker/pulls/corundex/comfyui-rocm)](https://hub.docker.com/r/corundex/comfyui-rocm) [![ROCm](https://img.shields.io/badge/ROCm-7.2.4-green)](https://rocm.docs.amd.com/) [![AMD GPU](https://img.shields.io/badge/AMD-RX%206000%2B%20%7C%207000%20%7C%209000-red)](https://www.amd.com/en/products/graphics/desktops/radeon.html)

![ComfyUI Interface](Screenshot.png)
*ComfyUI running on AMD ROCm with sample workflow and generated landscape image*

## 📋 Version Information

- **Base Image**: `rocm/pytorch:rocm7.2.4_ubuntu24.04_py3.12_pytorch_release_2.10.0`
- **Python**: 3.12
- **PyTorch**: 2.10.0, with torchvision and torchaudio
- **ROCm**: 7.2.4
- **ComfyUI**: v0.50.0 (2026-12-23)

Every Python package is pinned to the version that was tested on a real GPU ([docker/constraints.txt](docker/constraints.txt)).

## ✨ Key Features

- 🎨 **Node-based AI workflow** - Visual interface for creating complex AI pipelines
- 🔥 **AMD ROCm optimized** - Native AMD GPU acceleration with ROCm 7.2.4
- 📦 **Smart model management** - Automatic downloads with configurable model sets
- 🧪 **Tested compatibility** - All dependencies verified on real AMD hardware
- 🆕 **RDNA4 support** - RX 9060 and 9070 series work without workarounds
- 🎬 **Images and video** - Model sets for Stable Diffusion, SDXL, Z-Image and Wan 2.2
- 🎯 **Ready to use** - ComfyUI-Manager included, off by default
- 💾 **Persistent storage** - Models and outputs preserved across restarts


## 🚀 Quick Start

```bash
# Pull and run ComfyUI with ROCm support
docker run -d \
  --device=/dev/kfd \
  --device=/dev/dri \
  --group-add=video \
  -p 8188:8188 \
  -v $(pwd)/models:/workspace/ComfyUI/models \
  -v $(pwd)/output:/workspace/ComfyUI/output \
  corundex/comfyui-rocm:latest
```

Access ComfyUI at: **http://localhost:8188**

The ComfyUI interface has no login. Do not open port 8188 to the internet; to allow only this computer, use `-p 127.0.0.1:8188:8188`.

## 📋 Requirements

| Component  | Requirement                                                              |
| ---------- | ------------------------------------------------------------------------ |
| **GPU**    | AMD RX 6800/6900, 7700 to 7900, 9060/9070 series, Ryzen AI Max. Others: see below |
| **VRAM**   | 8GB minimum (16GB+ recommended)                                          |
| **OS**     | Linux with the `amdgpu` driver                                           |
| **Docker** | A recent version                                                         |
| **Disk**   | About 32GB for the image, plus models                                    |

ROCm itself is inside the image. The host only needs the GPU driver.

## 🔧 Setup Instructions

### 1. Install the GPU driver

Many recent Linux kernels already include a working `amdgpu` driver. If yours does not support your card, install AMD's driver by following the [official instructions](https://rocm.docs.amd.com/projects/install-on-linux/en/latest/).

### 2. Check the driver
```bash
ls -l /dev/kfd /dev/dri   # both must exist
```

### 3. Run ComfyUI
```bash
docker run -d \
  --name comfyui-rocm \
  --device=/dev/kfd --device=/dev/dri --group-add=video \
  -p 8188:8188 \
  -v ./models:/workspace/ComfyUI/models \
  -v ./output:/workspace/ComfyUI/output \
  corundex/comfyui-rocm:latest
```

## 🎛️ Model Management

Control model downloading with the `MODEL_DOWNLOAD` environment variable:

| Mode             | Description                    | Models Included                                       |
| ---------------- | ------------------------------ | ----------------------------------------------------- |
| `default`        | Essential starter (4GB)        | SD 1.5                                                |
| `z-image`        | Fast, good text in images (21GB) | Z-Image Turbo                                       |
| `video`          | Text and image to video (18GB) | Wan 2.2 5B                                            |
| `common`         | Comprehensive set (~22GB)      | SD 1.5, SDXL, ControlNets, upscalers, VAE, embeddings |
| `realistic`      | Photo-realistic models (~7GB)  | Realistic Vision, DreamShaper, VAE                    |
| `photorealistic` | SDXL realistic (~14GB)         | Juggernaut XL, RealVisXL                              |
| `artistic`       | Creative/stylized (~2GB)       | Deliberate v2                                         |
| `all`            | Everything (~84GB)             | All model sets combined                               |
| `none`           | Skip downloads                 | Use existing models only                              |

Interrupted downloads continue where they stopped on the next start.

### Usage Examples

```bash
# Default models (SD 1.5)
docker run -d --device=/dev/kfd --device=/dev/dri --group-add=video \
  -p 8188:8188 -v ./models:/workspace/ComfyUI/models \
  corundex/comfyui-rocm:latest

# All models (~84GB download)
docker run -d --device=/dev/kfd --device=/dev/dri --group-add=video \
  -p 8188:8188 -e MODEL_DOWNLOAD=all \
  -v ./models:/workspace/ComfyUI/models \
  corundex/comfyui-rocm:latest

# Use existing models only
docker run -d --device=/dev/kfd --device=/dev/dri --group-add=video \
  -p 8188:8188 -e MODEL_DOWNLOAD=none \
  -v ./models:/workspace/ComfyUI/models \
  corundex/comfyui-rocm:latest
```

## 🐳 Docker Compose

```yaml
services:
  comfyui-rocm:
    image: corundex/comfyui-rocm:latest
    container_name: comfyui-rocm
    devices:
      - /dev/kfd:/dev/kfd
      - /dev/dri:/dev/dri
    group_add:
      - video
    ports:
      - "8188:8188"
    volumes:
      - ./data/models:/workspace/ComfyUI/models
      - ./data/output:/workspace/ComfyUI/output
      - ./data/input:/workspace/ComfyUI/input
      - ./data/custom_nodes:/workspace/ComfyUI/custom_nodes
      - ./data/user:/workspace/ComfyUI/user
    environment:
      - MODEL_DOWNLOAD=default
      - HIP_VISIBLE_DEVICES=0
    restart: unless-stopped
```

Run with: `docker compose up -d`

## ⚙️ Settings

| Variable                   | Default   | Meaning                                                        |
| -------------------------- | --------- | -------------------------------------------------------------- |
| `MODEL_DOWNLOAD`           | `default` | Model set to download on start, see above                      |
| `ENABLE_MANAGER`           | `0`       | `1` enables ComfyUI-Manager, for installing custom nodes       |
| `ENABLE_MCP`               | `0`       | `1` starts the MCP server for AI agents, see below             |
| `COMFYUI_ARGS`             | empty     | Extra ComfyUI options, for example `--reserve-vram 1`          |
| `HIP_VISIBLE_DEVICES`      | not set   | Which GPU to use, for example `0`                              |
| `HSA_OVERRIDE_GFX_VERSION` | not set   | For cards that PyTorch does not support directly, see below    |

## 🤖 AI Agents (MCP)

The image includes the official [Comfy MCP server](https://github.com/Comfy-Org/comfy-mcp), so that Claude, Cursor and other agents can generate images and run workflows. It is off by default. Add this to `docker run`:

```bash
  -e ENABLE_MCP=1 -e MODEL_DOWNLOAD=z-image -p 127.0.0.1:8765:8765 \
```

Then connect your agent to `http://localhost:8765/mcp`. In Claude Code:

```bash
claude mcp add --transport http comfyui http://localhost:8765/mcp
```

- **It has no login.** Everyone who can reach the port can run workflows and download files to your computer. Keep the `127.0.0.1:` part, and use an SSH tunnel from other computers: `ssh -L 8765:localhost:8765 your-server`.
- It serves one agent at a time.
- Images are sent back to the agent. Videos are saved in the `output` folder, and the agent only gets the path.
- `generate_image` uses Z-Image Turbo, which is why the example downloads the `z-image` models.

## ⚡ Performance & Hardware

### Tested Hardware
- **AMD Radeon RX 9060 XT** (16GB VRAM) ✅

### Performance Metrics

Measured on the RX 9060 XT 16GB, once the model is loaded:

| Task                              | Time   |
| --------------------------------- | ------ |
| SD 1.5, 512x512, 20 steps         | 2 s    |
| Z-Image Turbo, 1024x1024, 8 steps | 20 s   |
| Wan 2.2 5B, 832x480, 49 frames    | 135 s, including loading, with the video setting below |

The first run takes longer, because the model is loaded from disk and the GPU code is prepared.

To test your own setup: `python3 tests/smoke_test.py sd15`

### Video on 16GB cards

Start the container with `-e COMFYUI_ARGS=--disable-smart-memory`. Without it, the video model stays in GPU memory while the frames are decoded, and Wan 2.2 stops with "HIP out of memory" at the `VAEDecode` step. Leave it out for images: it reloads the models for every run, which made Z-Image about 6 times slower in our test (116 s instead of 20 s).

### Tips
- Mount persistent volumes to avoid re-downloading models
- Start with `default` models, upgrade to larger sets as needed
- Use fast SSD storage for optimal performance

## 🔍 Troubleshooting

| Issue                     | Solution                                                                                                           |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| **Container won't start** | Check the driver: `ls /dev/kfd /dev/dri`                                                                                  |
| **No GPU detected**       | Verify container GPU access: `docker exec comfyui-rocm python -c "import torch; print(torch.cuda.is_available())"` |
| **Model download fails**  | Check internet connection, disk space, and logs                                                                    |
| **Out of memory**         | Reduce batch size, use smaller models. For video, see [Video on 16GB cards](#video-on-16gb-cards)                                                            |
| **Models not found**      | Verify downloads completed and file permissions                                                                    |

### "HIP error: invalid device function"

PyTorch in this image has no code for your card. It supports `gfx1030`, `gfx1100`, `gfx1101`, `gfx1150`, `gfx1151`, `gfx1200`, `gfx1201` and the Instinct cards. For close relatives, pretend to be a supported card:

| Card                                     | Add to `docker run`                    |
| ---------------------------------------- | -------------------------------------- |
| RX 7600 series (`gfx1102`)               | `-e HSA_OVERRIDE_GFX_VERSION=11.0.0`   |
| RX 6600 / 6700 series (`gfx1031`, `gfx1032`) | `-e HSA_OVERRIDE_GFX_VERSION=10.3.0` |

This is a community workaround that AMD does not support and that we have not tested on these cards. Reports are welcome.

## 📄 License & Credits

This project is licensed under GPL-3.0. See the [LICENSE](LICENSE) file for details.

### Third-Party Components
- **Comfy MCP**: AGPL-3.0 or commercial - [comfy-mcp](https://github.com/Comfy-Org/comfy-mcp)
- **Comfy CLI**: GPL-3.0 - [comfy-cli](https://github.com/Comfy-Org/comfy-cli)
- **ComfyUI**: GPL-3.0 - [ComfyUI](https://github.com/comfyanonymous/ComfyUI)
- **PyTorch**: BSD 3-Clause - [PyTorch](https://pytorch.org/)
- **ROCm**: Various OSS licenses - [AMD ROCm](https://rocm.docs.amd.com/)

**Acknowledgments:**
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) - Node-based AI workflow interface
- [AMD ROCm](https://rocm.docs.amd.com/) - Open source GPU computing platform  
- ROCm community for AMD GPU AI support

---

🔗 **Links:** [Docker Hub](https://hub.docker.com/r/corundex/comfyui-rocm) | [GitHub](https://github.com/corundex/comfyui-rocm) | [ComfyUI](https://github.com/comfyanonymous/ComfyUI)