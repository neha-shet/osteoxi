import os, sys, numpy as np
from PIL import Image
from scipy import ndimage
from skimage import morphology, feature, measure, filters
sys.path.insert(0, 'backend')
from gradcam_pp import GradCAMPlusPlus

def segment_mineralized_bone(gray: np.ndarray) -> np.ndarray:
    """
    Precisely segment mineralized osseous bone structures, rejecting soft tissue muscular envelopes.
    """
    h, w = gray.shape
    # Non-zero tissue mask
    tissue_mask = gray > 0.05
    if not np.any(tissue_mask):
        return np.zeros((h, w), dtype=bool)
    
    # Otsu threshold specifically on tissue pixels separates bone from soft tissue
    thresh = filters.threshold_otsu(gray[tissue_mask])
    # Lower bound safety
    thresh = max(0.18, float(thresh * 0.75))
    
    bone_bin = gray >= thresh
    bone_filled = ndimage.binary_fill_holes(bone_bin)
    bone_clean = morphology.remove_small_objects(bone_filled, min_size=int(h * w * 0.005))
    bone_clean = morphology.closing(bone_clean, morphology.disk(max(2, int(min(h, w) * 0.015))))
    return bone_clean

def detect_bone_lesion(gray: np.ndarray, bone_mask: np.ndarray) -> np.ndarray:
    """
    Detects focal bone lesions (lytic cavities, sclerotic matrix, cortical destruction)
    specifically within mineralized bone columns, without suppressing metaphyses.
    """
    h, w = gray.shape
    if np.sum(bone_mask) < 200:
        return np.zeros((h, w), dtype=np.uint8)

    # Multi-scale local deviation from smooth medullary baseline
    bone_pixels = gray.copy()
    bone_pixels[~bone_mask] = np.median(gray[bone_mask])

    # 1D longitudinal smoothing along bone axis
    bone_long_smooth = ndimage.gaussian_filter(bone_pixels, sigma=(max(5, int(h * 0.05)), max(2, int(w * 0.015))))
    
    # 1. Focal lytic darkening
    lytic = np.maximum(0, bone_long_smooth - bone_pixels) * bone_mask
    
    # 2. Focal sclerotic brightening
    sclerotic = np.maximum(0, bone_pixels - bone_long_smooth) * bone_mask
    
    # 3. High-frequency texture / trabecular disruption
    local_mean = ndimage.uniform_filter(bone_pixels, size=max(5, int(min(h, w) * 0.04)))
    local_sqr = ndimage.uniform_filter(bone_pixels**2, size=max(5, int(min(h, w) * 0.04)))
    local_var = np.maximum(0, local_sqr - local_mean**2) * bone_mask

    # 4. Gradient response at cortical margins
    grad = ndimage.gaussian_gradient_magnitude(bone_pixels, sigma=2.0) * bone_mask

    # Composite lesion score (equal weighting across metaphysis and diaphysis)
    composite = (4.0 * lytic + 3.0 * sclerotic + 2.5 * local_var + 2.0 * grad)
    composite_smooth = ndimage.gaussian_filter(composite, sigma=max(3, int(min(h, w) * 0.02)))
    
    bone_scores = composite_smooth[bone_mask]
    if len(bone_scores) == 0:
        return np.zeros((h, w), dtype=np.uint8)
        
    med = np.median(bone_scores)
    p95 = np.percentile(bone_scores, 95)
    contrast = p95 - med

    if contrast < 0.08:
        return np.zeros((h, w), dtype=np.uint8)

    thresh = med + 0.40 * contrast
    cand = (composite_smooth >= thresh) & bone_mask
    cand = morphology.remove_small_objects(cand, min_size=int(h * w * 0.002))
    cand = morphology.dilation(cand, morphology.disk(max(2, int(min(h, w) * 0.015))))
    cand = morphology.closing(cand, morphology.disk(max(3, int(min(h, w) * 0.02))))
    return cand.astype(np.uint8)

# Test on the pediatric tibia image
img_path = r'C:\Users\motilal\.gemini\antigravity-ide\brain\5b570eda-bfd8-42ab-aaf8-5ad30c96438f\.user_uploaded\media_1786973635221.png'
im = Image.open(img_path).convert('L')
gray = np.array(im, dtype=np.float32) / 255.0

b_mask = segment_mineralized_bone(gray)
l_mask = detect_bone_lesion(gray, b_mask)

print(f"Pediatric Tibia: Bone Mask Pixels = {np.sum(b_mask)}, Lesion Pixels = {np.sum(l_mask)}")
if np.sum(l_mask) > 0:
    labeled = measure.label(l_mask)
    props = measure.regionprops(labeled)
    for p in props:
        y_c, x_c = p.centroid
        print(f"  -> Detected Lesion Component at y={y_c:.1f}/{gray.shape[0]}, x={x_c:.1f}/{gray.shape[1]} (Area={p.area})")

# Save visual overlay
ov = GradCAMPlusPlus.create_overlay(gray, l_mask.astype(np.float32), colormap='jet', alpha=0.5)
Image.fromarray(ov).save('tibia_lesion_detection.png')
print("Saved tibia_lesion_detection.png successfully!")
