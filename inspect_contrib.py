import numpy as np
from PIL import Image
from backend.deep_backbone import DeepBackbone
from backend.radiomics_engine import RadiomicsEngine
from backend.hybrid_classifier import HybridClassifier

img_path = r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786877291928.jpg"
im = Image.open(img_path).convert("L")
img_np = np.array(im, dtype=np.float32) / 255.0

bb = DeepBackbone()
re = RadiomicsEngine()
clf = HybridClassifier()

fwd = bb.forward(img_np)
rad = re.extract_features(img_np)
rad_v = re.vector_from_features(rad)

rad_norm = np.clip((rad_v - clf.rad_means) / (clf.rad_stds + 1e-6), -4.0, 4.0)

print("--- RADIOMICS NORMAL LOGIT CONTRIBUTIONS ---")
for idx, name in enumerate(re.feature_names):
    norm_contrib = clf.rad_head_weights[4, idx] * rad_norm[idx]
    os_contrib = clf.rad_head_weights[0, idx] * rad_norm[idx]
    print(f"{idx:2d} {name:<32}: val={rad_v[idx]:.3f}, norm={rad_norm[idx]:+.2f} | Normal contrib={norm_contrib:+.2f} | OS contrib={os_contrib:+.2f}")
