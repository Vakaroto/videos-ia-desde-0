#!/usr/bin/env python3
"""Genera los flujos de ComfyUI del curso (formato API) en ../flujos. Tomados de los scripts de producción.
Perfiles: gx10 (modelos fp16/bf16, mucha memoria) y rtx3060 (GGUF/fp8, 12 GB de VRAM)."""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "flujos")
def n(c, **i): return {"class_type": c, "inputs": i}
NEG = ("blurry, distorted face, morphing, melting, extra fingers, deformed hands, flickering, jitter, text, watermark, "
       "subtitles, camera shake, scene change, cut, fast motion")
UMT5 = {"gx10": "umt5_xxl_fp16.safetensors", "rtx3060": "umt5_xxl_fp8_e4m3fn_scaled.safetensors"}

def klein(p, refs=0, W=1344, H=768):
    unet = "flux-2-klein-4b.safetensors" if p == "gx10" else "flux-2-klein-4b-fp8.safetensors"
    g = {"1": n("UNETLoader", unet_name=unet, weight_dtype="default"),
         "2": n("CLIPLoader", clip_name="qwen_3_4b.safetensors", type="flux2", device="default"),
         "3": n("VAELoader", vae_name="flux2-vae.safetensors"),
         "6": n("CLIPTextEncode", text="A woman in her thirties with short black hair and a green wool sweater, sitting at a wooden kitchen table, soft morning window light, photorealistic cinematic film still, 35mm", clip=["2", 0]),
         "7": n("ConditioningZeroOut", conditioning=["6", 0])}
    pos, neg = ["6", 0], ["7", 0]
    for k in range(refs):
        g[f"r{k}"] = n("LoadImage", image=f"referencia_{k+1}.png")
        g[f"s{k}"] = n("ImageScaleToTotalPixels", image=[f"r{k}", 0], upscale_method="lanczos", megapixels=1.0, resolution_steps=16)
        g[f"e{k}"] = n("VAEEncode", pixels=[f"s{k}", 0], vae=["3", 0])
        g[f"p{k}"] = n("ReferenceLatent", conditioning=pos, latent=[f"e{k}", 0])
        g[f"n{k}"] = n("ReferenceLatent", conditioning=neg, latent=[f"e{k}", 0])
        pos, neg = [f"p{k}", 0], [f"n{k}", 0]
    g.update({"10": n("EmptyFlux2LatentImage", width=W, height=H, batch_size=1), "11": n("RandomNoise", noise_seed=11),
        "12": n("CFGGuider", model=["1", 0], positive=pos, negative=neg, cfg=1.0), "13": n("KSamplerSelect", sampler_name="euler"),
        "14": n("Flux2Scheduler", steps=4, width=W, height=H),
        "15": n("SamplerCustomAdvanced", noise=["11", 0], guider=["12", 0], sampler=["13", 0], sigmas=["14", 0], latent_image=["10", 0]),
        "16": n("VAEDecode", samples=["15", 0], vae=["3", 0]), "17": n("SaveImage", images=["16", 0], filename_prefix="curso/klein")})
    return g

def sdxl():
    return {"1": n("CheckpointLoaderSimple", ckpt_name="Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors"),
        "1b": n("LoraLoader", model=["1", 0], clip=["1", 1], lora_name="mi_personaje_v1.safetensors", strength_model=1.0, strength_clip=1.0),
        "2": n("CLIPTextEncode", text="mi_personaje woman, photorealistic cinematic film still, medium shot, kitchen, morning light", clip=["1b", 1]),
        "3": n("CLIPTextEncode", text="cartoon, anime, deformed anatomy, extra fingers, plastic skin, watermark, text, duplicated person", clip=["1b", 1]),
        "4": n("EmptyLatentImage", width=1344, height=768, batch_size=1),
        "5": n("KSampler", seed=1010, steps=32, cfg=5.0, sampler_name="dpmpp_2m", scheduler="karras", denoise=1.0, model=["1b", 0], positive=["2", 0], negative=["3", 0], latent_image=["4", 0]),
        "6": n("VAEDecode", samples=["5", 0], vae=["1", 2]), "7": n("SaveImage", images=["6", 0], filename_prefix="curso/sdxl")}

def wan(p, flf=False, W=832, H=480):
    g = {}
    for m, hl in (("h", "high"), ("l", "low")):
        g[m+"a"] = (n("UNETLoader", unet_name=f"wan2.2_i2v_{hl}_noise_14B_fp16.safetensors", weight_dtype="default") if p == "gx10"
                    else n("UnetLoaderGGUF", unet_name=f"Wan2.2-I2V-A14B-{hl.title()}Noise-Q4_K_M.gguf"))
        g[m+"b"] = n("LoraLoaderModelOnly", model=[m+"a", 0], lora_name=f"wan22_i2v_lightning_{hl}.safetensors", strength_model=1.0)
        g[m+"c"] = n("ModelSamplingSD3", model=[m+"b", 0], shift=5.0)
    g.update({"2": n("CLIPLoader", clip_name=UMT5[p], type="wan"), "3": n("VAELoader", vae_name="wan_2.1_vae.safetensors"),
        "4": n("LoadImage", image="inicio.png"), "5": n("ImageScale", image=["4", 0], upscale_method="lanczos", width=W, height=H, crop="center"),
        "6": n("CLIPTextEncode", text="she slowly turns her head toward the window and smiles slightly, photorealistic live-action cinematic footage, natural fluid motion, static camera", clip=["2", 0]),
        "7": n("CLIPTextEncode", text=NEG, clip=["2", 0])})
    cond = dict(positive=["6", 0], negative=["7", 0], vae=["3", 0], width=W, height=H, length=81, batch_size=1, start_image=["5", 0])
    if flf:
        g["4b"] = n("LoadImage", image="fin.png"); g["5b"] = n("ImageScale", image=["4b", 0], upscale_method="lanczos", width=W, height=H, crop="center")
        cond["end_image"] = ["5b", 0]
    g["8"] = n("WanFirstLastFrameToVideo" if flf else "WanImageToVideo", **cond)
    def k(model, add, lat, a, b, left):
        return n("KSamplerAdvanced", model=[model, 0], add_noise=add, noise_seed=51001, steps=4, cfg=1.0, sampler_name="euler", scheduler="simple",
                 positive=["8", 0], negative=["8", 1], latent_image=lat, start_at_step=a, end_at_step=b, return_with_leftover_noise=left)
    g.update({"9": k("hc", "enable", ["8", 2], 0, 2, "enable"), "10": k("lc", "disable", ["9", 0], 2, 10000, "disable"),
        "11": n("VAEDecode", samples=["10", 0], vae=["3", 0]),
        "12": n("CreateVideo", images=["11", 0], fps=16.0), "13": n("SaveVideo", video=["12", 0], filename_prefix="curso/wan", format="auto", codec="auto")})
    return g

def s2v(p, tramos=1, W=832, H=480):
    g = {"1": (n("UNETLoader", unet_name="wan2.2_s2v_14B_bf16.safetensors", weight_dtype="default") if p == "gx10"
               else n("UnetLoaderGGUF", unet_name="Wan2.2-S2V-14B-Q4_K_S.gguf")),
        "2": n("ModelSamplingSD3", model=["1", 0], shift=5.0),
        "3": n("CLIPLoader", clip_name=UMT5[p], type="wan"), "4": n("VAELoader", vae_name="wan_2.1_vae.safetensors"),
        "5": n("AudioEncoderLoader", audio_encoder_name="wav2vec2_large_english_fp16.safetensors"),
        "6": n("LoadAudio", audio="voz.wav"), "7": n("AudioEncoderEncode", audio_encoder=["5", 0], audio=["6", 0]),
        "8": n("LoadImage", image="inicio.png"), "9": n("ImageScale", image=["8", 0], upscale_method="lanczos", width=W, height=H, crop="center"),
        "10": n("CLIPTextEncode", text="the woman talks calmly to the camera, natural lip movement while speaking, stable face, static camera", clip=["3", 0]),
        "11": n("CLIPTextEncode", text=NEG + ", exaggerated expression", clip=["3", 0])}
    cfg, steps, smp = 4.0, 8, "euler"
    def k(c, seed): return n("KSampler", model=["2", 0], seed=seed, steps=steps, cfg=cfg, sampler_name=smp, scheduler="simple", positive=[c, 0], negative=[c, 1], latent_image=[c, 2], denoise=1.0)
    L = 77 if p == "gx10" else 57
    g["c0"] = n("WanSoundImageToVideo", positive=["10", 0], negative=["11", 0], vae=["4", 0], width=W, height=H, length=L, batch_size=1, audio_encoder_output=["7", 0], ref_image=["9", 0])
    g["k0"] = k("c0", 96); acc = ["k0", 0]
    for i in range(1, tramos):
        g[f"c{i}"] = n("WanSoundImageToVideoExtend", positive=["10", 0], negative=["11", 0], vae=["4", 0], length=L, video_latent=acc, audio_encoder_output=["7", 0], ref_image=["9", 0])
        g[f"k{i}"] = k(f"c{i}", 96 + i)
        g[f"j{i}"] = n("LatentConcat", samples1=acc, samples2=[f"k{i}", 0], dim="t"); acc = [f"j{i}", 0]
    g.update({"14": n("VAEDecode", samples=acc, vae=["4", 0]), "15": n("CreateVideo", images=["14", 0], fps=16.0, audio=["6", 0]),
              "16": n("SaveVideo", video=["15", 0], filename_prefix="curso/s2v", format="auto", codec="auto")})
    return g

F = {"01_imagen_klein_texto": lambda p: klein(p), "02_imagen_klein_referencias": lambda p: klein(p, 2),
     "04_video_wan_i2v": lambda p: wan(p), "05_video_wan_inicio_fin": lambda p: wan(p, True),
     "06_voz_labios_wan_s2v": lambda p: s2v(p), }
if __name__ == "__main__":
    for p in ("gx10", "rtx3060"):
        os.makedirs(f"{D}/{p}", exist_ok=True)
        todos = {k: f(p) for k, f in F.items()}
        todos["03_imagen_sdxl_lora"] = sdxl()
        todos["07_voz_labios_wan_s2v_largo"] = s2v(p, 3)
        for k, g in todos.items(): json.dump(g, open(f"{D}/{p}/{k}.json", "w"), indent=2, ensure_ascii=False)
        print(p, len(todos))
