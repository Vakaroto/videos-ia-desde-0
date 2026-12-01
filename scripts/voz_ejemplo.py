#!/usr/bin/env python3
"""Diseña una voz desde una descripción (Qwen3-TTS VoiceDesign) y guarda un wav.
Uso: voz_ejemplo.py <carpeta_del_modelo> <salida.wav> "<texto>" """
import sys, time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
modelo, salida, texto = sys.argv[1:4]
m = Qwen3TTSModel.from_pretrained(modelo, device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")
torch.manual_seed(52101); t0 = time.time()
w, sr = m.generate_voice_design(text=texto, language="Spanish",
    instruct="A woman in her thirties with a warm, calm voice. Neutral Mexican Spanish, clear diction, natural pauses, never theatrical.")
sf.write(salida, w[0], sr)
print(f"OK {len(w[0])/sr:.2f} s de audio en {time.time()-t0:.0f} s")
