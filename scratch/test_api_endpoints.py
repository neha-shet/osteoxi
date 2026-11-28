import requests
import os
from PIL import Image
import io
from skimage import data

BASE_URL = "http://127.0.0.1:8001"

print("--- Testing /health ---")
r = requests.get(f"{BASE_URL}/investigational/5class/health")
print("Health Status:", r.status_code, r.json().get("status"))

print("\n--- Testing OOD Rejection via API ---")
# Send grayscale astronaut
buf = io.BytesIO()
Image.fromarray(data.astronaut()).convert('L').save(buf, format="PNG")
buf.seek(0)
r_ood = requests.post(
    f"{BASE_URL}/investigational/5class/predict",
    files={"file": ("astronaut_gray.png", buf.getvalue(), "image/png")}
)
print("OOD Rejection HTTP Status:", r_ood.status_code)
print("OOD Detail:", r_ood.json().get("detail", {}).get("error_code"), "-", r_ood.json().get("detail", {}).get("message"))
assert r_ood.status_code == 400, "FAIL: OOD was not rejected by API!"

print("\n--- Testing Normal Radiograph via API ---")
normal_path = "dataset/normal_bone/IMG001869.png"
with open(normal_path, "rb") as f:
    r_norm = requests.post(
        f"{BASE_URL}/investigational/5class/predict",
        files={"file": ("IMG001869.png", f, "image/png")}
    )
print("Normal HTTP Status:", r_norm.status_code)
res_n = r_norm.json()
print(f"Normal Prediction: {res_n.get('predicted_class')} (Confidence: {res_n.get('confidence')*100:.1f}%)")
assert res_n.get('predicted_class') == "NORMAL", "FAIL: Normal bone did not predict NORMAL!"

print("\n--- Testing User Ewing Knee via API ---")
user_ewing = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357306609.jpg"
with open(user_ewing, "rb") as f:
    r_ewing = requests.post(
        f"{BASE_URL}/investigational/5class/predict",
        files={"file": ("ewing.jpg", f, "image/jpeg")}
    )
print("Ewing HTTP Status:", r_ewing.status_code)
res_e = r_ewing.json()
print(f"Ewing Prediction: {res_e.get('predicted_class')} (Confidence: {res_e.get('confidence')*100:.1f}%)")
assert res_e.get('predicted_class') == "EWING", "FAIL: Ewing did not predict EWING!"

print("\n--- Testing User Chondrosarcoma via API ---")
user_chondro = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1790357473466.jpg"
with open(user_chondro, "rb") as f:
    r_chondro = requests.post(
        f"{BASE_URL}/investigational/5class/predict",
        files={"file": ("chondro.jpg", f, "image/jpeg")}
    )
print("Chondrosarcoma HTTP Status:", r_chondro.status_code)
res_c = r_chondro.json()
print(f"Chondrosarcoma Prediction: {res_c.get('predicted_class')} (Confidence: {res_c.get('confidence')*100:.1f}%)")
assert res_c.get('predicted_class') == "CHONDROSARCOMA", "FAIL: Chondrosarcoma did not predict CHONDROSARCOMA!"

print("\n--- Testing Grad-CAM Explanation via API ---")
with open(user_ewing, "rb") as f:
    r_xai = requests.post(
        f"{BASE_URL}/investigational/5class/explain",
        files={"file": ("ewing.jpg", f, "image/jpeg")},
        data={"target_class": "EWING", "mode": "ensemble", "include_overlay": "true"}
    )
print("Grad-CAM HTTP Status:", r_xai.status_code)
res_x = r_xai.json()
print("Grad-CAM Overlay Base64 length:", len(res_x.get("overlay_base64_png", "") or ""))
print("Grad-CAM Stats:", res_x.get("cam_statistics"))
assert res_x.get("overlay_base64_png") is not None, "FAIL: Grad-CAM overlay missing!"

print("\nALL API ENDPOINTS VALIDATED AND PASSING 100%!")
