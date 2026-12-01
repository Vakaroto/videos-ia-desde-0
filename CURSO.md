# Genera tus videos con IA desde 0

Curso práctico: imágenes, personajes con LoRA, animación, voz, labios, música y montaje, todo en equipos propios.
Los datos salen de dos equipos en producción: una **PC con RTX 3060** y una **GX10** (NVIDIA GB10).
Versiones y tiempos medidos en noviembre de 2026.

| Archivo o carpeta | Qué trae |
|---|---|
| `instalacion/` | Scripts de instalación, descarga de modelos, servicio y rutas |
| `flujos/rtx3060/` y `flujos/gx10/` | 7 flujos de ComfyUI por equipo |
| `scripts/` | Lanzar flujos, voz, música, LoRA y mezcla |
| `ejemplos/` | Resultados reales (`rtx3060/`) |
| `pantallas/` | Capturas de los flujos en ComfyUI |

**Ejemplos:** en la RTX 3060 se generó para este curso voz, imagen, animación y labios. De la GX10 se incluyen tiempos medidos y flujos, sin clips de ejemplo.

**Qué se comprobó:** los 14 flujos pasaron la revisión de nodos y modelos contra el ComfyUI de cada equipo, y los 17 enlaces de descarga respondieron. Los scripts de instalación se escribieron a partir de las instalaciones reales, pero **no se han probado en una máquina limpia**.

---

## Módulo 1. Cómo se arma un video

La IA no hace el video completo de una vez. Hace **clips de 3 a 6 segundos** que después se montan.

```text
Guion → Voces → Imagen de cada toma → Animación → Labios → Música y sonido → Montaje → Revisión → Publicación
 texto   Qwen3    SDXL+LoRA / Klein     Wan 2.2     Wan S2V      ACE-Step          ffmpeg
```

| Herramienta | Para qué | Licencia indicada en su página |
|---|---|---|
| ComfyUI | Motor de nodos que ejecuta todo lo visual | GPL-3.0 |
| FLUX.2 klein 4B | Imágenes rápidas (4 pasos) y edición con referencias | Apache 2.0 |
| SDXL Juggernaut XL v9 | Imagen realista con tu LoRA de personaje | CreativeML OpenRAIL-M |
| Wan 2.2 I2V 14B | Imagen → video | Apache 2.0 |
| Wan 2.2 S2V 14B | Imagen + voz → persona hablando | Apache 2.0 |
| Wan2.2-Lightning | LoRA que baja la animación a 4 pasos | Apache 2.0 |
| Qwen3-TTS 1.7B | Diseñar y clonar voces | Apache 2.0 |
| ACE-Step 1.5 | Música instrumental y ambiente | MIT |
| kohya sd-scripts | Entrenar LoRA | Revisar en su repositorio |
| ffmpeg | Cortar, unir, mezclar | Según compilación |

Las licencias cambian: revísalas antes de usar algo con fines comerciales.

---

## Módulo 2. El equipo

| | PC RTX 3060 | GX10 |
|---|---|---|
| GPU | RTX 3060, 12 GB de VRAM | NVIDIA GB10 |
| Memoria | 24 GB de RAM | 121 GB unificados |
| Arquitectura | x86_64 | arm64 |
| Sistema | Ubuntu 26.04 | Ubuntu 24.04 |
| Driver NVIDIA | 595.99 | 580.178 |
| ComfyUI | 0.35.0 | 0.45.0 |
| Python / PyTorch (ComfyUI) | 3.14 / 2.13 cu130 | 3.12 / 2.14 cu130 |
| Modelos de video | GGUF Q4 (comprimidos) | fp16 / bf16 (completos) |
| Descarga del curso | unos 62 GB | unos 128 GB |
| Mejor para | Imágenes, LoRA, voz, música, clips de acción | Labios (S2V) y clips en cantidad |

**Mínimo para empezar:** GPU NVIDIA de 12 GB, 24 GB de RAM (32 GB dan más margen) y 200 GB libres en SSD.
Con menos de 12 GB este curso no está probado.

### Limitantes reales
- **12 GB de VRAM:** hay que usar GGUF. Los dos modelos de Wan juntos llenan 24 GB de RAM, así que se libera memoria antes de cada clip.
- **Una sola tarea pesada a la vez** por GPU. Usa un archivo candado y colas.
- **GX10:** es arm64; algunas librerías no tienen paquete listo. Con PyTorch 2.14 hubo que arrancar con `TORCH_DISABLE_NATIVE_JIT=1`.
- **Duración:** Wan trabaja a 16 cuadros por segundo; 81 cuadros son 5 s. Hasta 97 (6 s) en un solo clip.
- **Resolución:** se genera a 832x480 o 480x832 y se escala al montar. 1024x576 tarda bastante más.
- **Calidad:** manos inventadas, caras que se deforman, objetos que aparecen y texto ilegible. Se corrige generando 2 semillas y revisando.

---

## Módulo 3. Instalación desde cero

### 3.1 Driver
En Ubuntu instala el driver recomendado, reinicia y comprueba:

```bash
sudo ubuntu-drivers install
```

```bash
nvidia-smi
```

La GX10 ya trae el driver de fábrica.

### 3.2 ComfyUI

```bash
bash instalacion/01_comfyui.sh
```

Descargas oficiales:
- ComfyUI: https://github.com/Comfy-Org/ComfyUI
- Nodo GGUF: https://github.com/city96/ComfyUI-GGUF
- Gestor de nodos: https://github.com/Comfy-Org/ComfyUI-Manager
- Opcionales: https://github.com/cubiq/ComfyUI_IPAdapter_plus y https://github.com/Fannovel16/comfyui_controlnet_aux

### 3.3 Modelos

```bash
bash instalacion/02_descargar_modelos.sh rtx3060
```

En una GX10 cambia `rtx3060` por `gx10`.

| Carpeta en `models/` | RTX 3060 | GX10 |
|---|---|---|
| `diffusion_models` | klein fp8 (4.1 GB), Wan I2V Q4_K_M ×2 (9.7 GB c/u), Wan S2V Q4_K_S (13 GB) | klein (7.8 GB), Wan I2V fp16 ×2 (28.6 GB c/u), Wan S2V bf16 (32.6 GB) |
| `text_encoders` | umt5 fp8 (6.7 GB), qwen_3_4b (8 GB) | umt5 fp16 (11.4 GB), qwen_3_4b |
| `vae` | wan_2.1_vae, flux2-vae | igual |
| `loras` | Lightning high y low (1.2 GB c/u) | igual |
| `audio_encoders` | wav2vec2 (0.6 GB) | igual |
| `checkpoints` | Juggernaut XL v9 (7.1 GB) | igual |

Origen de cada archivo (Hugging Face, sin cuenta al momento de comprobarlo):
`Comfy-Org/Wan_2.2_ComfyUI_Repackaged`, `Comfy-Org/Wan_2.1_ComfyUI_repackaged`, `Comfy-Org/flux2-klein`, `black-forest-labs/FLUX.2-klein-4B` y `-4b-fp8`, `QuantStack/Wan2.2-I2V-A14B-GGUF`, `QuantStack/Wan2.2-S2V-14B-GGUF`, `lightx2v/Wan2.2-Lightning`, `RunDiffusion/Juggernaut-XL-v9`.
La dirección es `https://huggingface.co/<repositorio>`. Para dibujo o caricatura se usa además `Lykon/dreamshaper-xl-v2-turbo`.

### 3.4 Arrancar y entrar

```bash
cd ~/video-ia/ComfyUI && venv/bin/python main.py --listen 127.0.0.1 --port 8188
```

Abre `http://127.0.0.1:8188`. Si el equipo está en otro cuarto, usa un túnel SSH desde tu computadora (cambia usuario y equipo):

```bash
ssh -N -L 8188:127.0.0.1:8188 usuario@mi-servidor.local
```

**No publiques el puerto de ComfyUI en internet:** no pide contraseña y ejecuta trabajos de cualquiera que llegue.

Como servicio: edita `instalacion/comfyui.service`, cópialo a `/etc/systemd/system/` y actívalo. En la PC, además, ComfyUI se enciende solo al llegar un trabajo y se apaga tras 20 minutos sin uso, para liberar la GPU.

### 3.5 Voz, música y LoRA
Cada herramienta va en **su propio entorno**; mezclarlas rompe versiones.

```bash
bash instalacion/03_voz_musica_lora.sh voz
```

```bash
bash instalacion/03_voz_musica_lora.sh musica
```

```bash
bash instalacion/03_voz_musica_lora.sh lora
```

Versiones usadas: voz con Python 3.11, torch 2.8 y qwen-tts 0.1.1; LoRA con Python 3.11, torch 2.6 cu124, diffusers 0.40.

---

## Módulo 4. Flujos de ComfyUI

Para abrir un flujo, **arrastra el `.json`** a la ventana de ComfyUI. Cambia el prompt y los archivos de entrada y pulsa **Ejecutar**.

| Flujo | Entrada | Salida |
|---|---|---|
| `01_imagen_klein_texto` | texto | imagen |
| `02_imagen_klein_referencias` | texto + 2 fotos de referencia | mismo personaje en escena nueva |
| `03_imagen_sdxl_lora` | texto + tu LoRA | personaje consistente |
| `04_video_wan_i2v` | 1 imagen | clip de 5 s |
| `05_video_wan_inicio_fin` | imagen inicial y final | clip con la acción exacta |
| `06_voz_labios_wan_s2v` | imagen + wav | persona hablando |
| `07_voz_labios_wan_s2v_largo` | imagen + wav largo | 3 tramos continuos |

En el flujo 03 cambia `mi_personaje_v1.safetensors` por tu archivo, y la palabra clave del prompt.

### 4.1 Klein (imagen)
```text
UNETLoader ─┐
CLIPLoader → CLIPTextEncode → ReferenceLatent (una por foto) → CFGGuider (cfg 1) ┐
VAELoader                                                    Flux2Scheduler 4 ───┴→ SamplerCustomAdvanced → VAEDecode → SaveImage
```

### 4.2 SDXL con LoRA
32 pasos, CFG 5, `dpmpp_2m` + `karras`, LoRA a 1.0, tamaños 1344x768 (horizontal) o 768x1344 (vertical).

### 4.3 Wan I2V en dos etapas
Dos modelos trabajan en relevo: **high noise** (pasos 0–2) decide movimiento y composición; **low noise** (pasos 2–4) pone detalle, manos y cara.

```json
{"class_type": "KSamplerAdvanced", "inputs": {
  "add_noise": "enable", "noise_seed": 51001, "steps": 4, "cfg": 1.0,
  "sampler_name": "euler", "scheduler": "simple",
  "start_at_step": 0, "end_at_step": 2, "return_with_leftover_noise": "enable"}}
```

- Cada modelo lleva su LoRA Lightning y `ModelSamplingSD3` con `shift 5`.
- Con **CFG 1 el prompt negativo no tiene efecto**: escribe en positivo lo que quieres.
- En RTX 3060 se cambia `UNETLoader` por `UnetLoaderGGUF`.

### 4.4 Inicio y fin (FLF)
Igual que el anterior con `WanFirstLastFrameToVideo`. Es la técnica principal: dibujas dónde empieza y dónde termina la acción, y Wan hace el camino.

### 4.5 Labios (S2V)
| Ajuste | GX10 | RTX 3060 |
|---|---|---|
| Modelo | S2V 14B bf16 | S2V Q4_K_S |
| Cuadros por tramo | 77 | 57 |
| Pasos / CFG | 8 / 4 | 8 / 4 |
| Muestreador / shift | euler / 5 | euler / 5 |

**Ejemplo real de error y arreglo (RTX 3060):**

| Intento | Ajustes | Imagen | Resultado |
|---|---|---|---|
| 1 (`clip_labios_832x480_57c`) | CFG 6, uni_pc, shift 8, voz sin silencio | plano medio | boca como mancha oscura y primer cuadro deforme |
| 2 (`clip_labios_v2_832x480_57c`) | CFG 4, euler, shift 5, 0.2 s de silencio antes | primer plano | boca natural; el primer cuadro sale con más contraste |

Se cambiaron ajustes y encuadre a la vez, así que no se sabe cuánto aportó cada uno. Los flujos del curso usan los ajustes del intento 2.

- El video dura lo que duran los cuadros generados. Calcula tramos para cubrir tu audio.
- Para audio largo: `WanSoundImageToVideoExtend` + `LatentConcat` (eje `t`) y una sola decodificación. No unas clips sueltos con fundido: se ve borroso.
- Rellena el wav con silencio: 0.5 s al inicio y 0.6 s al final. Si los primeros cuadros salen con mucho contraste, recorta 8.

### 4.6 Usar ComfyUI desde código
Todo lo anterior se puede lanzar sin abrir la ventana. ComfyUI recibe el flujo por `POST /prompt`, informa en `/history/<id>` y libera memoria con `POST /free`.

```bash
python3 scripts/lanzar.py flujos/rtx3060/04_video_wan_i2v.json --archivo 4.image=inicio.png --set 6.text="she looks up and smiles, static camera" --salida clips
```

```bash
curl -X POST http://127.0.0.1:8188/free -H "Content-Type: application/json" -d '{"unload_models":true,"free_memory":true}'
```

---

## Módulo 5. Personajes consistentes (LoRA)

Un **LoRA** es un archivo pequeño (unos 170 MB aquí) que enseña al modelo una cara, un físico y una ropa.

| Técnica | Cuándo |
|---|---|
| Solo prompt | Extras que salen una vez |
| Klein con referencias | Personaje en pocas tomas; también para fabricar el dataset |
| LoRA | Protagonistas que vuelven en cada episodio |

### Receta
1. **Ancla:** una imagen que defina al personaje. Apruébala antes de seguir.
2. **30 tomas** con Klein usando el ancla como referencia: retratos, perfiles, medio cuerpo, cuerpo entero; distintas luces y fondos.
3. **Revisión:** borra las que cambien cara, edad o ropa.
4. **Carpetas:**
```text
dataset/mi_personaje/img/10_mi_personaje woman/
    toma_01.png
    toma_01.txt
dataset/mi_personaje/eval/          ← 5 tomas que no se entrenan
```
5. **Texto de cada imagen:** palabra clave + la toma, **sin describir cara ni ropa**. Así quedan fijas en la palabra clave.
```text
mi_personaje woman, photorealistic cinematic film still, head and shoulders portrait, frontal, calm expression, soft overcast daylight, stone wall background
```
6. **Entrenar:**
```bash
bash ../scripts/entrenar_lora.sh mi_personaje_v1 ../dataset/mi_personaje ../Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors
```
Ajustes: `dim 32 / alpha 16`, solo UNet, `lr 1e-4` coseno, 8 épocas, AdamW8bit, 1024 px con buckets.
En la RTX 3060: **2080 pasos a 1.62 s = 56 minutos**.

7. **Probar:** misma frase con 4 semillas, en horizontal y vertical, y comparar contra el ancla.
8. Copia el `.safetensors` a `models/loras`.

### Fallos conocidos
- Dos atuendos bajo una misma palabra clave mezclan la ropa: usa una palabra por atuendo.
- Si casi todo el dataset es medio cuerpo, en cuerpo entero aparecen pantalones no pedidos: agrega tomas enteras o ponlo en el negativo.
- Un LoRA en plano de dos personas clona la cara: genera una persona por imagen y compón.
- Klein puede poner barba a mujeres si el prompt menciona barbas: no escribas la palabra.

---

## Módulo 6. Voz y música

### Voz
- **Diseñar** (VoiceDesign): describes la voz y generas una referencia, una sola vez.
- **Clonar** (Base): con esa referencia (`ref.wav` + `ref.txt`) generas todas las líneas, y suena igual en todo el video.

```bash
voz-venv/bin/python scripts/voz_ejemplo.py tts/Qwen3-TTS-12Hz-1.7B-VoiceDesign voz.wav "Hola. Hoy vas a crear tu primer video."
```

```bash
voz-venv/bin/python scripts/voz_clonar.py tts/Qwen3-TTS-12Hz-1.7B-Base ref.wav ref.txt linea.wav "Texto de la línea."
```

Clona solo tu voz o voces con permiso. Fija la semilla para poder repetir una toma.

### Música (ACE-Step)
```bash
ACESTEP=~/video-ia/ACE-Step-1.5 ~/video-ia/ACE-Step-1.5/.venv/bin/python scripts/musica.py musica 60 7101
```
La ruta del entorno depende de cómo lo instales según su README.

Medido en la RTX 3060 para 5 minutos de audio:

| Modelo | Generar | Cargar | VRAM máxima |
|---|---|---|---|
| v15-turbo | 77 s | 18 s | 9.0 GB |
| v15-xl-turbo (int8, con descarga a RAM) | 101 s | 52 s | 6.7 GB |

Genera 2 semillas y elige. Puede salir al máximo volumen y con siseo: se filtra y se baja al mezclar.

---

## Módulo 7. Tiempos medidos

| Tarea | RTX 3060 | GX10 |
|---|---|---|
| Imagen Klein | 14–28 s | 5–12 s |
| Imagen SDXL + LoRA (32 pasos) | 22 s | no medido |
| Clip 5 s, 832x480 / 480x832 | 353 s (promedio de 321 clips) | 121–123 s |
| Clip 6 s, 480x832 | 444 s | 143–154 s |
| Clip 5 s, 1024x576 | 593 s | no medido |
| Labios, 3.6 s, 480x832, 8 pasos | 810–860 s | — |
| Labios, 3.6 s, 12 / 16 pasos | 1228 / 1590 s | — |
| Labios, tramo de 5 s, 832x480, 8 pasos | — | unos 390 s |
| LoRA SDXL, 2080 pasos | 56 min | no medido |

Los promedios incluyen resoluciones y cargas de la producción real; tu equipo dará cifras distintas.

**Cálculo orientativo para un reel de 60 s** (12 clips × 2 semillas, solo animación): unas 2 h 20 min en la RTX 3060 y unos 50 min en la GX10. Con labios, súmale la fila correspondiente. Imágenes, revisión y correcciones van aparte, y suelen ser lo que más tiempo humano toma.

---

## Módulo 8. Tu primer video, paso a paso

1. **Guion** de 4 a 6 tomas. Por toma: quién, qué dice, qué hace y qué emoción.
2. **Voz** de cada línea. Su duración manda la duración del clip.
3. **Ancla** del personaje (flujo 01).
4. **Imagen de cada toma** usando el ancla (flujo 02). Para toma con acción, haz también la imagen final.
5. **Hoja de contacto:** mira todas juntas, caras ampliadas. Corrige antes de animar.
6. **Muestra:** anima una o dos tomas completas con voz. Si no convencen, ajusta antes de hacer el resto.
7. **Animar:** acción sin diálogo con flujo 05; habla con flujo 06.
8. **Revisar** cada clip en una tira de 9 cuadros:
```bash
ffmpeg -i clip.mp4 -vf "select='not(mod(n,10))',scale=320:-1,tile=3x3" -frames:v 1 tira.jpg
```
9. **Música** y ambiente.
10. **Montar:**
```bash
bash scripts/mezclar_video.sh lista.txt voz.wav musica.wav final.mp4
```
`voz.wav` es la pista completa de voz ya colocada en sus tiempos. Los clips de labios entran sin su audio.

---

## Módulo 9. Técnicas que hacen la diferencia

### Animación
- **Cada toma tiene una acción visible:** girar la cabeza, levantarse, tomar algo. Nadie hablando inmóvil todo el video.
- **Cortes normales** y un acercamiento lento de 3–6 %. Los barridos y transiciones entre imágenes muy distintas inventan manos y destellos.
- El **último cuadro** de un clip puede ser la imagen inicial del siguiente.
- La **imagen final manda** más que el texto: dibuja ahí la expresión exacta.
- No escribas «hands» si no hay manos en la imagen.
- Evita «exaggerated», «big smile» y similares. Mejor «natural, restrained, believable».
- Nunca rellenes con bucles ni reversa: genera el clip del largo que necesitas.

### Escala de emoción
| Nivel | Texto para el prompt |
|---|---|
| 1 escucha | neutral attentive face, tiny natural movements, soft blinks |
| 2 sutil | slight change of expression, eyes and brows only, mouth closed |
| 3 media | clear but natural expression, brows and eyes lead, small head movement |
| 4 marcada | visible emotion, natural not theatrical, head and shoulders move slightly |
| 5 pico | solo 1 a 3 veces por episodio, con imagen final dibujada |

### Sonido
| Pista | Nivel |
|---|---|
| Voz | −18 LUFS |
| Música | −32 LUFS, paso bajo 9 kHz |
| Ambiente | −30 LUFS |
| Final | −14 LUFS, pico ≤ −1 dB |

### Montaje
- Unifica formato antes de unir: mismo tamaño, 30 cuadros y color BT.709 de rango limitado. Si mezclas rangos, el color cambia a mitad del video.
- Para montajes con subtítulos animados se usa Remotion (https://www.remotion.dev); revisa su licencia.

---

## Módulo 10. Revisión antes de publicar
- [ ] Ningún clip repetido en bucle
- [ ] Sin brincos en las uniones del mismo personaje
- [ ] Manos, dientes y ojos revisados ampliados
- [ ] Ropa y objetos iguales entre tomas
- [ ] Nada fuera de época
- [ ] Volumen y pico medidos
- [ ] Subtítulos correctos
- [ ] Video completo visto de principio a fin
- [ ] Marcado como contenido hecho con IA donde la plataforma lo pida
- [ ] Subido primero como privado

---

## Módulo 11. Canales: un estilo por canal

| Canal | Estilo y formato | Qué lo sostiene |
|---|---|---|
| Esta es Palabra Viva | Bíblico realista y caricatura; diálogo 16:9 y reels 9:16 | LoRA por personaje, voces fijas, asesor de época |
| 3D Media Labs | Novela gráfica con personajes fijos | LoRA sobre DreamShaper, catálogo de gestos |
| NARROVERSO | Tecnología, cursos y relatos con presentador | Avatar con labios en pocas tomas, láminas |
| Sagas del Norte | Relatos vikingos | LoRA por personaje, narrador |
| Popol Vuh (demo) | Relato maya | LoRA mayas |
| NarroMusic | Música generada con IA | ACE-Step |

Para tu canal define antes del primer video: nicho, elenco, voz, paleta, formato, portada y frecuencia. Inspírate en otros, sin copiar guiones, personajes ni planos.

**Ahorro que crece:** guarda un catálogo de clips aprobados (personaje, ropa, encuadre, emoción, duración) y reutilízalos.

---

## Módulo 12. Problemas frecuentes

| Síntoma | Qué revisar |
|---|---|
| Se queda sin memoria | `/free` antes del clip, GGUF, cerrar otros programas que usen la GPU |
| «Value not in list» | El archivo no está en la carpeta o tiene otro nombre |
| Falta un nodo | Instálalo con el gestor y reinicia ComfyUI |
| El trabajo desaparece | ComfyUI se reinició: mira el registro, suele ser RAM |
| Cara deformada al final | Usa inicio y fin, acorta el clip, cambia semilla |
| Boca borrosa | Usa S2V y plano más cercano |
| Personaje distinto | LoRA o referencias; mismo texto fijo |
| Error de triton en GX10 | `TORCH_DISABLE_NATIVE_JIT=1` |

## Seguridad
- Claves y contraseñas en un archivo `.env` fuera del repositorio; nunca en flujos ni scripts.
- Antes de compartir un flujo o un PNG de ComfyUI, recuerda que **guarda dentro el prompt y los nombres de archivo**.
- Instala nodos solo de repositorios que hayas revisado: ejecutan código en tu equipo.
