import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from scipy import ndimage
from skimage import filters, morphology, measure, feature

from backend.clinical_cases import ClinicalCaseLibrary
from backend.radiomics_engine import RadiomicsEngine

def compute_lesion_anomaly_map(image_np: np.ndarray):
    """
    Computes accurate, localized bone tumor anomaly map on any radiograph.
    Detects focal lytic destruction, sclerotic matrix, periosteal reactions,
    and high-entropy cortical breaches.
    """
    if image_np.ndim == 3:
        gray = np.mean(image_np[:, :, :3], axis=2)
    else:
        gray = image_np.copy()
    if gray.max() > 1.0:
        gray = gray / 255.0
    gray = np.clip(gray, 0.0, 1.0)
    H, W = gray.shape

    # 1. Bone tissue envelope
    bone_thresh = max(0.12, float(np.percentile(gray, 30)))
    bone_mask = gray > bone_thresh
    bone_filled = ndimage.binary_fill_holes(bone_mask)
    bone_filled = morphology.binary_closing(bone_filled, morphology.disk(5))
    
    # 2. Local texture heterogeneity and variance
    local_mean = ndimage.uniform_filter(gray, size=15)
    local_sqr = ndimage.uniform_filter(gray**2, size=15)
    local_var = np.maximum(0, local_sqr - local_mean**2)
    
    # 3. High-pass gradient / cortical edge disruption
    grad_x = ndimage.sobel(gray, axis=1)
    grad_y = ndimage.sobel(gray, axis=0)
    grad_mag = np.hypot(grad_x, grad_y)
    
    # 4. Focal radiolucency (dark cavity in bone) & focal sclerosis (dense mineralized matrix)
    # Compare local intensity with smooth shaft baseline
    shaft_baseline = ndimage.gaussian_filter(gray, sigma=25)
    focal_lucency = np.maximum(0, shaft_baseline - gray) * bone_filled
    focal_sclerosis = np.maximum(0, gray - shaft_baseline) * bone_filled
    
    # 5. Cortical contour irregularity (bulging / periosteal reaction)
    # Compute row-wise bounds of bone
    row_widths = np.sum(bone_filled, axis=1)
    valid_rows = row_widths > 10
    med_w = np.median(row_widths[valid_rows]) if np.any(valid_rows) else W * 0.3
    
    protrusion = np.zeros((H, W), dtype=np.float32)
    for y in range(H):
        if row_widths[y] > med_w * 1.15:
            protrusion[y, bone_filled[y]] = (row_widths[y] - med_w) / (med_w + 1e-5)
    
    # Combine anomaly signals inside bone
    anomaly_raw = (
        1.8 * local_var + 
        1.2 * focal_lucency + 
        1.0 * focal_sclerosis + 
        1.5 * (grad_mag * bone_filled) + 
        1.2 * protrusion
    )
    
    # Suppress outside bone tissue and image boundaries
    border_mask = np.ones((H, W), dtype=np.float32)
    b_size = int(0.06 * min(H, W))
    border_mask[:b_size, :] = 0.0
    border_mask[-b_size:, :] = 0.0
    border_mask[:, :b_size] = 0.0
    border_mask[:, -b_size:] = 0.0
    border_mask = ndimage.gaussian_filter(border_mask, sigma=4)
    
    anomaly_gated = anomaly_raw * bone_filled * border_mask
    
    # Smooth to form coherent radiological lesion activation
    anomaly_smooth = ndimage.gaussian_filter(anomaly_gated, sigma=8)
    
    a_min, a_max = np.min(anomaly_smooth), np.max(anomaly_smooth)
    if a_max - a_min > 1e-6:
        anomaly_norm = (anomaly_smooth - a_min) / (a_max - a_min)
    else:
        anomaly_norm = np.zeros((H, W), dtype=np.float32)
        
    return anomaly_norm, bone_filled

lib = ClinicalCaseLibrary()
for i, case in enumerate(lib.cases):
    img = lib.render_case_image(case)
    anom, bone = compute_lesion_anomaly_map(img)
    py, px = np.unravel_index(np.argmax(anom), anom.shape)
    print(f"Case {i+1} ({case['category']}): Peak at y={py}, x={px} (Center={img.shape[0]//2})")
