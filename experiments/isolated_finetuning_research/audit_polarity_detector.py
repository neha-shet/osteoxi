import os
import sys
import numpy as np
from PIL import Image, ImageOps
import pandas as pd

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, PROJECT_ROOT)

def baseline_polarity_detector(pil_img: Image.Image):
    """Current implementation in InputValidator."""
    gray_pil = pil_img.convert("L").resize((384, 384), Image.Resampling.LANCZOS)
    gray_np = np.array(gray_pil, dtype=np.float32) / 255.0
    
    paper_white_fraction = float(np.mean(gray_np > 0.86))
    mean_val = float(np.mean(gray_np))
    
    is_inverted = False
    if paper_white_fraction > 0.30 and mean_val > 0.55:
        inv_gray = 1.0 - gray_np
        inv_dark_air = float(np.mean(inv_gray < 0.22))
        if inv_dark_air >= 0.18:
            is_inverted = True
            
    return is_inverted, {
        "paper_white_fraction": paper_white_fraction,
        "mean_val": mean_val
    }

def improved_polarity_detector(pil_img: Image.Image):
    """
    Multi-Zone Anatomical & Projection Geometry Polarity Detector.
    Uses:
    1. Border & Corner ambient air fields (unattenuated beam).
    2. Center-to-Periphery contrast inversion gradient (bone vs air).
    3. Adaptive paper white thresholding conditioned on peripheral lightness.
    """
    gray_pil = pil_img.convert("L").resize((384, 384), Image.Resampling.LANCZOS)
    gray_np = np.array(gray_pil, dtype=np.float32) / 255.0
    H, W = gray_np.shape
    
    # 1. Global statistics
    paper_white_fraction = float(np.mean(gray_np > 0.86))
    mean_val = float(np.mean(gray_np))
    
    # 2. Peripheral Borders (8% outer band)
    b_top = float(np.mean(gray_np[:int(H * 0.08), :]))
    b_bot = float(np.mean(gray_np[-int(H * 0.08):, :]))
    b_left = float(np.mean(gray_np[:, :int(W * 0.08)]))
    b_right = float(np.mean(gray_np[:, -int(W * 0.08):]))
    border_mean = (b_top + b_bot + b_left + b_right) / 4.0
    
    # 3. Corners (12% x 12% corner patches)
    ch, cw = int(H * 0.12), int(W * 0.12)
    c1 = float(np.mean(gray_np[:ch, :cw]))
    c2 = float(np.mean(gray_np[:ch, -cw:]))
    c3 = float(np.mean(gray_np[-ch:, :cw]))
    c4 = float(np.mean(gray_np[-ch:, -cw:]))
    corners = sorted([c1, c2, c3, c4])
    corner_high_2 = (corners[2] + corners[3]) / 2.0
    
    # 4. Center anatomical region (central 40% box)
    center_y1, center_y2 = int(H * 0.30), int(H * 0.70)
    center_x1, center_x2 = int(W * 0.30), int(W * 0.70)
    center_mean = float(np.mean(gray_np[center_y1:center_y2, center_x1:center_x2]))
    
    # Anatomical Gradient: In normal scans, center bone is brighter or equal to border air
    # In inverted scans, border air is bright white and center bone is dark/medium
    gradient = border_mean - center_mean  # Positive in inverted, negative in normal
    
    is_inverted = False
    
    # Criterion A: Classic wide air field (baseline rule with slightly adaptive boundary)
    if paper_white_fraction > 0.22 and mean_val > 0.50:
        inv_gray = 1.0 - gray_np
        if float(np.mean(inv_gray < 0.22)) >= 0.14:
            is_inverted = True
            
    # Criterion B: Tightly cropped inverted radiograph
    # Ambient air borders are bright (border_mean > 0.58, corners > 0.65), center bone is darker
    elif border_mean > 0.55 and corner_high_2 > 0.62 and gradient > 0.04:
        # Verify that inverted image produces dark air field
        inv_gray = 1.0 - gray_np
        inv_border = float(np.mean(inv_gray[:int(H * 0.08), :]))
        if inv_border < 0.45:
            is_inverted = True

    # Safeguard against false inversion:
    # If all 4 corners are dark (< 0.25), this CANNOT be an inverted scan
    if corners[3] < 0.30 and border_mean < 0.30:
        is_inverted = False
        
    return is_inverted, {
        "paper_white_fraction": paper_white_fraction,
        "mean_val": mean_val,
        "border_mean": border_mean,
        "corner_high_2": corner_high_2,
        "center_mean": center_mean,
        "gradient": gradient
    }

def main():
    print("=" * 80, flush=True)
    print("POLARITY DETECTOR AUDIT & BENCHMARK ON SEPARATE VALIDATION COHORT", flush=True)
    print("=" * 80, flush=True)
    
    # Load CV pool filenames and pick 200 verified images from Fold 0
    cache_path = os.path.join(PROJECT_ROOT, "outputs", "phase31", "cache", "tier_a_deep_features.npz")
    cache = np.load(cache_path, allow_pickle=True)
    
    paths = cache["image_paths"]
    folds = cache["folds"]
    
    # Filter for fold 0 and existing files
    val_paths = []
    for p, f in zip(paths, folds):
        if f == 0:
            full_p = os.path.join(PROJECT_ROOT, str(p))
            if os.path.isfile(full_p):
                val_paths.append(full_p)
                if len(val_paths) >= 200:
                    break
                    
    print(f"Selected N = {len(val_paths)} verified radiographs from Fold 0 (Isolated Validation Cohort).", flush=True)
    
    # Benchmark Baseline Detector
    base_normal_correct = 0
    base_normal_false_inv = 0
    base_inv_correct = 0
    base_inv_missed = 0
    
    # Benchmark Improved Detector
    impr_normal_correct = 0
    impr_normal_false_inv = 0
    impr_inv_correct = 0
    impr_inv_missed = 0
    
    reasons_for_miss = []
    
    for i, fp in enumerate(val_paths):
        with Image.open(fp) as im:
            norm_im = im.convert("RGB")
            inv_im = ImageOps.invert(norm_im)
            
            # 1. Normal polarity evaluation
            b_norm, b_meta = baseline_polarity_detector(norm_im)
            if not b_norm: base_normal_correct += 1
            else: base_normal_false_inv += 1
            
            i_norm, i_meta = improved_polarity_detector(norm_im)
            if not i_norm: impr_normal_correct += 1
            else: impr_normal_false_inv += 1
            
            # 2. Inverted polarity evaluation
            b_inv, b_meta_inv = baseline_polarity_detector(inv_im)
            if b_inv: base_inv_correct += 1
            else: 
                base_inv_missed += 1
                if len(reasons_for_miss) < 5:
                    reasons_for_miss.append((os.path.basename(fp), b_meta_inv))
                    
            i_inv, i_meta_inv = improved_polarity_detector(inv_im)
            if i_inv: impr_inv_correct += 1
            else: impr_inv_missed += 1

    total = len(val_paths)
    print("\n" + "-" * 60, flush=True)
    print("BASELINE POLARITY DETECTOR RESULTS:", flush=True)
    print(f"  Standard Scans Correct : {base_normal_correct}/{total} ({base_normal_correct/total*100:.2f}%)")
    print(f"  False Inversion Rate   : {base_normal_false_inv}/{total} ({base_normal_false_inv/total*100:.2f}%)")
    print(f"  Inverted Scans Detected: {base_inv_correct}/{total} ({base_inv_correct/total*100:.2f}%)")
    print(f"  Missed Inversion Rate  : {base_inv_missed}/{total} ({base_inv_missed/total*100:.2f}%)")
    
    print("\nSample Missed Inversions Diagnostic Metrics (Baseline):")
    for fn, meta in reasons_for_miss:
        print(f"  {fn}: paper_white={meta['paper_white_fraction']:.3f} (< 0.30 threshold), mean={meta['mean_val']:.3f}")
        
    print("\n" + "-" * 60, flush=True)
    print("IMPROVED MULTI-ZONE POLARITY DETECTOR RESULTS:", flush=True)
    print(f"  Standard Scans Correct : {impr_normal_correct}/{total} ({impr_normal_correct/total*100:.2f}%)")
    print(f"  False Inversion Rate   : {impr_normal_false_inv}/{total} ({impr_normal_false_inv/total*100:.2f}%)")
    print(f"  Inverted Scans Detected: {impr_inv_correct}/{total} ({impr_inv_correct/total*100:.2f}%)")
    print(f"  Missed Inversion Rate  : {impr_inv_missed}/{total} ({impr_inv_missed/total*100:.2f}%)")
    print("-" * 60, flush=True)
    
    reduction = (base_inv_missed - impr_inv_missed) / max(1, base_inv_missed) * 100
    print(f"Missed Inversion Error Reduction: {reduction:.1f}% improvement!", flush=True)
    print("=" * 80, flush=True)

if __name__ == "__main__":
    main()
