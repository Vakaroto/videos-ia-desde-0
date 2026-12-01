#!/usr/bin/env python3
"""Clona una voz de referencia (con permiso de su dueño) con Qwen3-TTS Base.
Uso: voz_clonar.py <modelo_Base> <ref.wav> <ref.txt> <salida.wav> "<texto>" """
import sys, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
modelo, ref, txt, salida, texto = sys.argv[1:6]
m = Qwen3TTSModel.from_pretrained(modelo, device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")
p = m.create_voice_clone_prompt(ref_audio=ref, ref_text=open(txt).read().strip(), x_vector_only_mode=False)
torch.manual_seed(1234)
w, sr = m.generate_voice_clone(text=texto, language="Spanish", voice_clone_prompt=p)
sf.write(salida, w[0], sr); print(f"OK {len(w[0])/sr:.2f} s")
