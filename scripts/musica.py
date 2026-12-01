#!/usr/bin/env python3
"""Música instrumental con ACE-Step 1.5. Uso: ACESTEP=<repo> musica.py <carpeta_salida> <segundos> <semilla>"""
import os, sys
REPO = os.path.expanduser(os.environ.get("ACESTEP", "~/video-ia/ACE-Step-1.5")); sys.path.insert(0, REPO)
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music
out, dur, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True)
dit = AceStepHandler()
st, ok = dit.initialize_service(project_root=REPO, config_path="acestep-v15-turbo", device="auto", offload_to_cpu=True, offload_dit_to_cpu=False, quantization=None)
if not ok: sys.exit(st)
p = GenerationParams(task_type="text2music", thinking=False, lyrics="[instrumental]", bpm=64, keyscale="C major", vocal_language="en",
    caption="Gentle emotional instrumental, soft felt piano, warm string pad, calm and hopeful, slow tempo, no drums, no vocals",
    duration=dur, inference_steps=8, guidance_scale=1.0, seed=seed)
r = generate_music(dit, LLMHandler(), params=p, config=GenerationConfig(batch_size=1, audio_format="wav"), save_dir=out)
print(r.audios[0]["path"] if r.audios else r.status_message)
