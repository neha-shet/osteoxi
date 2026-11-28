from test_dominant_bone import detect_lesion_in_dominant_bone
from backend.clinical_cases import ClinicalCaseLibrary
import numpy as np

lib = ClinicalCaseLibrary()
for i, case in enumerate(lib.cases):
    img = lib.render_case_image(case)
    cam, peak = detect_lesion_in_dominant_bone(img)
    print(f"Case {i+1} ({case['category']}): Peak at {peak}, CAM max={cam.max():.3f}")
