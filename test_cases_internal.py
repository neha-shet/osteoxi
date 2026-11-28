from test_internal_detector import extract_true_pathological_lesion
from backend.clinical_cases import ClinicalCaseLibrary
import numpy as np

lib = ClinicalCaseLibrary()
for i, case in enumerate(lib.cases):
    img = lib.render_case_image(case)
    cam, peak = extract_true_pathological_lesion(img)
    if case["category"] == "Normal Bone":
        print(f"Case {i+1} ({case['category']}): CAM max={cam.max():.3f}")
    else:
        print(f"Case {i+1} ({case['category']}): Peak at {peak}, CAM max={cam.max():.3f}")
