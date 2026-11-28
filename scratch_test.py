import numpy as np
from PIL import Image
from backend.deep_backbone import DeepBackbone
from backend.radiomics_engine import RadiomicsEngine
from backend.hybrid_classifier import HybridClassifier
from backend.clinical_cases import ClinicalCaseLibrary

lib = ClinicalCaseLibrary()
rad_eng = RadiomicsEngine()
deep_bb = DeepBackbone()
clf = HybridClassifier()

print("=== BENCHMARK CLINICAL CASES ===")
for i, case in enumerate(lib.cases):
    img = lib.render_case_image(case)
    feats = rad_eng.extract_features(img)
    vec = rad_eng.vector_from_features(feats)
    fwd = deep_bb.forward(img)
    
    oncology_feats = vec[14:26] if len(vec) >= 26 else np.zeros(12, dtype=np.float32)
    deep_probs = fwd.get("multi_probabilities", np.ones(5, dtype=np.float32) / 5.0)
    feat_vector = np.concatenate([fwd["embedding"], deep_probs * 2.0, oncology_feats])
    norm_vec = np.clip((feat_vector - clf.fusion_means) / (clf.fusion_stds + 1e-6), -4.0, 4.0)
    logits = np.dot(clf.classifier_weights, norm_vec) + clf.classifier_bias
    exp_l = np.exp(logits - np.max(logits))
    probs = exp_l / np.sum(exp_l)
    top_idx = int(np.argmax(probs))
    pred_cls = clf.CLASSES[top_idx]
    cat = case["category"]
    print(f"Case {i+1} [{cat}]: Pred = {pred_cls} ({probs[top_idx]*100:.1f}%), Normal Prob = {probs[4]*100:.1f}%")

print("\n=== USER UPLOADED FOOT SCAN ===")
user_img_path = r"C:\Users\motilal\.gemini\antigravity-ide\brain\5b570eda-bfd8-42ab-aaf8-5ad30c96438f\.user_uploaded\media_1786970372413.png"
im = Image.open(user_img_path).convert("L")
img_np = np.array(im, dtype=np.float32) / 255.0
fwd_u = deep_bb.forward(img_np)
rad_u = rad_eng.extract_features(img_np)
vec_u = rad_eng.vector_from_features(rad_u)
onc_u = vec_u[14:26]
d_probs_u = fwd_u["multi_probabilities"]
feat_u = np.concatenate([fwd_u["embedding"], d_probs_u * 2.0, onc_u])
norm_u = np.clip((feat_u - clf.fusion_means) / (clf.fusion_stds + 1e-6), -4.0, 4.0)
logits_u = np.dot(clf.classifier_weights, norm_u) + clf.classifier_bias
exp_u = np.exp(logits_u - np.max(logits_u))
probs_u = exp_u / np.sum(exp_u)
top_idx_u = int(np.argmax(probs_u))
print(f"User Foot Image: Pred = {clf.CLASSES[top_idx_u]} ({probs_u[top_idx_u]*100:.1f}%)")
for j, c in enumerate(clf.CLASSES):
    print(f"  - {c}: {probs_u[j]*100:.2f}%")
