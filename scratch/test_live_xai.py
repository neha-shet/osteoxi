import requests
import json
import base64
import os
import io
from PIL import Image
import numpy as np

def run_test():
    img_path = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\benign_sample.png"
    methods = ["gradcam", "gradcam++", "lime", "shap"]
    
    for m in methods:
        print(f"\n==========================================")
        print(f"Testing live API endpoint for method: {m}")
        print(f"==========================================")
        
        with open(img_path, "rb") as f:
            files = {"file": ("benign_sample.png", f, "image/png")}
            data = {"method": m, "alpha": "0.55"}
            
            resp = requests.post("http://127.0.0.1:8000/investigational/5class/explain", files=files, data=data, timeout=60)
            
        print(f"HTTP Status: {resp.status_code}")
        if resp.status_code != 200:
            print(f"Error: {resp.text}")
            continue
            
        res_json = resp.json()
        print(f"Method returned: {res_json.get('method')}")
        print(f"Target class: {res_json.get('target_class')} (idx: {res_json.get('target_class_index')})")
        
        overlay_b64 = res_json.get("overlay_b64", "")
        if overlay_b64:
            if "," in overlay_b64:
                raw_b64 = overlay_b64.split(",", 1)[1]
            else:
                raw_b64 = overlay_b64
            overlay_data = base64.b64decode(raw_b64)
            overlay_im = Image.open(io.BytesIO(overlay_data))
            out_path = rf"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\live_overlay_{m.replace('+', 'p')}.png"
            overlay_im.save(out_path)
            
            arr = np.array(overlay_im)
            h, w = arr.shape[:2]
            print(f"Saved: {out_path} ({w}x{h}, mode: {overlay_im.mode})")
            
            # Find the peak red attribution in the overlay (R high, B low)
            # Normal background is gray/bone: R == G == B.
            # Heatmap overlay has R > G > B (warm colors: red, orange, yellow).
            warmth = arr[:, :, 0].astype(float) - arr[:, :, 2].astype(float)
            y_max, x_max = np.unravel_index(np.argmax(warmth), warmth.shape)
            print(f"Peak attribution focus located at: (x={x_max}, y={y_max}) [relative: x={x_max/w:.2f}, y={y_max/h:.2f}]")
            print(f"Max warmth contrast: {warmth[y_max, x_max]:.1f}")
        else:
            print("WARNING: No overlay_b64 returned!")

if __name__ == "__main__":
    run_test()
