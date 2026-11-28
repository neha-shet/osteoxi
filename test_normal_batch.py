import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, "backend")
from deep_backbone import DeepBackbone
from radiomics_engine import RadiomicsEngine
from hybrid_classifier import HybridClassifier
from preprocessing import letterbox_image

bb = DeepBackbone()
re = RadiomicsEngine()
hc = HybridClassifier()

def test_folder(folder_name, expected_class, max_n=20):
    folder = os.path.join("dataset", folder_name)
    if not os.path.exists(folder):
        return
    files = [f for f in os.listdir(folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))][:max_n]
    correct = 0
    total = len(files)
    print(f"\n--- Testing {folder_name} (Expected: {expected_class}, N={total}) ---")
    for f in files:
        path = os.path.join(folder, f)
        with Image.open(path) as im:
            padded_np, _ = letterbox_image(im, target_size=224)
        fwd = bb.forward(padded_np)
        rad = re.extract_features(padded_np)
        vec = re.vector_from_features(rad)
        pred = hc.predict(fwd["embedding"], vec, fwd_meta=fwd, rad_dict=rad)
        
        is_match = (pred["predicted_class"] == expected_class) if expected_class == "Normal Bone" else (pred["predicted_class"] != "Normal Bone")
        if is_match:
            correct += 1
        print(f"[{f[:22]:<22}] deep_tumor_prob={fwd['binary_probabilities'][1]:.3f} | pred={pred['predicted_class']:<20} | conf={pred['confidence']:.3f} | {'OK' if is_match else 'FAIL'}")
    print(f"Accuracy: {correct}/{total} ({correct/total*100:.1f}%)")

if __name__ == "__main__":
    test_folder("normal_bone", "Normal Bone", 20)
    test_folder("osteosarcoma", "Osteosarcoma", 20)
