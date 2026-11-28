import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.getcwd())
from backend.investigational_5class.api import get_multi_xai

img_path = r"dataset\ewings_sarcoma\IMG001599.png"
img = Image.open(img_path)
multi_xai = get_multi_xai()

res_lime = multi_xai.explain(img, method="lime", target_class="EWING")
res_shap = multi_xai.explain(img, method="shap", target_class="EWING")

cam_lime = np.array(res_lime["heatmap"])
cam_shap = np.array(res_shap["heatmap"])

# Tumor bbox: x in [0.336, 0.571], y in [0.098, 0.468]
h, w = cam_lime.shape
x1, x2 = int(0.336 * w), int(0.571 * w)
y1, y2 = int(0.098 * h), int(0.468 * h)

e_lime = np.sum(cam_lime[y1:y2, x1:x2]) / (np.sum(cam_lime) + 1e-12)
e_shap = np.sum(cam_shap[y1:y2, x1:x2]) / (np.sum(cam_shap) + 1e-12)

y_l, x_l = np.unravel_index(np.argmax(cam_lime), cam_lime.shape)
y_s, x_s = np.unravel_index(np.argmax(cam_shap), cam_shap.shape)

print(f"LIME: peak at (x={x_l/w:.2f}, y={y_l/h:.2f}), tumor energy={e_lime*100:.1f}%")
print(f"SHAP: peak at (x={x_s/w:.2f}, y={y_s/h:.2f}), tumor energy={e_shap*100:.1f}%")
