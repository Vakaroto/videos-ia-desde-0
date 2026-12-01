#!/usr/bin/env python3
"""Envía un flujo API a ComfyUI, sube sus archivos, espera y descarga el resultado. Solo librería estándar.
Uso: lanzar.py flujo.json [--url http://127.0.0.1:8188] [--set 6.text="..."] [--archivo 4.image=foto.png] [--salida carpeta]"""
import argparse, json, os, sys, time, uuid, urllib.request, urllib.parse

ap = argparse.ArgumentParser()
ap.add_argument("flujo"); ap.add_argument("--url", default="http://127.0.0.1:8188")
ap.add_argument("--set", action="append", default=[]); ap.add_argument("--archivo", action="append", default=[])
ap.add_argument("--salida", default="salida")
a = ap.parse_args(); g = json.load(open(a.flujo))

def pedir(ruta, datos=None, cabeceras=None, crudo=False):
    r = urllib.request.Request(a.url + ruta, data=datos, headers=cabeceras or {})
    b = urllib.request.urlopen(r, timeout=180).read()
    return b if crudo else (json.loads(b) if b.strip() else {})

def subir(ruta):
    lim = uuid.uuid4().hex; nombre = os.path.basename(ruta)
    cuerpo = (f"--{lim}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{nombre}\"\r\n"
              "Content-Type: application/octet-stream\r\n\r\n").encode() + open(ruta, "rb").read() + \
             f"\r\n--{lim}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{lim}--\r\n".encode()
    return pedir("/upload/image", cuerpo, {"Content-Type": f"multipart/form-data; boundary={lim}"})["name"]

for x in a.set:
    k, v = x.split("=", 1); n, campo = k.split(".")
    viejo = g[n]["inputs"][campo]
    g[n]["inputs"][campo] = type(viejo)(v) if isinstance(viejo, (int, float)) else v
for x in a.archivo:
    k, v = x.split("=", 1); n, campo = k.split("."); g[n]["inputs"][campo] = subir(v)

t0 = time.time()
try:
    pid = pedir("/prompt", json.dumps({"prompt": g}).encode(), {"Content-Type": "application/json"})["prompt_id"]
except urllib.error.HTTPError as e:
    sys.exit("Flujo rechazado: " + e.read().decode()[:2000])
print("en cola", pid, flush=True)
while pid not in (h := pedir("/history/" + pid)):
    time.sleep(5)
if h[pid]["status"]["status_str"] == "error":
    sys.exit("ERROR " + json.dumps(h[pid]["status"])[:2000])
os.makedirs(a.salida, exist_ok=True)
for nodo in h[pid]["outputs"].values():
    for lista in nodo.values():
        for f in lista if isinstance(lista, list) else []:
            if isinstance(f, dict) and "filename" in f:
                datos = pedir("/view?" + urllib.parse.urlencode(f), crudo=True)
                open(os.path.join(a.salida, f["filename"]), "wb").write(datos)
                print("guardado", os.path.join(a.salida, f["filename"]))
print(f"OK en {time.time() - t0:.0f} s")
