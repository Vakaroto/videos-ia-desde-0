#!/usr/bin/env python3
"""Revisa flujos API contra un ComfyUI encendido, sin generar nada. Uso: validar_flujos.py <url> <carpeta>"""
import json, sys, glob, urllib.request
info = json.load(urllib.request.urlopen(sys.argv[1] + "/object_info", timeout=60))
VAR = {"image", "audio", "lora_name"}   # archivos que pone cada quien
for f in sorted(glob.glob(sys.argv[2] + "/*.json")):
    g = json.load(open(f)); err = []
    for i, x in g.items():
        c = x["class_type"]
        if c not in info: err.append(f"falta nodo {c}"); continue
        spec = {**info[c]["input"].get("required", {}), **info[c]["input"].get("optional", {})}
        for k in info[c]["input"].get("required", {}):
            if k not in x["inputs"]: err.append(f"{c}: falta '{k}'")
        for k, v in x["inputs"].items():
            if k not in spec: err.append(f"{c}: sobra '{k}'"); continue
            t = spec[k][0]; opts = t if isinstance(t, list) else (spec[k][1].get("options") if t == "COMBO" else None)
            if opts is not None and not isinstance(v, list) and v not in opts and k not in VAR: err.append(f"{c}.{k}: no está '{v}'")
    print(f.split("/")[-1], "OK" if not err else err)
