import numpy as np
from PIL import Image
from backend.clinical_cases import ClinicalCaseLibrary
from backend.radiomics_engine import RadiomicsEngine
from backend.deep_backbone import DeepBackbone
from backend.hybrid_classifier import HybridClassifier

lib = ClinicalCaseLibrary()
re = RadiomicsEngine()
bb = DeepBackbone()
clf = HybridClassifier()

print("--- BENCHMARK LIBRARY PREDICTIONS ---")
for i, case in enumerate(lib.cases):
    img = lib.render_case_image(case)
    fwd = bb.forward(img)
    rad = re.extract_features(img)
    rad_v = re.vector_from_features(rad)
    pred = clf.predict(fwd["embedding"], rad_v)
    mask = re._auto_segment_lesion(img)
    print(f"Case {i+1} [{case['category']}] -> mask pixels: {int(np.sum(mask))} | Hybrid Pred: {pred['predicted_class']} ({pred['confidence']*100:.1f}%) | Deep Bin: {np.round(fwd['binary_probabilities'], 3)}")

print("\n--- TEST WITH SYNTHETIC REAL NORMAL BONE ---")
# Generate a plain clean synthetic normal bone image
h, w = 384, 384
clean_normal = np.zeros((h, w), dtype=np.float32)
# Draw a smooth bone cylinder
for y in range(h):
    for x in range(w):
        # Bone shaft between x=140 and x=240
        if 140 <= x <= 240:
            dist_to_center = abs(x - 190) / 50.0
            # Cortical edges denser, medullary canal softer
            if dist_to_center > 0.7:
                intensity = 0.75 + np.random.normal(0, 0.02)
            else:
                intensity = 0.40 + np.random.normal(0, 0.02)
            clean_normal[y, x] = intensity

fwd = bb.forward(clean_normal)
rad = re.extract_features(clean_normal)
rad_v = re.vector_from_features(rad)
pred = clf.predict(fwd["embedding"], rad_v)
print(f"Clean Normal Bone -> Deep Multi: {np.round(fwd['multi_probabilities'], 3)} | Deep Bin: {np.round(fwd['binary_probabilities'], 3)} | Hybrid Pred: {pred['predicted_class']} ({pred['confidence']*100:.1f}%)")
print("Radiomics features:", {k: rad[k] for k in ["cortical_disruption_index", "periosteal_reaction_score", "matrix_mineralization_density", "zone_of_transition_width"]})
print("Rad logits:", np.round(pred["rad_logits"], 2))
print("Deep logits:", np.round(pred["deep_logits"], 2))
