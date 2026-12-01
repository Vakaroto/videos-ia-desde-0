#!/bin/bash
# Descarga los modelos desde Hugging Face. Reanuda si se corta.
# Uso: 02_descargar_modelos.sh <rtx3060|gx10> [carpeta de ComfyUI]
set -e
P=${1:?pon rtx3060 o gx10}; M=${2:-$HOME/video-ia/ComfyUI}/models; H=https://huggingface.co
W22=$H/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files
W21=$H/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files
K=$H/Comfy-Org/flux2-klein/resolve/main/split_files
L=$H/lightx2v/Wan2.2-Lightning/resolve/main/Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1
baja(){ mkdir -p "$M/$1"; f="$M/$1/${3:-$(basename "$2")}"; [ -f "$f" ] && { echo "ya está $f"; return; }
  curl -fL --retry 20 --retry-delay 15 -C - -o "$f.part" "$2" && mv "$f.part" "$f"; }
# Comunes
baja text_encoders $K/text_encoders/qwen_3_4b.safetensors
baja vae $K/vae/flux2-vae.safetensors
baja vae $W21/vae/wan_2.1_vae.safetensors
baja audio_encoders $W22/audio_encoders/wav2vec2_large_english_fp16.safetensors
baja loras $L/high_noise_model.safetensors wan22_i2v_lightning_high.safetensors
baja loras $L/low_noise_model.safetensors wan22_i2v_lightning_low.safetensors
baja checkpoints $H/RunDiffusion/Juggernaut-XL-v9/resolve/main/Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors
if [ "$P" = gx10 ]; then
  baja diffusion_models $H/black-forest-labs/FLUX.2-klein-4B/resolve/main/flux-2-klein-4b.safetensors
  baja text_encoders $W21/text_encoders/umt5_xxl_fp16.safetensors
  baja diffusion_models $W22/diffusion_models/wan2.2_i2v_high_noise_14B_fp16.safetensors
  baja diffusion_models $W22/diffusion_models/wan2.2_i2v_low_noise_14B_fp16.safetensors
  baja diffusion_models $W22/diffusion_models/wan2.2_s2v_14B_bf16.safetensors
else
  baja diffusion_models $H/black-forest-labs/FLUX.2-klein-4b-fp8/resolve/main/flux-2-klein-4b-fp8.safetensors
  baja text_encoders $W21/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
  G=$H/QuantStack/Wan2.2-I2V-A14B-GGUF/resolve/main
  baja diffusion_models $G/HighNoise/Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf
  baja diffusion_models $G/LowNoise/Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf
  baja diffusion_models $H/QuantStack/Wan2.2-S2V-14B-GGUF/resolve/main/Wan2.2-S2V-14B-Q4_K_S.gguf
fi
du -sh "$M"; echo FIN
