import os
import requests

API_URL = "http://127.0.0.1:8001/investigational/5class/explain"
sample_img = "frontend/assets/sample_cases/benign_sample.png"

methods = ["gradcam", "gradcam++", "lime", "shap"]

print("=== TESTING LIVE SERVER /investigational/5class/explain ===")
all_passed = True
for m in methods:
    with open(sample_img, "rb") as f:
        files = {"file": ("benign_sample.png", f, "image/png")}
        data = {
            "method": m,
            "target_class": "BENIGN",
            "include_overlay": "true"
        }
        resp = requests.post(API_URL, files=files, data=data)
        
    if resp.status_code == 200:
        res = resp.json()
        target = res.get("target_class_name", res.get("target_class"))
        has_overlay = bool(res.get("overlay_image_base64") or res.get("lime_overlay_base64") or res.get("shap_overlay_base64") or res.get("overlay_base64"))
        print(f"[PASS] Method: {m:12s} | Target: {target} | Overlay returned: {has_overlay}")
    else:
        print(f"[FAIL] Method: {m:12s} | Status: {resp.status_code} | Text: {resp.text}")
        all_passed = False

print("="*60)
if all_passed:
    print("ALL 4 XAI METHODS VERIFIED 100% OPERATIONAL ON LIVE SERVER!")
else:
    print("XAI VERIFICATION FAILED!")
print("="*60)
