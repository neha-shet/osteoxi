import os, sys, numpy as np
from PIL import Image
sys.path.insert(0, 'backend')
from deep_backbone import DeepBackbone
from preprocessing import preprocess_xray_tensor, unpad_cam_to_original

img_path = r'C:\Users\motilal\.gemini\antigravity-ide\brain\5b570eda-bfd8-42ab-aaf8-5ad30c96438f\.user_uploaded\media_1786972295183.png'
im = Image.open(img_path).convert('L')
img_np = np.array(im, dtype=np.float32) / 255.0

bb = DeepBackbone()
tensor, padded_np, meta = preprocess_xray_tensor(img_np, target_size=224, device=bb.device)

classes = ['Osteosarcoma', 'Ewings Sarcoma', 'Chondrosarcoma', 'Benign Bone Lesion', 'Normal Bone']

print("--- CAM ATTRIBUTION ACROSS ALL 5 CLASSES ---")
for cls_idx, cls_name in enumerate(classes):
    cam_res = bb.gradcam_pp.generate(tensor, target_class=cls_idx, orig_size=(224, 224))
    cam_pp = unpad_cam_to_original(cam_res['grad_cam_pp'], meta)
    max_y, max_x = np.unravel_index(np.argmax(cam_pp), cam_pp.shape)
    # Lesion region is y: 500..800, x: 140..350
    lesion_energy = float(np.mean(cam_pp[500:800, 140:350]))
    shaft_energy = float(np.mean(cam_pp[500:800, 350:520]))
    print(f"Class {cls_idx} [{cls_name:<18}]: Max=(y={max_y}, x={max_x}) | Lesion Area Activation={lesion_energy:.3f} | Shaft Area Activation={shaft_energy:.3f}")
