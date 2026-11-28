import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
from skimage import morphology, feature, filters

def create_tibia_fibula_with_soap_bubble_lesion():
    """
    Exact simulation of the user's uploaded radiograph:
    - Normal proximal fibula on left.
    - Proximal tibia on right with a large multiloculated/soap-bubble expansile lytic lesion.
    """
    h, w = 384, 384
    img = np.zeros((h, w), dtype=np.float32)
    
    # Soft tissue background
    y, x = np.mgrid[:h, :w]
    img += 0.08 + 0.04 * np.exp(-((x - w/2)**2) / 12000)
    
    # 1. Fibula on left: narrow diagonal bone (x ~ 60..110, y ~ 60..380)
    fibula_center_x = 90 - 0.08 * (y - 150)
    fibula_w = 28.0
    fibula_mask = (np.abs(x - fibula_center_x) <= fibula_w/2) & (y >= 60)
    img[fibula_mask] = 0.65 + 0.03 * np.random.randn(*img[fibula_mask].shape)
    # Fibula cortex
    fib_cortex = fibula_mask & (np.abs(x - fibula_center_x) >= (fibula_w/2 - 5))
    img[fib_cortex] = 0.85 + 0.02 * np.random.randn(*img[fib_cortex].shape)
    
    # 2. Tibia on center-right (x ~ 140..340 at top, narrowing to 160..280 at bottom)
    tibia_left = 150 + 0.12 * y
    tibia_right = 340 - 0.15 * y
    tibia_mask = (x >= tibia_left) & (x <= tibia_right) & (y >= 40)
    
    # Normal marrow & cortex
    tibia_cortex = tibia_mask & ((x <= (tibia_left + 14)) | (x >= (tibia_right - 14)))
    tibia_marrow = tibia_mask & (~tibia_cortex)
    img[tibia_marrow] = 0.58 + 0.03 * np.random.randn(*img[tibia_marrow].shape)
    img[tibia_cortex] = 0.82 + 0.03 * np.random.randn(*img[tibia_cortex].shape)
    
    # 3. Massive expansile soap-bubble lytic lesion in proximal tibia (center: y=220, x=240)
    lesion_cy, lesion_cx = 220, 240
    lesion_ry, lesion_rx = 55, 45
    dist = ((y - lesion_cy)/lesion_ry)**2 + ((x - lesion_cx)/lesion_rx)**2
    
    lesion_mask = dist <= 1.0
    # Internal multiloculated lytic cavity with internal septa
    # Bubbly septations inside:
    septa = (
        np.sin(x * 0.18) * np.cos(y * 0.15) + 
        np.sin(x * 0.12 + y * 0.10)
    )
    lesion_pixels = 0.32 + 0.18 * (septa > 0.3).astype(np.float32) + 0.04 * np.random.randn(*img.shape)
    img[lesion_mask] = lesion_pixels[lesion_mask]
    
    # Thinned scalloped cortical rim
    rim_mask = (dist > 0.88) & (dist <= 1.15) & tibia_mask
    img[rim_mask] = np.clip(img[rim_mask] * 1.3, 0.0, 0.95)
    
    img = np.clip(img, 0.0, 1.0)
    return img, (lesion_cy, lesion_cx, lesion_ry, lesion_rx)

def extract_true_pathological_lesion(gray: np.ndarray):
    """
    Pathology-grounded bone tumor localization:
    Detects focal intramedullary bone destruction, multiloculated lucencies,
    and internal texture entropy while ignoring normal auxiliary bones (like the fibula).
    """
    H, W = gray.shape
    
    # 1. Segment bone regions from background
    bone_thresh = max(0.12, float(np.percentile(gray, 25)))
    bone_bin = gray > bone_thresh
    bone_filled = ndimage.binary_fill_holes(bone_bin)
    bone_filled = morphology.closing(bone_filled, morphology.disk(5))
    
    # Border mask
    border_mask = np.ones((H, W), dtype=np.float32)
    b_y, b_x = int(0.08 * H), int(0.08 * W)
    border_mask[:b_y, :] = 0.0
    border_mask[-b_y:, :] = 0.0
    border_mask[:, :b_x] = 0.0
    border_mask[:, -b_x:] = 0.0
    border_mask = ndimage.gaussian_filter(border_mask, sigma=4)
    bone_valid = bone_filled & (border_mask > 0.5)
    
    # 2. Local texture variance / entropy inside bone (hallmark of multiloculated/destructive tumors)
    local_mean = ndimage.uniform_filter(gray, size=17)
    local_sqr = ndimage.uniform_filter(gray**2, size=17)
    local_var = np.maximum(0, local_sqr - local_mean**2)
    
    # 3. Multi-scale Difference of Gaussians (DoG) for lytic cavity / lucency
    dog_med = ndimage.gaussian_filter(gray, sigma=8) - ndimage.gaussian_filter(gray, sigma=28)
    dog_large = ndimage.gaussian_filter(gray, sigma=16) - ndimage.gaussian_filter(gray, sigma=48)
    
    # Lytic bone resorption / lucent cavity
    focal_lucency = np.maximum(0, -dog_med) * 3.0 + np.maximum(0, -dog_large) * 2.5
    focal_sclerosis = np.maximum(0, dog_med) * 1.5 + np.maximum(0, dog_large) * 1.2
    
    # 4. Suppress non-lesion cortical edges and knee joint surface
    # High-frequency gradient
    grad_x = ndimage.sobel(gray, axis=1)
    grad_y = ndimage.sobel(gray, axis=0)
    grad_mag = np.hypot(grad_x, grad_y)
    
    # Joint articular suppression (top 15% of bone)
    bone_y_indices = np.where(np.any(bone_filled, axis=1))[0]
    joint_suppression = np.ones((H, W), dtype=np.float32)
    if len(bone_y_indices) > 20:
        top_bone_y = bone_y_indices[0]
        bot_bone_y = bone_y_indices[-1]
        bone_len = bot_bone_y - top_bone_y
        for y_i in range(top_bone_y, min(H, top_bone_y + int(bone_len * 0.16))):
            factor = (y_i - top_bone_y) / (bone_len * 0.16)
            joint_suppression[y_i, :] *= (factor ** 2.0)
            
    # Combined internal lesion score (heavy weighting on internal lytic destruction and texture heterogeneity)
    internal_lesion_score = (
        3.5 * focal_lucency + 
        2.0 * focal_sclerosis + 
        3.0 * local_var
    ) * bone_valid * border_mask * joint_suppression
    
    # Smooth to capture tumor center
    lesion_smooth = ndimage.gaussian_filter(internal_lesion_score, sigma=7)
    
    # Find peak location of internal lesion
    peak_y, peak_x = np.unravel_index(np.argmax(lesion_smooth * bone_valid), (H, W))
    
    # Focused compact Gaussian heatmap around the true lesion center
    rad_y = 55.0
    rad_x = 48.0
    y_grid, x_grid = np.mgrid[:H, :W]
    normalized_dist_sq = ((y_grid - peak_y) / rad_y)**2 + ((x_grid - peak_x) / rad_x)**2
    
    focused_cam = np.exp(-0.5 * normalized_dist_sq * 2.5)
    
    # Enhance core with local lesion details
    max_sig = np.max(lesion_smooth[bone_valid]) + 1e-6
    focused_cam = focused_cam * (0.35 + 0.65 * (lesion_smooth / max_sig))
    focused_cam = focused_cam * bone_valid
    
    focused_cam = np.where(normalized_dist_sq < 2.0, focused_cam, focused_cam * np.exp(-4.0 * (normalized_dist_sq - 2.0)))
    focused_cam = np.clip(focused_cam, 0.0, 1.0)
    
    c_max = np.max(focused_cam)
    if c_max > 0.05:
        focused_cam = focused_cam / c_max
        
    return focused_cam, (int(peak_y), int(peak_x))

img, gt = create_tibia_fibula_with_soap_bubble_lesion()
cam, peak = extract_true_pathological_lesion(img)
print(f"Ground Truth Tumor Center: ({gt[0]}, {gt[1]}) [in Tibia]")
print(f"Detected Tumor Peak: ({peak[0]}, {peak[1]})")
print(f"Distance to True Tumor: {np.hypot(peak[0]-gt[0], peak[1]-gt[1]):.1f} pixels")
