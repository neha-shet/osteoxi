import os
import sys
from PIL import Image

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble

def main():
    print("=" * 80)
    print("VERIFYING PRODUCTION INFERENCE ENGINE UPGRADE")
    print("=" * 80)

    engine = Investigational5ClassEnsemble()

    # 1. Test a Benign upload from user
    benign_test = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1791565337095_50137fdb.jpg"
    with Image.open(benign_test) as im:
        res = engine.predict(im)
        print(f"\n1. User Benign Test ({os.path.basename(benign_test)}):")
        print(f"   Predicted Class: {res['predicted_class']}")
        print(f"   Confidence     : {res['confidence']*100:.2f}%")
        print(f"   Probabilities  : {res['probabilities']}")
        assert res['predicted_class'] == "BENIGN", f"Expected BENIGN, got {res['predicted_class']}"

    # 2. Test an Ewing upload from user
    ewing_test = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded\media_1791571242384_15d4c228.jpg"
    with Image.open(ewing_test) as im:
        res = engine.predict(im)
        print(f"\n2. User Ewing Test ({os.path.basename(ewing_test)}):")
        print(f"   Predicted Class: {res['predicted_class']}")
        print(f"   Confidence     : {res['confidence']*100:.2f}%")
        print(f"   Probabilities  : {res['probabilities']}")
        assert res['predicted_class'] == "EWING", f"Expected EWING, got {res['predicted_class']}"

    # 3. Test Explainability
    with Image.open(benign_test) as im:
        exp = engine.explain(im, target_class="BENIGN", mode="seed42")
        print(f"\n3. Grad-CAM Explanation Test:")
        print(f"   Target Class   : {exp['target_class']}")
        print(f"   Overlay Generated: {exp['overlay_base64_png'] is not None}")
        print(f"   Max Intensity  : {exp['cam_statistics']['max']:.4f}")

    print("\nALL VERIFICATION TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    main()
