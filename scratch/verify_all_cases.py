import requests
import json
import base64
import os
import io
from PIL import Image
import numpy as np

def test_case(name, img_path):
    print(f"\n=======================================================")
    print(f"TESTING CLINICAL CASE: {name}")
    print(f"Path: {img_path}")
    print(f"=======================================================")
    
    if not os.path.exists(img_path):
        print(f"File not found: {img_path}")
        return

    # 1. Test Prediction
    with open(img_path, "rb") as f:
        resp = requests.post("http://127.0.0.1:8000/investigational/5class/predict", files={"file": (os.path.basename(img_path), f, "image/png")})
    
    if resp.status_code != 200:
        print(f"Predict Failed: {resp.status_code} - {resp.text}")
        return
        
    pred_data = resp.json()
    pred_class = pred_data.get("predicted_class")
    conf = pred_data.get("confidence")
    print(f"Predicted Class: {pred_class} (Confidence: {conf*100:.1f}%)")
    
    # 2. Test All 4 XAI Methods
    methods = ["gradcam", "gradcam++", "lime", "shap"]
    for m in methods:
        with open(img_path, "rb") as f:
            resp = requests.post(
                "http://127.0.0.1:8000/investigational/5class/explain",
                files={"file": (os.path.basename(img_path), f, "image/png")},
                data={"method": m, "alpha": "0.55"}
            )
        if resp.status_code != 200:
            print(f"  [{m}] Failed: {resp.status_code} - {resp.text}")
            continue
            
        data = resp.json()
        if data.get("status") == "normal_reassurance":
            print(f"  [{m}] Normal Reassurance: Heatmap suppressed as expected for physiological baseline.")
            continue
            
        overlay_b64 = data.get("overlay_b64", "")
        if not overlay_b64:
            print(f"  [{m}] No overlay returned!")
            continue
            
        raw_b64 = overlay_b64.split(",", 1)[1] if "," in overlay_b64 else overlay_b64
        overlay_im = Image.open(io.BytesIO(base64.b64decode(raw_b64)))
        arr = np.array(overlay_im)
        h, w = arr.shape[:2]
        
        # Warmth = R - B
        warmth = arr[:, :, 0].astype(float) - arr[:, :, 2].astype(float)
        y_max, x_max = np.unravel_index(np.argmax(warmth), warmth.shape)
        max_warmth = warmth[y_max, x_max]
        
        # Background warmth (at corners where background air is located)
        corner_warmth = [warmth[10, 10], warmth[10, w-10], warmth[h-10, 10], warmth[h-10, w-10]]
        avg_bg_warmth = np.mean(corner_warmth)
        
        print(f"  [{m:10s}] Peak: (x={x_max:3d}, y={y_max:3d}) [x={x_max/w:.2f}, y={y_max/h:.2f}] | Peak warmth: {max_warmth:.1f} | BG air warmth: {avg_bg_warmth:.1f} (Clean zero: {avg_bg_warmth < 5})")

def main():
    base_dir = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases"
    cases = [
        ("Benign NOF", os.path.join(base_dir, "benign_sample.png")),
        ("Osteosarcoma", os.path.join(base_dir, "osteosarcoma_sample.png")),
        ("Ewing Sarcoma", os.path.join(base_dir, "ewing_sample.jpg")),
        ("Chondrosarcoma", os.path.join(base_dir, "chondrosarcoma_sample.jpg")),
        ("Healthy Normal Bone", os.path.join(base_dir, "normal_sample.png")),
    ]
    for name, path in cases:
        test_case(name, path)

if __name__ == "__main__":
    main()
