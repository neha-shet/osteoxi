import os
import sys
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble, CLASS5_LABELS

def main():
    print("=" * 80, flush=True)
    print("ANALYSIS OF 25-HEAD LOGITS ON BENIGN & EWING COHORTS", flush=True)
    print("=" * 80, flush=True)

    engine = Investigational5ClassEnsemble()

    dataset_dir = os.path.join(PROJECT_ROOT, "dataset")
    benign_dir = os.path.join(dataset_dir, "benign_bone_lesion")
    ewing_dir = os.path.join(dataset_dir, "ewings_sarcoma")

    benign_files = [os.path.join(benign_dir, f) for f in os.listdir(benign_dir) if f.lower().endswith(('.png', '.jpg'))][:50]
    ewing_files = [os.path.join(ewing_dir, f) for f in os.listdir(ewing_dir) if f.lower().endswith(('.png', '.jpg'))]

    # Evaluate 50 Benign images
    print(f"\nEvaluating N={len(benign_files)} Benign images...", flush=True)
    benign_preds = []
    benign_probs_list = []
    benign_errors = []

    for idx, fp in enumerate(benign_files):
        with Image.open(fp) as im:
            res = engine.predict(im)
            p = res["probabilities"]
            p_vec = [p["normal"], p["benign"], p["osteosarcoma"], p["ewing"], p["chondrosarcoma"]]
            benign_probs_list.append(p_vec)
            pred_c = res["predicted_class"]
            benign_preds.append(pred_c)
            if pred_c != "BENIGN":
                benign_errors.append((os.path.basename(fp), pred_c, res["confidence"], p))

    print(f"Benign Results on N={len(benign_files)}:")
    for c in CLASS5_LABELS:
        cnt = benign_preds.count(c)
        print(f"  Predicted as {c:<16}: {cnt:>2} ({cnt/len(benign_files)*100:.1f}%)")

    print(f"\nDetailed look at Benign errors misclassified as Sarcomas ({len([e for e in benign_errors if e[1] in ['OSTEOSARCOMA', 'EWING', 'CHONDROSARCOMA']])} cases):", flush=True)
    for fn, pred_c, conf, p in benign_errors[:8]:
        print(f"  {fn:<16}: Pred={pred_c:<14} (Conf={conf*100:.1f}%) | Benign={p['benign']*100:.1f}%, Osteo={p['osteosarcoma']*100:.1f}%, Ewing={p['ewing']*100:.1f}%, Chondro={p['chondrosarcoma']*100:.1f}%")

    # Evaluate all Ewing images
    print(f"\nEvaluating N={len(ewing_files)} Ewing images in dataset...", flush=True)
    ewing_preds = []
    ewing_probs_list = []
    ewing_errors = []

    for idx, fp in enumerate(ewing_files):
        with Image.open(fp) as im:
            res = engine.predict(im)
            p = res["probabilities"]
            p_vec = [p["normal"], p["benign"], p["osteosarcoma"], p["ewing"], p["chondrosarcoma"]]
            ewing_probs_list.append(p_vec)
            pred_c = res["predicted_class"]
            ewing_preds.append(pred_c)
            if pred_c != "EWING":
                ewing_errors.append((os.path.basename(fp), pred_c, res["confidence"], p))

    print(f"Ewing Results on N={len(ewing_files)}:")
    for c in CLASS5_LABELS:
        cnt = ewing_preds.count(c)
        print(f"  Predicted as {c:<16}: {cnt:>2} ({cnt/len(ewing_files)*100:.1f}%)")

    print(f"\nDetailed look at Ewing errors ({len(ewing_errors)} cases):", flush=True)
    for fn, pred_c, conf, p in ewing_errors[:8]:
        print(f"  {fn:<16}: Pred={pred_c:<14} (Conf={conf*100:.1f}%) | Ewing={p['ewing']*100:.1f}%, Benign={p['benign']*100:.1f}%, Osteo={p['osteosarcoma']*100:.1f}%, Chondro={p['chondrosarcoma']*100:.1f}%")

if __name__ == "__main__":
    main()
