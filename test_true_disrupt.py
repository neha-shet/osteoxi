import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage
from skimage import morphology
from backend.clinical_cases import ClinicalCaseLibrary

lib = ClinicalCaseLibrary()

def calculate_true_cortical_disruption(gray: np.ndarray, mask: np.ndarray) -> float:
    if np.sum(mask) == 0:
        return 0.05
        
    bone_bin = gray > max(0.12, float(np.percentile(gray, 25)))
    bone_filled = ndimage.binary_fill_holes(bone_bin)
    bone_filled = morphology.closing(bone_filled, morphology.disk(6))
    
    # Outer cortical shell band (4 pixels wide)
    cortex_band = bone_filled & (~morphology.erosion(bone_filled, morphology.disk(4)))
    
    # Measure fraction of lesion that disrupts/infiltrates the cortical shell
    lesion_in_cortex = np.sum(mask & cortex_band)
    lesion_total = np.sum(mask)
    
    # Also check if lesion extends OUTSIDE the original bone boundary (extra-cortical soft tissue mass)
    extracortical = np.sum(mask & (~bone_filled))
    
    cortex_disruption = (lesion_in_cortex + 1.5 * extracortical) / max(1.0, lesion_total)
    return float(np.clip(cortex_disruption * 2.2, 0.05, 0.95))

print("=== BENCHMARK CLINICAL CASES ===")
for case in lib.cases:
    img = lib.render_case_image(case)
    # auto segment
    from backend.radiomics_engine import RadiomicsEngine
    re = RadiomicsEngine()
    m = re._auto_segment_lesion(img)
    disrupt = calculate_true_cortical_disruption(img, m)
    print(f"{case['id']:<14} [{case['category']:<20}]: Cortical Disruption = {disrupt:.3f}")

# Synthetic normal bone
h, w = 384, 384
clean_normal = np.zeros((h, w), dtype=np.float32)
for y in range(h):
    for x in range(w):
        if 140 <= x <= 240:
            dist = abs(x - 190) / 50.0
            clean_normal[y, x] = 0.70 if dist > 0.7 else 0.40
m_clean = re._auto_segment_lesion(clean_normal)
disrupt_clean = calculate_true_cortical_disruption(clean_normal, m_clean)
print(f"{'SYNTH-NORMAL':<14} [{'Normal Bone':<20}]: Cortical Disruption = {disrupt_clean:.3f}")
