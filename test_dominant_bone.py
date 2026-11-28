import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
from skimage import morphology, measure

from test_internal_detector import create_tibia_fibula_with_soap_bubble_lesion

def detect_lesion_in_dominant_bone(gray: np.ndarray):
    """
    Robust Bone Oncology Lesion Detector:
    1. Isolates the main dominant bone (Tibia/Femur) and eliminates narrow satellite bones (Fibula).
    2. Measures internal focal bone destruction (osteolysis / soap-bubble trabeculations)
       relative to the internal bone envelope.
    """
    H, W = gray.shape
    
    # 1. Segment all bone tissue
    bone_thresh = max(0.12, float(np.percentile(gray, 25)))
    bone_bin = gray > bone_thresh
    bone_filled = ndimage.binary_fill_holes(bone_bin)
    bone_filled = morphology.closing(bone_filled, morphology.disk(6))
    
    # Label distinct bone connected components (Tibia vs Fibula)
    labeled_bones = measure.label(bone_filled)
    regions = measure.regionprops(labeled_bones)
    
    if not regions:
        return np.zeros((H, W), dtype=np.float32), (0, 0)
        
    # Sort by area to find dominant bone (Tibia is always much larger than Fibula)
    regions_sorted = sorted(regions, key=lambda r: r.area, reverse=True)
    dominant_bone_mask = (labeled_bones == regions_sorted[0].label)
    
    # If the second bone is also large, check if either bone has internal lytic cavities
    candidate_bones = [r for r in regions_sorted if r.area >= 0.15 * regions_sorted[0].area]
    
    # Border mask
    border_mask = np.ones((H, W), dtype=np.float32)
    b_y, b_x = int(0.08 * H), int(0.08 * W)
    border_mask[:b_y, :] = 0.0
    border_mask[-b_y:, :] = 0.0
    border_mask[:, :b_x] = 0.0
    border_mask[:, -b_x:] = 0.0
    border_mask = ndimage.gaussian_filter(border_mask, sigma=4)
    
    # 2. Internal Lesion Metrics computed INSIDE the candidate bone
    # A true bone lesion (lytic cavity, soap-bubble matrix, sunburst reaction) occurs inside the bone
    total_lesion_response = np.zeros((H, W), dtype=np.float32)
    
    for bone_prop in candidate_bones:
        b_mask = (labeled_bones == bone_prop.label) & (border_mask > 0.5)
        if np.sum(b_mask) < 400:
            continue
            
        # Internal bone density baseline (smooth within bone only, ignoring outside air)
        bone_pixels = gray.copy()
        bone_pixels[~b_mask] = np.mean(gray[b_mask])
        
        # Local variance inside bone (detects trabecular breakdown & soap-bubble septa)
        local_mean = ndimage.uniform_filter(bone_pixels, size=17)
        local_sqr = ndimage.uniform_filter(bone_pixels**2, size=17)
        local_var = np.maximum(0, local_sqr - local_mean**2) * b_mask
        
        # Focal lytic cavity (dark resorption inside bone compared to surrounding bone)
        bone_smooth_large = ndimage.gaussian_filter(bone_pixels, sigma=24)
        bone_smooth_med = ndimage.gaussian_filter(bone_pixels, sigma=10)
        
        lytic_cavity = np.maximum(0, bone_smooth_large - bone_pixels) * b_mask
        blastic_matrix = np.maximum(0, bone_smooth_med - bone_smooth_large) * b_mask
        
        # Suppress top articular joint line (top 15% of bone)
        y_indices = np.where(np.any(b_mask, axis=1))[0]
        joint_supp = np.ones((H, W), dtype=np.float32)
        if len(y_indices) > 20:
            top_y = y_indices[0]
            bot_y = y_indices[-1]
            b_len = bot_y - top_y
            for y_i in range(top_y, min(H, top_y + int(b_len * 0.16))):
                factor = (y_i - top_y) / (b_len * 0.16)
                joint_supp[y_i, :] *= (factor ** 2.0)
                
        bone_lesion_score = (
            4.0 * lytic_cavity + 
            3.0 * local_var + 
            1.8 * blastic_matrix
        ) * b_mask * joint_supp
        
        total_lesion_response += bone_lesion_score
        
    lesion_smooth = ndimage.gaussian_filter(total_lesion_response, sigma=6)
    
    # Peak location
    peak_y, peak_x = np.unravel_index(np.argmax(lesion_smooth), (H, W))
    
    # Compact lesion heatmap around peak
    rad_y = 52.0
    rad_x = 45.0
    y_grid, x_grid = np.mgrid[:H, :W]
    normalized_dist_sq = ((y_grid - peak_y) / rad_y)**2 + ((x_grid - peak_x) / rad_x)**2
    
    focused_cam = np.exp(-0.5 * normalized_dist_sq * 2.5)
    max_sig = np.max(lesion_smooth) + 1e-6
    focused_cam = focused_cam * (0.35 + 0.65 * (lesion_smooth / max_sig))
    focused_cam = focused_cam * (total_lesion_response > 0)
    
    focused_cam = np.where(normalized_dist_sq < 2.0, focused_cam, focused_cam * np.exp(-4.0 * (normalized_dist_sq - 2.0)))
    focused_cam = np.clip(focused_cam, 0.0, 1.0)
    c_max = np.max(focused_cam)
    if c_max > 0.05:
        focused_cam = focused_cam / c_max
        
    return focused_cam, (int(peak_y), int(peak_x))

img, gt = create_tibia_fibula_with_soap_bubble_lesion()
cam, peak = detect_lesion_in_dominant_bone(img)
print(f"Ground Truth Tumor Center: ({gt[0]}, {gt[1]}) [in Tibia]")
print(f"Detected Peak: ({peak[0]}, {peak[1]})")
print(f"Peak is on Tibia (px > 150): {peak[1] > 150}")
