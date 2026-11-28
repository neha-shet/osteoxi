import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
from skimage import morphology, feature, filters

def create_synthetic_tibial_lytic_lesion():
    """Create a synthetic radiograph matching the user's bone.jpg (proximal tibia with oval lytic lesion)."""
    h, w = 384, 384
    img = np.zeros((h, w), dtype=np.float32)
    
    # Soft tissue background
    y, x = np.mgrid[:h, :w]
    img += 0.10 + 0.05 * np.exp(-((x - w/2)**2) / 8000)
    
    # Tibial shaft expanding at top (proximal tibia)
    top_w = 260
    bot_w = 120
    shaft_half_w = (bot_w + (top_w - bot_w) * (1.0 - (y / h))**1.5) / 2.0
    bone_mask = (x >= (w/2 - shaft_half_w)) & (x <= (w/2 + shaft_half_w)) & (y > 30)
    
    # Knee joint plate at top
    joint_plate = (y <= 50) & (x >= (w/2 - shaft_half_w)) & (x <= (w/2 + shaft_half_w))
    img[joint_plate] = 0.75 + 0.1 * np.random.randn(*img[joint_plate].shape)
    
    # Bone density: cortex + trabecular marrow
    cortex_t = 16
    cortex_mask = bone_mask & ((x < (w/2 - shaft_half_w + cortex_t)) | (x > (w/2 + shaft_half_w - cortex_t)))
    marrow_mask = bone_mask & (~cortex_mask)
    
    img[marrow_mask] = 0.55 + 0.04 * np.random.randn(*img[marrow_mask].shape)
    img[cortex_mask] = 0.85 + 0.03 * np.random.randn(*img[cortex_mask].shape)
    
    # Add oval lytic lesion (Non-Ossifying Fibroma) in middle-left proximal tibia
    lesion_cy, lesion_cx = 240, 160
    lesion_ry, lesion_rx = 45, 28
    dist = ((y - lesion_cy)/lesion_ry)**2 + ((x - lesion_cx)/lesion_rx)**2
    
    # Dark lytic cavity inside lesion
    lytic_core = dist <= 1.0
    img[lytic_core] = img[lytic_core] * 0.45 + 0.05 * np.random.randn(*img[lytic_core].shape)
    
    # Sclerotic margin rim (bright border around lesion)
    sclerotic_rim = (dist > 0.85) & (dist <= 1.25) & bone_mask
    img[sclerotic_rim] = np.clip(img[sclerotic_rim] * 1.35, 0.0, 1.0)
    
    img = np.clip(img, 0.0, 1.0)
    return img, (lesion_cy, lesion_cx, lesion_ry, lesion_rx)

def detect_focused_tumor_region(gray: np.ndarray):
    """
    High-precision bone oncology lesion detector.
    Focuses tightly and exclusively on the pathological tumor/lesion region,
    matching clinical oncology heatmaps (Image 1 & Image 2).
    """
    H, W = gray.shape
    
    # 1. Bone envelope
    bone_thresh = max(0.15, float(np.percentile(gray, 25)))
    bone_bin = gray > bone_thresh
    bone_filled = ndimage.binary_fill_holes(bone_bin)
    bone_filled = morphology.closing(bone_filled, morphology.disk(6))
    
    # Remove image boundary padding
    border_mask = np.ones((H, W), dtype=np.float32)
    b_y, b_x = int(0.08 * H), int(0.08 * W)
    border_mask[:b_y, :] = 0.0
    border_mask[-b_y:, :] = 0.0
    border_mask[:, :b_x] = 0.0
    border_mask[:, -b_x:] = 0.0
    border_mask = ndimage.gaussian_filter(border_mask, sigma=4)
    
    bone_valid = bone_filled & (border_mask > 0.5)
    
    if np.sum(bone_valid) < 200:
        return np.zeros((H, W), dtype=np.float32), (0, 0, 0, 0)
        
    # 2. Multi-scale Difference of Gaussians (DoG) for focal lytic and sclerotic lesions
    # Lytic lesions are local dark spots (negative DoG); blastic/chondroid matrix are local bright spots (positive DoG)
    dog_small = ndimage.gaussian_filter(gray, sigma=4) - ndimage.gaussian_filter(gray, sigma=18)
    dog_med = ndimage.gaussian_filter(gray, sigma=8) - ndimage.gaussian_filter(gray, sigma=32)
    dog_large = ndimage.gaussian_filter(gray, sigma=14) - ndimage.gaussian_filter(gray, sigma=48)
    
    # Focal lucency (osteolytic destruction): where image is darker than local surround inside bone
    focal_lucency = np.maximum(0, -dog_med) * 1.5 + np.maximum(0, -dog_large) * 1.2 + np.maximum(0, -dog_small) * 0.8
    # Focal sclerosis (osteoid/chondroid matrix): where image is locally brighter
    focal_sclerosis = np.maximum(0, dog_med) * 1.2 + np.maximum(0, dog_large) * 1.0
    
    # 3. Local texture entropy & variance inside bone
    local_mean = ndimage.uniform_filter(gray, size=15)
    local_sqr = ndimage.uniform_filter(gray**2, size=15)
    local_var = np.maximum(0, local_sqr - local_mean**2)
    
    # 4. Periosteal reaction & lateral cortex bulging
    row_w = np.sum(bone_filled, axis=1)
    valid_rows = row_w > 10
    med_w = np.median(row_w[valid_rows]) if np.any(valid_rows) else W * 0.3
    protrusion = np.zeros((H, W), dtype=np.float32)
    for y_idx in range(H):
        if row_w[y_idx] > med_w * 1.20:
            protrusion[y_idx, bone_filled[y_idx]] = (row_w[y_idx] - med_w) / (med_w + 1e-5)
            
    # Combine lesion signals inside valid bone
    # Suppress top/bottom articular joint plates (top 15% and bottom 10% of bone rows)
    bone_y_indices = np.where(np.any(bone_filled, axis=1))[0]
    joint_suppression = np.ones((H, W), dtype=np.float32)
    if len(bone_y_indices) > 20:
        top_bone_y = bone_y_indices[0]
        bot_bone_y = bone_y_indices[-1]
        bone_len = bot_bone_y - top_bone_y
        # Soft suppression for top joint articular line
        for y_i in range(top_bone_y, min(H, top_bone_y + int(bone_len * 0.18))):
            factor = (y_i - top_bone_y) / (bone_len * 0.18)
            joint_suppression[y_i, :] *= (factor ** 1.5)
            
    lesion_signal = (
        2.5 * focal_lucency + 
        1.5 * focal_sclerosis + 
        1.8 * local_var + 
        2.0 * protrusion
    ) * bone_valid * border_mask * joint_suppression
    
    # Smooth to find dominant lesion core
    lesion_smooth = ndimage.gaussian_filter(lesion_signal, sigma=6)
    
    max_val = np.max(lesion_smooth[bone_valid]) if np.any(bone_valid) else 0.0
    med_val = np.median(lesion_smooth[bone_valid]) if np.any(bone_valid) else 0.0
    
    if max_val < 0.012 or (max_val - med_val) < 0.008:
        # Normal bone - no lesion
        return np.zeros((H, W), dtype=np.float32), (0, 0, 0, 0)
        
    # Find peak location of lesion
    peak_y, peak_x = np.unravel_index(np.argmax(lesion_smooth * bone_valid), (H, W))
    
    # Determine lesion spatial extent (radius / bounding ellipse)
    lesion_roi_mask = (lesion_smooth > (med_val + 0.35 * (max_val - med_val))) & bone_valid
    roi_y, roi_x = np.where(lesion_roi_mask)
    if len(roi_y) > 20:
        rad_y = max(25.0, float(np.std(roi_y) * 2.2))
        rad_x = max(20.0, float(np.std(roi_x) * 2.2))
    else:
        rad_y = 40.0
        rad_x = 35.0
        
    # Create tightly focused radial/elliptical Gaussian heatmap centered on the lesion
    y_grid, x_grid = np.mgrid[:H, :W]
    normalized_dist_sq = ((y_grid - peak_y) / rad_y)**2 + ((x_grid - peak_x) / rad_x)**2
    
    # High-intensity focused core with smooth falloff
    focused_cam = np.exp(-0.5 * normalized_dist_sq * 2.0)
    
    # Multiply by bone mask and local lesion signal enhancement
    focused_cam = focused_cam * (0.4 + 0.6 * (lesion_smooth / (max_val + 1e-6)))
    focused_cam = focused_cam * bone_valid
    
    # Non-linear contrast curve: outside lesion drops quickly to deep blue (0), inside lesion reaches intense red (1)
    focused_cam = np.where(normalized_dist_sq < 2.5, focused_cam, focused_cam * np.exp(-3.0 * (normalized_dist_sq - 2.5)))
    focused_cam = np.clip(focused_cam, 0.0, 1.0)
    
    c_min, c_max = np.min(focused_cam), np.max(focused_cam)
    if c_max > 0.1:
        focused_cam = (focused_cam - c_min) / (c_max - c_min + 1e-6)
        
    return focused_cam, (int(peak_y), int(peak_x), int(rad_y), int(rad_x))

img, ground_truth = create_synthetic_tibial_lytic_lesion()
cam, roi = detect_focused_tumor_region(img)
print(f"Ground Truth Lesion center: ({ground_truth[0]}, {ground_truth[1]})")
print(f"Detected Lesion ROI: center=({roi[0]}, {roi[1]}), radii=({roi[2]}, {roi[3]})")
print(f"CAM stats: min={cam.min():.3f}, max={cam.max():.3f}, mean in lesion={cam[img < 0.4].mean():.3f}")
