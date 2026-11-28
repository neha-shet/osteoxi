from backend.radiomics_engine import RadiomicsEngine
from backend.deep_backbone import DeepBackbone
from backend.hybrid_classifier import HybridClassifier
from backend.clinical_cases import ClinicalCaseLibrary

lib = ClinicalCaseLibrary()
rad_eng = RadiomicsEngine()
deep_bb = DeepBackbone()
clf = HybridClassifier()

print("PREDICTIONS ACROSS BENCHMARK CLINICAL CASES:")
for i, case in enumerate(lib.cases):
    img = lib.render_case_image(case)
    feats = rad_eng.extract_features(img)
    vec = rad_eng.vector_from_features(feats)
    fwd = deep_bb.forward(img)
    pred = clf.predict(fwd["embedding"], vec)
    print(f"Case {i+1} [{case['category']}]: Pred = {pred['predicted_class']} (Conf: {pred['confidence']*100:.1f}%), Logits: Rad={pred['rad_logits']}")
