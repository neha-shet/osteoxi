import base64
import requests

url = "http://127.0.0.1:8001/investigational/5class/explain"
file_path = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\osteosarcoma_sample.png"

for m in ["gradcam", "lime", "shap"]:
    with open(file_path, "rb") as f:
        resp = requests.post(url, files={"file": f}, data={"method": m, "target_class": "OSTEOSARCOMA"})
        if resp.ok:
            data = resp.json()
            b64 = data.get("overlay_b64") or data.get("overlay_image") or data.get("overlay_base64_png")
            if b64:
                if "," in b64:
                    b64 = b64.split(",", 1)[1]
                out_path = rf"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\api_{m}.png"
                with open(out_path, "wb") as out_f:
                    out_f.write(base64.b64decode(b64))
                print(f"Saved {out_path}")
