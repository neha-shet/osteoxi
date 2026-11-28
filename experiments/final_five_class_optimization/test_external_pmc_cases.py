import os
import sys
import numpy as np
import torch
from PIL import Image

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

def main():
    print("=" * 80, flush=True)
    print("TESTING PRODUCTION ENSEMBLE ON EXTERNAL (GOOGLE / PMC) BENIGN & EWING CASES", flush=True)
    print("=" * 80, flush=True)

    engine = Investigational5ClassEnsemble()

    # 1. External Benign Cases
    benign_ext_dir = os.path.join(PROJECT_ROOT, "data", "external", "benign_expansion")
    b_files = [os.path.join(benign_ext_dir, f) for f in os.listdir(benign_ext_dir) if f.lower().endswith(('.jpg', '.png'))]
    
    print(f"\n--- Testing N={len(b_files)} External BENIGN Cases (Target = BENIGN) ---", flush=True)
    b_correct = 0
    b_sarcoma_misclassified = 0
    b_results = {}
    
    for fp in b_files:
        fn = os.path.basename(fp)
        with Image.open(fp) as im:
            res = engine.predict(im)
            pred = res["predicted_class"]
            conf = res["confidence"]
            p = res["probabilities"]
            b_results[pred] = b_results.get(pred, 0) + 1
            if pred == "BENIGN":
                b_correct += 1
            elif pred in ["OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]:
                b_sarcoma_misclassified += 1
                
            print(f"  {fn[:45]:<45}: Pred={pred:<14} (Conf={conf*100:.1f}%) | Benign={p['benign']*100:.1f}%, Osteo={p['osteosarcoma']*100:.1f}%, Ewing={p['ewing']*100:.1f}%, Chondro={p['chondrosarcoma']*100:.1f}%", flush=True)

    print(f"\nSummary External Benign:")
    print(f"  Total Tested: {len(b_files)}")
    print(f"  Correctly Predicted BENIGN: {b_correct} ({b_correct/len(b_files)*100:.1f}%)")
    print(f"  Misclassified as MALIGNANT SARCOMA (Osteo/Ewing/Chondro): {b_sarcoma_misclassified} ({b_sarcoma_misclassified/len(b_files)*100:.1f}%)")
    for k, v in b_results.items():
        print(f"    - Predicted {k}: {v}")

    # 2. External Ewing Cases
    ewing_ext_dir = os.path.join(PROJECT_ROOT, "data", "external", "rare_class_expansion_v2", "ewing")
    if not os.path.exists(ewing_ext_dir):
        ewing_ext_dir = os.path.join(PROJECT_ROOT, "data", "external", "public_rare_class_candidates", "ewings_sarcoma")
    
    if os.path.exists(ewing_ext_dir):
        e_files = [os.path.join(ewing_ext_dir, f) for f in os.listdir(ewing_ext_dir) if f.lower().endswith(('.jpg', '.png'))]
        print(f"\n--- Testing N={len(e_files)} External EWING Cases (Target = EWING) ---", flush=True)
        e_correct = 0
        e_other_tumor = 0
        e_results = {}
        for fp in e_files:
            fn = os.path.basename(fp)
            with Image.open(fp) as im:
                res = engine.predict(im)
                pred = res["predicted_class"]
                conf = res["confidence"]
                p = res["probabilities"]
                e_results[pred] = e_results.get(pred, 0) + 1
                if pred == "EWING":
                    e_correct += 1
                else:
                    e_other_tumor += 1
                print(f"  {fn[:45]:<45}: Pred={pred:<14} (Conf={conf*100:.1f}%) | Ewing={p['ewing']*100:.1f}%, Benign={p['benign']*100:.1f}%, Osteo={p['osteosarcoma']*100:.1f}%, Chondro={p['chondrosarcoma']*100:.1f}%", flush=True)

        print(f"\nSummary External Ewing:")
        print(f"  Total Tested: {len(e_files)}")
        print(f"  Correctly Predicted EWING: {e_correct} ({e_correct/len(e_files)*100:.1f}%)")
        print(f"  Misclassified as Other Tumor/Normal: {e_other_tumor} ({e_other_tumor/len(e_files)*100:.1f}%)")
        for k, v in e_results.items():
            print(f"    - Predicted {k}: {v}")

if __name__ == "__main__":
    main()
