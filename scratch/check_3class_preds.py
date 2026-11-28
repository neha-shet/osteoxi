import os, sys
import torch
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from backend.models import BoneTumorModel, get_model

model_3class = get_model()
print("3-Class Model loaded:", type(model_3class))

latest_media = [
    'scratch/user_osteo_fig1_card.png',
    'scratch/user_osteo_lat_card.png',
    'scratch/user_ewing_femur_card.png',
    'scratch/user_ewing_humerus_card.png',
    'scratch/user_chondro_hip_card.png',
    'frontend/assets/sample_cases/osteosarcoma_sample.png',
    'frontend/assets/sample_cases/ewing_sample.jpg',
    'frontend/assets/sample_cases/chondrosarcoma_sample.jpg',
    'frontend/assets/sample_cases/benign_sample.png',
    'frontend/assets/sample_cases/normal_sample.png'
]

for img_p in latest_media:
    if not os.path.exists(img_p):
        continue
    img = Image.open(img_p)
    res = model_3class.predict(img)
    pred = res.get("prediction")
    conf = res.get("confidence")
    probs = res.get("probabilities", {})
    probs_fmt = {k: round(v * 100, 1) for k, v in probs.items()}
    print(f"{os.path.basename(img_p):35} -> {pred:12} ({conf*100:5.1f}%) | {probs_fmt}")
