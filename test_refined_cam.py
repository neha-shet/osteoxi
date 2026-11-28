import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
from skimage import morphology
import torch
import torch.nn.functional as F

from backend.clinical_cases import ClinicalCaseLibrary
from backend.deep_backbone import DeepBackbone
from backend.radiomics_engine import RadiomicsEngine
from backend.hybrid_classifier import HybridClassifier
from backend.gradcam_pp import GradCAMPlusPlus

def test_refined_deep_cam():
    lib = ClinicalCaseLibrary()
    rad = RadiomicsEngine()
    deep = DeepBackbone()

    print("Evaluating refined lesion-concentrated Grad-CAM...")
    for i, case in enumerate(lib.cases):
        img = lib.render_case_image(case)
        H, W = img.shape
        
        # Test compute_saliency_and_cam
        res = deep.compute_saliency_and_cam(img, class_idx=i if i < 4 else (3 if i==4 else 4))
        cam = res["grad_cam_pp"]
        py, px = np.unravel_index(np.argmax(cam), cam.shape)
        print(f"Case {i+1} ({case['category']}): CAM peak at y={py}, x={px} | min={cam.min():.3f}, max={cam.max():.3f}")

if __name__ == '__main__':
    test_refined_deep_cam()
