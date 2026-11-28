import numpy as np
from PIL import Image
from pathlib import Path
from backend.deep_backbone import DeepBackbone
from backend.radiomics_engine import RadiomicsEngine
from backend.hybrid_classifier import HybridClassifier
from backend.clinical_cases import ClinicalCaseLibrary

bb = DeepBackbone()
re = RadiomicsEngine()
clf = HybridClassifier()
lib = ClinicalCaseLibrary()

print("=== 1. USER UPLOADED TEST CASES ===")
test_cases = [
    (r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786877291928.jpg", "Osteosarcoma (Distal Humerus)"),
    (r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786875893749.jpg", "Osteosarcoma (Distal Femur)"),
    (r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786872963897.png", "Normal Healthy Forearm"),
]

for p, label in test_cases:
    with Image.open(p) as im:
        img_np = np.array(im.convert("L").resize((384, 384)), dtype=np.float32) / 255.0
    fwd = bb.forward(img_np)
    rad = re.extract_features(img_np)
    rad_v = re.vector_from_features(rad)
    pred = clf.predict(fwd["embedding"], rad_v, fwd_meta=fwd, rad_dict=rad)
    print(f"[{label:<30}] -> Pred: {pred['predicted_class']:<20} (Confidence: {pred['confidence']*100:.1f}%) | MSTS: {pred['msts_stage']}")

print("\n=== 2. CLINICAL BENCHMARK PRESET CASES ===")
for case in lib.cases:
    img_np = lib.render_case_image(case)
    fwd = bb.forward(img_np)
    rad = re.extract_features(img_np)
    rad_v = re.vector_from_features(rad)
    pred = clf.predict(fwd["embedding"], rad_v, fwd_meta=fwd, rad_dict=rad)
    print(f"[{case['id']:<12}] Ground Truth: {case['category']:<20} -> Pred: {pred['predicted_class']:<20} ({pred['confidence']*100:.1f}%)")
