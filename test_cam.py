import io
import os
import sys
import base64
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from scipy import ndimage

backend_dir = os.path.join(os.path.dirname(__file__), "backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from radiomics_engine import RadiomicsEngine
from deep_backbone import DeepBackbone
from hybrid_classifier import HybridClassifier
from xai_engine import XAIEngine
from clinical_cases import ClinicalCaseLibrary

def test_cam_generation():
    library = ClinicalCaseLibrary()
    case = library.cases[3] # Benign bone lesion (proximal tibial)
    img_np = library.render_case_image(case)
    
    backbone = DeepBackbone()
    rad_eng = RadiomicsEngine()
    clf = HybridClassifier()
    xai = XAIEngine(rad_eng, backbone, clf)
    
    rad_feats = rad_eng.extract_features(img_np)
    rad_vec = rad_eng.vector_from_features(rad_feats)
    fwd = backbone.forward(img_np)
    pred = clf.predict(fwd["embedding"], rad_vec)
    
    full_xai = xai.compute_full_xai(img_np, rad_feats, pred)
    cam_b64 = full_xai["heatmaps"]["grad_cam_b64"]
    print("CAM Base64 length:", len(cam_b64))
    
    # Save test overlay image
    img_bytes = base64.b64decode(cam_b64.split(",")[1])
    cam_pil = Image.open(io.BytesIO(img_bytes))
    cam_pil.save("test_cam_output.png")
    print("Saved test_cam_output.png with mode:", cam_pil.mode, "size:", cam_pil.size)

if __name__ == "__main__":
    test_cam_generation()
