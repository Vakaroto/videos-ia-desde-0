#!/bin/bash
# Voz (Qwen3-TTS), música (ACE-Step 1.5) y entrenamiento de LoRA (kohya sd-scripts), cada uno en su propio entorno.
# Uso: 03_voz_musica_lora.sh <voz|musica|lora> [carpeta base]. Necesita Python 3.11 para voz y lora.
set -e
B=${2:-$HOME/video-ia}; mkdir -p "$B"; cd "$B"; H=https://download.pytorch.org/whl
case "$1" in
voz)
  python3.11 -m venv voz-venv
  voz-venv/bin/pip install torch==2.8.0 torchaudio==2.8.0 --index-url $H/cu128     # x86_64; en GB10 usa cu130 sin fijar versión
  voz-venv/bin/pip install qwen-tts==0.1.1 soundfile huggingface_hub
  for m in Base VoiceDesign; do voz-venv/bin/python -c "from huggingface_hub import snapshot_download as s; s('Qwen/Qwen3-TTS-12Hz-1.7B-$m', local_dir='$B/tts/Qwen3-TTS-12Hz-1.7B-$m')"; done;;
musica)
  [ -d ACE-Step-1.5 ] || git clone https://github.com/ace-step/ACE-Step-1.5.git
  echo "Sigue el README de $B/ACE-Step-1.5 (instala sus propias versiones de torch). Modelo usado: acestep-v15-turbo.";;
lora)
  [ -d sd-scripts ] || git clone https://github.com/kohya-ss/sd-scripts.git
  python3.11 -m venv lora-venv
  lora-venv/bin/pip install torch==2.6.0 torchvision==0.21.0 --index-url $H/cu124
  cd sd-scripts && ../lora-venv/bin/pip install -r requirements.txt;;
*) echo "pon voz, musica o lora"; exit 1;;
esac
echo FIN
