#!/bin/bash
# Instala ComfyUI en Ubuntu con GPU NVIDIA. Revisa antes el driver con: nvidia-smi
# Uso: 01_comfyui.sh <carpeta>   (por defecto ~/video-ia)
set -e
BASE=${1:-$HOME/video-ia}; mkdir -p "$BASE" && cd "$BASE"
sudo apt update && sudo apt install -y git ffmpeg python3-venv python3-pip sox
[ -d ComfyUI ] || git clone https://github.com/Comfy-Org/ComfyUI.git
cd ComfyUI
[ -d venv ] || python3 -m venv venv
venv/bin/pip install --upgrade pip
# CUDA 13.0: la versión usada en la RTX 3060 (x86_64) y en la GB10 (arm64)
venv/bin/pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu130
venv/bin/pip install -r requirements.txt
# Nodo para modelos GGUF (obligatorio con 12 GB de VRAM) y gestor de nodos
cd custom_nodes
[ -d ComfyUI-GGUF ] || git clone https://github.com/city96/ComfyUI-GGUF.git
[ -d ComfyUI-Manager ] || git clone https://github.com/Comfy-Org/ComfyUI-Manager.git
../venv/bin/pip install -r ComfyUI-GGUF/requirements.txt -r ComfyUI-Manager/requirements.txt
../venv/bin/python -c "import torch;print('torch',torch.__version__,'cuda',torch.cuda.is_available())"
echo "Listo. Arranca con: cd $BASE/ComfyUI && venv/bin/python main.py --listen 127.0.0.1 --port 8188"
