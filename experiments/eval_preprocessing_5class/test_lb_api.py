import os
import io
import json
import requests
import numpy as np
from PIL import Image

def letterbox_pil(img: Image.Image, target_size: int = 224) -> Image.Image:
    w, h = img.size
    scale = target_size / max(w, h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = img.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new(img.mode, (target_size, target_size), 0)
    pad_x = (target_size - nw) // 2
    pad_y = (target_size - nh) // 2
    canvas.paste(resized, (pad_x, pad_y))
    return canvas

img_path = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\dataset\benign_bone_lesion\CASE-BEN-04.png"
raw_img = Image.open(img_path)
lb_img = letterbox_pil(raw_img)

buf = io.BytesIO()
lb_img.save(buf, format="PNG")
buf.seek(0)

url = "http://127.0.0.1:8001/investigational/5class/predict"
files = {"file": ("letterboxed.png", buf.getvalue(), "image/png")}
r = requests.post(url, files=files)

print("Status:", r.status_code)
if r.status_code == 200:
    res = r.json()
    print("Letterbox Pred:", res["predicted_class"], "Conf:", res["confidence"])
    print("Probs:", res["probabilities"])
else:
    print("Error:", r.text)
