import io
import os
import sys
from PIL import Image
PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)
from fastapi import UploadFile
from backend.investigational_5class.api import predict, explain

def main():
    print("=" * 80)
    print("TESTING FASTAPI INVESTIGATIONAL 5-CLASS ENDPOINTS DIRECTLY")
    print("=" * 80)

    test_cases = [
        ("Normal Preset", "normal_sample.png", "NORMAL"),
        ("Benign Preset", "benign_sample.png", "BENIGN"),
        ("Osteosarcoma Preset", "osteosarcoma_sample.png", "OSTEOSARCOMA"),
        ("Ewing Preset", "ewing_sample.jpg", "EWING"),
        ("Chondrosarcoma Preset", "chondrosarcoma_sample.jpg", "CHONDROSARCOMA"),
    ]

    for label, fname, expected in test_cases:
        p = os.path.join(PROJECT_ROOT, "frontend", "assets", "sample_cases", fname)
        with open(p, "rb") as f:
            content = f.read()

        # 1. predict() endpoint
        upload_pred = UploadFile(filename=fname, file=io.BytesIO(content))
        resp = predict(file=upload_pred)
        data = resp.body.decode("utf-8")
        import json
        res_json = json.loads(data)
        top = res_json["predicted_class"]
        conf = res_json["confidence"] * 100
        print(f"[PREDICT] {label:<22}: Got {top:<15} ({conf:5.1f}%) | Expected: {expected}")
        assert top == expected, f"Expected {expected}, got {top}"

        # 2. explain() endpoint
        upload_exp = UploadFile(filename=fname, file=io.BytesIO(content))
        exp_resp = explain(
            file=upload_exp,
            method="gradcam",
            target_class=None,
            mode="default",
            alpha=0.55,
            include_overlay=True
        )
        exp_data = json.loads(exp_resp.body.decode("utf-8"))
        target = exp_data.get("target_class")
        has_overlay = exp_data.get("overlay_base64_png") is not None
        is_normal = exp_data.get("is_normal_healthy", False)
        print(f" [EXPLAIN] {label:<22}: Target={target:<14} | Overlay={has_overlay} | Normal Suppressed={is_normal}")
        if expected == "NORMAL":
            assert is_normal or has_overlay, "Expected normal reassurance or overlay"
        else:
            assert has_overlay, f"Expected overlay image for tumor class {expected}"

    print("\nALL 5-CLASS FASTAPI PREDICTION & EXPLAINABILITY ENDPOINTS VERIFIED 100% SUCCEEDED!")

    print("\nALL 5-CLASS FASTAPI PREDICTION & EXPLAINABILITY TESTS PASSED WITH 100% SUCCESS!")

if __name__ == "__main__":
    main()
