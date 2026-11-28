import os
import io
import json
import requests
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

img_path = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\dataset\benign_bone_lesion\IMG000257.png"
raw_img = Image.open(img_path)
print("Image size:", raw_img.size, "Aspect ratio:", round(raw_img.size[0]/raw_img.size[1], 2))

url = "http://127.0.0.1:8001/investigational/5class/predict"

# 1. Baseline
buf_base = io.BytesIO()
raw_img.save(buf_base, format="PNG")
buf_base.seek(0)
r_base = requests.post(url, files={"file": ("raw.png", buf_base.getvalue(), "image/png")})
res_base = r_base.json()

# 2. Letterbox
lb_img = letterbox_pil(raw_img)
buf_lb = io.BytesIO()
lb_img.save(buf_lb, format="PNG")
buf_lb.seek(0)
r_lb = requests.post(url, files={"file": ("lb.png", buf_lb.getvalue(), "image/png")})
res_lb = r_lb.json()

print("BASELINE Pred :", res_base.get("predicted_class"), "Conf:", round(res_base.get("confidence", 0), 4), res_base.get("probabilities"))
print("LETTERBOX Pred:", res_lb.get("predicted_class"), "Conf:", round(res_lb.get("confidence", 0), 4), res_lb.get("probabilities"))
