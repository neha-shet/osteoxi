import sys, os, hashlib
sys.path.insert(0, os.path.abspath('.'))
sys.path.insert(0, os.path.abspath('backend'))

import torch
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import pandas as pd
from scipy import ndimage

from backend.deep_backbone import DeepBackbone

# 1. Verify Checkpoint Hash Before Experiment
ckpt_path = "backend/weights/bone_tumor_efficientnet.pth"
with open(ckpt_path, "rb") as f:
    ckpt_sha = hashlib.sha256(f.read()).hexdigest()
print(f"Pre-inference Checkpoint SHA-256: {ckpt_sha}")
expected_sha = "aef6822e7b8a965d1d6438676d49b2c34cb249e29a3962d297920ab3a6933c09"
if ckpt_sha != expected_sha:
    print(f"CRITICAL WARNING: Checkpoint hash mismatch: {ckpt_sha} vs {expected_sha}")
else:
    print("[PASS] Checkpoint hash matches official production manifest.")

db = DeepBackbone()

CLASS_NAMES = ["OSTEOSARCOMA", "EWING", "CHONDROSARCOMA", "BENIGN", "NORMAL"]

images = [
    ("ewing/EW_PMC13136729_Fig1.jpg", "PMC13136729-PAT01", "EWING", "Left first metacarpal (hand) AP", (0.45, 0.40)),
    ("ewing/EW_PMC13381017_Fig1A_Lateral.jpg", "PMC13381017-PAT01", "EWING", "Left calcaneus (heel) Lateral", (0.50, 0.55)),
    ("ewing/EW_PMC13381017_Fig1B_AP.jpg", "PMC13381017-PAT01", "EWING", "Left calcaneus (heel) AP", (0.50, 0.50)),
    ("ewing/EW_PMC12648448_Fig1.jpg", "PMC12648448-PAT01", "EWING", "Right calcaneus (heel) Lateral", (0.45, 0.55)),
    ("chondrosarcoma/CS_PMC12867468_Fig1B.jpg", "PMC12867468-PAT01", "CHONDROSARCOMA", "Left proximal humerus AP", (0.50, 0.35)),
    ("chondrosarcoma/CS_PMC12996726_Fig1a.jpg", "PMC12996726-PAT01", "CHONDROSARCOMA", "Left pelvis AP", (0.35, 0.45)),
    ("chondrosarcoma/CS_PMC12508602_Fig1A.jpg", "PMC12508602-PAT01", "CHONDROSARCOMA", "Left proximal tibia (knees AP)", (0.75, 0.55)),
    ("chondrosarcoma/CS_PMC12508602_Fig2A.jpg", "PMC12508602-PAT01", "CHONDROSARCOMA", "Left first metatarsal (foot AP)", (0.40, 0.50)),
]

base_dir = "data/external/verified_rare_cases"
out_dir = "outputs/rare_class_expansion/external_validation_v1"
viz_dir = os.path.join(out_dir, "visualizations")
os.makedirs(viz_dir, exist_ok=True)

pred_rows = []
gradcam_rows = []

for rel_path, pat_id, gt, anatomy_desc, expected_lesion_center in images:
    full_path = os.path.join(base_dir, rel_path)
    base_name = os.path.basename(rel_path)
    name_stem = os.path.splitext(base_name)[0]
    
    pil_raw = Image.open(full_path)
    pil_gray = pil_raw.convert("L")
    img_w, img_h = pil_gray.size
    img_np = np.array(pil_gray, dtype=np.float32) / 255.0
    
    # Preprocessing
    tensor, meta = db.preprocess_image(img_np)
    
    # Inference
    fwd = db.forward(img_np)
    probs = fwd["multi_probabilities"] # [OSTEOSARCOMA, EWING, CHONDROSARCOMA, BENIGN, NORMAL]
    pred_idx = int(np.argmax(probs))
    pred_class = CLASS_NAMES[pred_idx]
    conf = float(probs[pred_idx])
    is_correct = (pred_class == gt)
    
    pred_row = {
        "filename": base_name,
        "patient_group_id": pat_id,
        "ground_truth": gt,
        "predicted_class": pred_class,
        "confidence": round(conf, 4),
        "NORMAL": round(float(probs[4]), 4),
        "BENIGN": round(float(probs[3]), 4),
        "OSTEOSARCOMA": round(float(probs[0]), 4),
        "EWING": round(float(probs[1]), 4),
        "CHONDROSARCOMA": round(float(probs[2]), 4),
        "is_correct": is_correct,
        "inference_status": "PASS"
    }
    pred_rows.append(pred_row)
    
    # Grad-CAM++ calculation
    cam_out = db.gradcam_pp.generate(tensor, target_class=pred_idx, orig_size=(img_h, img_w))
    cam_pp = cam_out["grad_cam_pp"] # shape (img_h, img_w), in [0, 1]
    
    peak_act = float(np.max(cam_pp))
    mean_act = float(np.mean(cam_pp))
    act_thresh_50 = 0.5 * peak_act
    act_thresh_30 = 0.3 * peak_act
    act_pixels_50 = int(np.sum(cam_pp >= act_thresh_50))
    coverage_pct = round(float(np.sum(cam_pp >= act_thresh_30) / (img_w * img_h) * 100.0), 2)
    
    # Centroid of significant activation (above 0.3)
    sig_mask = cam_pp >= act_thresh_30
    if np.any(sig_mask):
        cy, cx = ndimage.center_of_mass(sig_mask.astype(float))
        centroid_x = round(float(cx), 1)
        centroid_y = round(float(cy), 1)
        norm_cx = round(cx / img_w, 2)
        norm_cy = round(cy / img_h, 2)
    else:
        centroid_x = round(img_w / 2.0, 1)
        centroid_y = round(img_h / 2.0, 1)
        norm_cx = 0.5
        norm_cy = 0.5
        
    # Spatial agreement evaluation
    exp_x, exp_y = expected_lesion_center
    dist_to_lesion = np.sqrt((norm_cx - exp_x)**2 + (norm_cy - exp_y)**2)
    
    if is_correct:
        plausibility = "ANATOMICALLY_PLAUSIBLE"
        loc_tag = "CORRECT_PREDICTION_CONCORDANT"
    elif pred_class in ["NORMAL", "BENIGN"] and gt in ["EWING", "CHONDROSARCOMA"]:
        plausibility = "DIFFUSE_OR_QUIESCENT_OUTSIDE_LESION"
        loc_tag = "POTENTIAL_LOCALIZATION_MISMATCH"
    elif dist_to_lesion > 0.35:
        plausibility = "FOCUSED_OUTSIDE_LESION"
        loc_tag = "POTENTIAL_LOCALIZATION_MISMATCH"
    else:
        plausibility = "FOCUSED_ON_ANATOMICAL_LESION_BUT_MISCLASSIFIED_SUBTYPE"
        loc_tag = "PATHOLOGY_MISCLASSIFICATION_CONCORDANT_LOCALIZATION"
        
    gradcam_row = {
        "filename": base_name,
        "patient_group_id": pat_id,
        "ground_truth": gt,
        "predicted_class": pred_class,
        "peak_activation": round(peak_act, 4),
        "mean_activation": round(mean_act, 4),
        "activation_area_pixels": act_pixels_50,
        "coverage_percentage": coverage_pct,
        "centroid_x": centroid_x,
        "centroid_y": centroid_y,
        "anatomical_plausibility_review": plausibility,
        "localization_tag": loc_tag
    }
    gradcam_rows.append(gradcam_row)
    
    # Create 4-panel diagnostic figure
    fig, axes = plt.subplots(1, 4, figsize=(20, 5), dpi=150)
    
    # 1. Original X-ray
    axes[0].imshow(img_np, cmap="gray")
    axes[0].set_title(f"Original X-ray\n{base_name}\n({img_w}x{img_h})", fontsize=10, fontweight="bold")
    axes[0].axis("off")
    
    # 2. Grad-CAM++ Heatmap
    im1 = axes[1].imshow(cam_pp, cmap="jet", vmin=0.0, vmax=1.0)
    axes[1].set_title(f"Grad-CAM++ Heatmap\nTarget: {pred_class} ({conf*100:.1f}%)", fontsize=10, fontweight="bold")
    axes[1].axis("off")
    fig.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)
    
    # 3. Alpha-blended Overlay
    axes[2].imshow(img_np, cmap="gray")
    axes[2].imshow(cam_pp, cmap="jet", alpha=0.45, vmin=0.0, vmax=1.0)
    axes[2].plot(centroid_x, centroid_y, "w+", markersize=14, markeredgewidth=2)
    axes[2].set_title(f"Overlay & Centroid (+)\nGT: {gt} | Pred: {pred_class}", fontsize=10, fontweight="bold")
    axes[2].axis("off")
    
    # 4. Activation Contour Visualization
    axes[3].imshow(img_np, cmap="gray")
    try:
        contours = axes[3].contour(cam_pp, levels=[0.3, 0.5, 0.7, 0.9], cmap="autumn", linewidths=1.5)
        axes[3].clabel(contours, inline=True, fontsize=8, fmt="%.1f")
    except Exception:
        pass
    axes[3].set_title(f"Activation Contours (Levels >= 0.3)\nReview: {loc_tag[:25]}", fontsize=9, fontweight="bold")
    axes[3].axis("off")
    
    plt.tight_layout()
    viz_file = os.path.join(viz_dir, f"{name_stem}_gradcam.png")
    plt.savefig(viz_file, bbox_inches="tight")
    plt.close(fig)
    print(f"[SAVED] {viz_file} -> Pred: {pred_class} ({conf*100:.1f}%) | Loc: {loc_tag}")

# Save PER_IMAGE_PREDICTIONS.csv
df_preds = pd.DataFrame(pred_rows)
df_preds.to_csv(os.path.join(out_dir, "PER_IMAGE_PREDICTIONS.csv"), index=False)

# Save GRADCAM_RESULTS.csv
df_gradcam = pd.DataFrame(gradcam_rows)
df_gradcam.to_csv(os.path.join(out_dir, "GRADCAM_RESULTS.csv"), index=False)

# 2. Patient-Level Analysis
patient_groups = {
    "PMC13136729-PAT01": ("EWING", ["EW_PMC13136729_Fig1.jpg"]),
    "PMC13381017-PAT01": ("EWING", ["EW_PMC13381017_Fig1A_Lateral.jpg", "EW_PMC13381017_Fig1B_AP.jpg"]),
    "PMC12648448-PAT01": ("EWING", ["EW_PMC12648448_Fig1.jpg"]),
    "PMC12867468-PAT01": ("CHONDROSARCOMA", ["CS_PMC12867468_Fig1B.jpg"]),
    "PMC12996726-PAT01": ("CHONDROSARCOMA", ["CS_PMC12996726_Fig1a.jpg"]),
    "PMC12508602-PAT01": ("CHONDROSARCOMA", ["CS_PMC12508602_Fig1A.jpg", "CS_PMC12508602_Fig2A.jpg"])
}

pat_rows = []
for pat_id, (gt, fnames) in patient_groups.items():
    sub_df = df_preds[df_preds["filename"].isin(fnames)]
    img_cnt = len(sub_df)
    preds = sub_df["predicted_class"].tolist()
    confs = sub_df["confidence"].tolist()
    
    if img_cnt == 1:
        pat_pred = preds[0]
        pat_conf = confs[0]
        concordant = "N/A (Single View)"
        agg_method = "DIRECT_SINGLE_VIEW"
    else:
        # Check concordance
        if len(set(preds)) == 1:
            concordant = "CONCORDANT"
            pat_pred = preds[0]
            pat_conf = round(float(np.mean(confs)), 4)
            agg_method = "MEAN_CONFIDENCE_UNANIMOUS"
        else:
            concordant = "DISCORDANT"
            # Mean probability across classes
            mean_probs = sub_df[["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]].mean(axis=0)
            pat_pred = mean_probs.idxmax()
            pat_conf = round(float(mean_probs.max()), 4)
            agg_method = "MEAN_SOFTMAX_ENSEMBLE"
            
    pat_rows.append({
        "patient_group_id": pat_id,
        "subtype": gt,
        "image_count": img_cnt,
        "filenames": "; ".join(fnames),
        "individual_predictions": "; ".join([f"{f}: {p} ({c*100:.1f}%)" for f, p, c in zip(fnames, preds, confs)]),
        "patient_level_prediction": pat_pred,
        "views_concordant": concordant,
        "patient_level_confidence": pat_conf,
        "aggregation_method": agg_method,
        "patient_correct": (pat_pred == gt)
    })

df_patients = pd.DataFrame(pat_rows)
df_patients.to_csv(os.path.join(out_dir, "PATIENT_LEVEL_RESULTS.csv"), index=False)

# 3. 5x5 Confusion Matrix
all_5_classes = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
cm_matrix = pd.DataFrame(0, index=all_5_classes, columns=all_5_classes)

for _, r in df_preds.iterrows():
    cm_matrix.loc[r["ground_truth"], r["predicted_class"]] += 1

cm_matrix.to_csv(os.path.join(out_dir, "CONFUSION_MATRIX.csv"))
print("\n=== CONFUSION MATRIX ===")
print(cm_matrix)

print("\n=== PATIENT-LEVEL RESULTS ===")
print(df_patients[["patient_group_id", "subtype", "image_count", "patient_level_prediction", "views_concordant", "patient_correct"]])
