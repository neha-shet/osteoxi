import os
import sys
import torch
import numpy as np
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.api import get_ensemble, get_multi_xai
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper, CLASS5_LABELS

img_path = r"dataset\ewings_sarcoma\IMG001599.png"
img = Image.open(img_path)
print(f"Loaded {img_path}, size: {img.size}")

# 1. Test Ensemble Prediction
ens = get_ensemble()
pred = ens.predict(img)
print("\n--- Ensemble Prediction ---")
print("Predicted Class:", pred.get("predicted_class"))
print("Confidence:", pred.get("confidence"))
print("Probabilities:", pred.get("probabilities"))

# 2. Test Canonical Model Logits
wrapper = Investigational5ClassModelWrapper(mode="canonical")
tensor = wrapper.preprocess_input(img)
with torch.no_grad():
    feat = wrapper.features(tensor)
    pooled = torch.flatten(wrapper.avgpool(feat), 1)
    logits = wrapper.canonical_head(pooled)[0].cpu().numpy()
    probs = torch.softmax(torch.tensor(logits), dim=0).numpy()

print("\n--- Canonical Model (Seed 42, Fold 0) ---")
for idx, name in enumerate(CLASS5_LABELS):
    print(f"  {name} ({idx}): logit={logits[idx]:.4f}, prob={probs[idx]:.4f}")

# 3. Test Multi-XAI on Predicted Class vs OSTEOSARCOMA vs EWING
multi_xai = get_multi_xai()

for target in ["EWING", "OSTEOSARCOMA"]:
    print(f"\n--- Multi-XAI for Target Class: {target} ---")
    res_gcam = multi_xai.explain(img, method="gradcam", target_class=target)
    res_gcpp = multi_xai.explain(img, method="gradcam++", target_class=target)
    
    # Analyze heatmap peak location
    cam_gcam = np.array(res_gcam["heatmap"], dtype=np.float32)
    cam_gcpp = np.array(res_gcpp["heatmap"], dtype=np.float32)
    
    y_gcam, x_gcam = np.unravel_index(np.argmax(cam_gcam), cam_gcam.shape)
    y_gcpp, x_gcpp = np.unravel_index(np.argmax(cam_gcpp), cam_gcpp.shape)
    
    h, w = cam_gcam.shape
    print(f"Grad-CAM shape: {cam_gcam.shape}, max at (x={x_gcam}, y={y_gcam}) -> rel_x={x_gcam/w:.2f}, rel_y={y_gcam/h:.2f}")
    print(f"Grad-CAM++ shape: {cam_gcpp.shape}, max at (x={x_gcpp}, y={y_gcpp}) -> rel_x={x_gcpp/w:.2f}, rel_y={y_gcpp/h:.2f}")

    # Check energy in tumor bounding box: [x: 417..710, y: 95..448] in 1242x958
    # Relative bbox: x in [0.336, 0.571], y in [0.098, 0.468]
    x1, x2 = int(0.336 * w), int(0.571 * w)
    y1, y2 = int(0.098 * h), int(0.468 * h)
    
    tumor_energy_gcam = np.sum(cam_gcam[y1:y2, x1:x2]) / (np.sum(cam_gcam) + 1e-12)
    tumor_energy_gcpp = np.sum(cam_gcpp[y1:y2, x1:x2]) / (np.sum(cam_gcpp) + 1e-12)
    print(f"  Grad-CAM energy in tumor bbox [y:{y1}..{y2}, x:{x1}..{x2}]: {tumor_energy_gcam*100:.1f}%")
    print(f"  Grad-CAM++ energy in tumor bbox: {tumor_energy_gcpp*100:.1f}%")
