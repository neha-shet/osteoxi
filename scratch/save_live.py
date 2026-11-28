import requests
import json
import base64
import os

with open(r"dataset\ewings_sarcoma\IMG001599.png", "rb") as f:
    files = {"file": ("IMG001599.png", f, "image/png")}
    resp = requests.post("http://127.0.0.1:8001/investigational/5class/compare", files=files)

data = resp.json()
print("Methods keys:", list(data.get("methods", {}).keys()))
for k, v in data.get("methods", {}).items():
    clean_k = k.replace("+", "p")
    ov = v.get("overlay_b64") or v.get("overlay_base64_png")
    if ov:
        ov_bytes = base64.b64decode(ov.split(",")[1])
        fname = os.path.join("scratch", f"live_{clean_k}.png")
        with open(fname, "wb") as out_f:
            out_f.write(ov_bytes)
        print("Saved:", fname)
