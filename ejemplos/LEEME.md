# Ejemplos

## rtx3060 (generados para el curso)
| Archivo | Flujo | Tiempo |
|---|---|---|
| `voz.wav` | voz diseñada con Qwen3-TTS, 3.2 s | 3 s de generación, sin contar la carga |
| `inicio.png` | 01 imagen | 15 s |
| `clip_i2v_832x480_81c.mp4` | 04, desde `inicio.png` | 350 s |
| `clip_labios_832x480_57c.mp4` | labios, intento **fallido** | 806 s |
| `inicio_cerca.png` | 01 imagen, primer plano | 15 s |
| `clip_labios_v2_832x480_57c.mp4` | 06 corregido, con `voz_pad.wav` | 810 s |

Las dos imágenes son personas distintas: se generaron solo con texto. Para mantener la misma cara usa referencias o un LoRA.
