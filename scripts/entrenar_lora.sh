#!/bin/bash
# LoRA de personaje sobre SDXL (receta usada: ~57 min en una RTX 3060 de 12 GB, 2080 pasos).
# Estructura: dataset/<nombre>/img/10_<trigger>/*.png + un .txt por imagen
# Uso: entrenar_lora.sh <nombre> <carpeta_dataset> <checkpoint_base.safetensors>   (desde la carpeta sd-scripts, venv activado)
set -e
NOM=$1; D=$2; BASE=$3; S=salida/$NOM; mkdir -p $S/logs
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
python sdxl_train_network.py --pretrained_model_name_or_path "$BASE" \
  --train_data_dir "$D/img" --output_dir $S --output_name "$NOM" --logging_dir $S/logs \
  --caption_extension .txt --resolution 1024,1024 --enable_bucket --min_bucket_reso 640 --max_bucket_reso 1536 --bucket_reso_steps 64 \
  --network_module networks.lora --network_dim 32 --network_alpha 16 --network_train_unet_only \
  --learning_rate 1e-4 --unet_lr 1e-4 --lr_scheduler cosine --lr_warmup_steps 100 \
  --optimizer_type AdamW8bit --train_batch_size 1 --max_train_epochs 8 --save_every_n_epochs 2 \
  --mixed_precision bf16 --save_precision fp16 --gradient_checkpointing --sdpa --no_half_vae \
  --cache_latents --cache_latents_to_disk --cache_text_encoder_outputs --seed 42 \
  --max_data_loader_n_workers 1 --persistent_data_loader_workers --save_model_as safetensors
