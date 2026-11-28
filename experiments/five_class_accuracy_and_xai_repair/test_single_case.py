import os
import sys
import time
import json
import numpy as np
from PIL import Image

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

t0 = time.time()
print("[Test] Importing torch and backend modules...", flush=True)
import torch
import torchvision.transforms as T
from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, ModelWrapper
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM, CorrectedGradCAMPlusPlus
print(f"[Test] Modules imported in {time.time()-t0:.2f}s", flush=True)

t1 = time.time()
print("[Test] Initializing ensemble...", flush=True)
ensemble = Investigational5ClassEnsemble()
print(f"[Test] Ensemble loaded in {time.time()-t1:.2f}s", flush=True)

# Test 1 prediction
gt_path = os.path.join(PROJECT_ROOT, "dataset", "ground_truth_annotations.json")
with open(gt_path, "r", encoding="utf-8") as f:
    gt_data = json.load(f)

first_key = list(gt_data.keys())[0] # "chondrosarcoma/IMG000001.png"
img_path = os.path.join(PROJECT_ROOT, "dataset", first_key)
img = Image.open(img_path).convert("RGB")

t2 = time.time()
res = ensemble.predict(img)
print(f"[Test] Prediction for {first_key}: {res['predicted_class']} ({res['confidence']:.4f}) in {time.time()-t2:.2f}s", flush=True)
