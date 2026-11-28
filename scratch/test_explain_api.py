import requests

url = "http://127.0.0.1:8001/investigational/5class/explain"
file_path = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\osteosarcoma_sample.png"

for m in ["gradcam", "lime", "shap"]:
    with open(file_path, "rb") as f:
        resp = requests.post(url, files={"file": f}, data={"method": m, "target_class": "OSTEOSARCOMA"})
        print(f"Method {m}: status={resp.status_code}")
        if resp.ok:
            data = resp.json()
            print(f"  keys: {list(data.keys())}")
            if "overlay_base64" in data:
                print(f"  overlay_base64 len: {len(data['overlay_base64'])}")
            if "heatmap_base64" in data:
                print(f"  heatmap_base64 len: {len(data['heatmap_base64'])}")
