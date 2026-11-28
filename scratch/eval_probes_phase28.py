# Evaluate 5 User Uploaded Probes & 9 External Probes for Phase 28

import sys
sys.path.insert(0, ".")
import os
import glob
import json
from PIL import Image
import numpy as np
import torch
import torch.nn.functional as F

from backend.radiomics_engine import RadiomicsEngine
from backend.deep_backbone import DeepBackbone
from backend.model_3class import Model3Class
from backend.hybrid_3class import Hybrid3Classifier

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Initialize Candidate A (Model3Class) and Hybrid3Classifier
m3 = Model3Class()
h3 = Hybrid3Classifier(model_3class=m3)

# 1. 5 User Uploaded Probes
user_dir = r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\.user_uploaded"
probe_files = sorted(glob.glob(os.path.join(user_dir, "*.*")))

print("=" * 80)
print("SECTION 5: POST-HOC EVALUATION OF 5 USER UPLOADED RADIOGRAPHS")
print("=" * 80)

user_probe_results = []
for idx, pf in enumerate(probe_files):
    fname = os.path.basename(pf)
    im = Image.open(pf)
    res = h3.predict(im)
    vis = res['vision_probabilities']
    probs = res['probabilities']
    pred = res['predicted_class']
    conf = res['confidence']
    is_mal = res['is_malignant']
    
    print(f"Probe {idx+1}: {fname}")
    print(f"  Hybrid Prediction : {pred} (Confidence: {conf*100:.1f}%)")
    print(f"  Hybrid Probs      : NORMAL: {probs['NORMAL']*100:.1f}%, BENIGN: {probs['BENIGN']*100:.1f}%, MALIGNANT: {probs['MALIGNANT']*100:.1f}%")
    print(f"  Vision Probs      : NORMAL: {vis['NORMAL']*100:.1f}%, BENIGN: {vis['BENIGN']*100:.1f}%, MALIGNANT: {vis['MALIGNANT']*100:.1f}%")
    print(f"  Is Malignant      : {is_mal}")
    
    user_probe_results.append({
        'probe_index': idx + 1,
        'filename': fname,
        'predicted_class': pred,
        'confidence': conf,
        'probabilities': probs,
        'vision_probabilities': vis,
        'is_malignant': is_mal
    })

# 2. 9 External Probes for Multimodal Fusion Candidate
print("\n" + "=" * 80)
print("SECTION 6: POST-HOC BLIND EXTERNAL COHORT (N = 9) EVALUATION")
print("=" * 80)

ext_manifest_path = "outputs/maximum_performance/external_probe_manifest.csv"
if os.path.exists(ext_manifest_path):
    df_ext = pd.read_csv(ext_manifest_path)
    print(f"Loaded external manifest: {len(df_ext)} probes.")
else:
    print("External manifest not found at expected path, checking cached features...")

ext_data = np.load('outputs/accuracy_experiments/cache/features_ext_1280.npz')
X_ext_1280, y_ext_5c = ext_data['features'], ext_data['labels']
# 0: OS, 1: EW, 2: CS, 3: Benign, 4: Normal
print(f"External 1280D labels: {y_ext_5c.tolist()}")

with torch.no_grad():
    logits_ext = m3.head(torch.tensor(X_ext_1280, dtype=torch.float32).to(device))
    probs_ext = F.softmax(logits_ext, dim=1).cpu().numpy()
    preds_ext = np.argmax(probs_ext, axis=1)

classes_3c = ["NORMAL", "BENIGN", "MALIGNANT"]
ext_records = []
for i in range(len(y_ext_5c)):
    src = "Ewing's Sarcoma" if y_ext_5c[i] == 1 else "Chondrosarcoma"
    pred_cls = str(classes_3c[preds_ext[i]])
    is_mal = bool(preds_ext[i] == 2)
    conf = float(probs_ext[i, preds_ext[i]])
    print(f"Ext Probe {i+1:02d} | Source: {src:16s} | Pred: {pred_cls:10s} | Conf: {conf*100:.1f}% | Correct Malignant: {is_mal}")
    ext_records.append({
        'probe_id': f"EXT_PROBE_{i+1:02d}",
        'source_subtype': src,
        'predicted_class': pred_cls,
        'confidence': conf,
        'is_malignant_correct': is_mal,
        'probabilities': {classes_3c[c]: float(probs_ext[i, c]) for c in range(3)}
    })

final_payload = {
    'user_uploaded_probes': user_probe_results,
    'external_probes_n9': ext_records
}

def json_converter(o):
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, (np.floating, float)):
        return float(o)
    if isinstance(o, (np.integer, int)):
        return int(o)
    return str(o)

with open('outputs/3class_model/phase28_probes_eval.json', 'w') as f:
    json.dump(final_payload, f, indent=2, default=json_converter)
print("[OK] Saved probe evaluation results to outputs/3class_model/phase28_probes_eval.json")

print("\n[OK] Probe evaluation completed successfully.")
