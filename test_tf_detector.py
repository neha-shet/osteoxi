import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
from skimage import morphology

def test_tibia_fibula_detector():
    from backend.deep_backbone import DeepBackbone
    from test_internal_detector import create_tibia_fibula_with_soap_bubble_lesion
    
    img, gt = create_tibia_fibula_with_soap_bubble_lesion()
    bb = DeepBackbone()
    res = bb.compute_saliency_and_cam(img, class_idx=3)
    cam = res["grad_cam_pp"]
    
    py, px = np.unravel_index(np.argmax(cam), cam.shape)
    print(f"Ground Truth Tumor in Tibia: ({gt[0]}, {gt[1]})")
    print(f"Detected CAM Peak: ({py}, {px})")
    
    # Check if peak is on the tibia (x > 150) and not on the fibula (x < 120)
    assert px > 150, f"Error: Peak is at x={px} which is on the fibula! Must be on the tibia lesion (x > 150)"
    print("[SUCCESS] Peak is correctly localized on the tibial tumor lesion!")

if __name__ == '__main__':
    test_tibia_fibula_detector()
