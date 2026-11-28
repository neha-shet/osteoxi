import numpy as np
from PIL import Image
import traceback

try:
    from backend.clinical_cases import ClinicalCaseLibrary
    from backend.deep_backbone import DeepBackbone
    from backend.gradcam_pp import GradCAMPlusPlus
    from backend.hybrid_classifier import HybridClassifier
    from backend.radiomics_engine import RadiomicsEngine
    from backend.xai_engine import XAIEngine

    print("[1/5] Testing engine imports... OK")
    library = ClinicalCaseLibrary()
    deep_bb = DeepBackbone()
    rad_eng = RadiomicsEngine()
    clf = HybridClassifier()
    xai_eng = XAIEngine(rad_eng, deep_bb, clf)
    print("[2/5] Testing engine instantiation... OK")

    # Test preset case
    case = library.cases[0]
    img_np = library.render_case_image(case)
    rad_feats = rad_eng.extract_features(img_np)
    rad_vec = rad_eng.vector_from_features(rad_feats)
    fwd_data = deep_bb.forward(img_np)
    pred_res = clf.predict(fwd_data["embedding"], rad_vec, fwd_meta=fwd_data, rad_dict=rad_feats)
    print(f"[3/5] Testing inference on preset ({pred_res['predicted_class']})... OK")

    # Test CAM and overlays
    cam_data = deep_bb.compute_saliency_and_cam(img_np, class_idx=pred_res["predicted_index"])
    colored_cam = GradCAMPlusPlus.colorize_heatmap(cam_data["grad_cam_pp"], colormap="jet")
    overlay_pp = GradCAMPlusPlus.create_overlay(img_np, cam_data["grad_cam_pp"], colormap="jet", alpha=0.55)
    overlay_sal = GradCAMPlusPlus.create_overlay(img_np, cam_data["saliency"], colormap="hot", alpha=0.55)
    print("[4/5] Testing CAM colorization and overlay rendering... OK")

    # Test concepts translation
    concepts = xai_eng._translate_clinical_concepts(rad_feats, pred_res)
    print(f"[5/5] Testing clinical concepts: {list(concepts.keys())}... OK")

    print("\nALL BACKEND & STREAMLIT DATA FLOW CHECKS PASSED WITH ZERO ERRORS!")
except Exception as e:
    print("ERROR ENCOUNTERED:")
    traceback.print_exc()
