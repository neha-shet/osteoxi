"""
OsteoXAI Controlled Preprocessing & TTA Evaluation Benchmark
Investigates 5-class model accuracy under:
- Branch A (Baseline): Active direct bilinear squashing to 224x224
- Branch B (Letterbox): Aspect-ratio-preserving isotropic scaling with centered zero-padding
- Branch C (TTA): Letterbox + Horizontal Flip + Scale TTA

Evaluates on:
1. Locked Test Split (outputs/splits/test_split_LOCKED.csv, N=390)
2. Fold 0 Out-of-Sample Validation Cohort (outputs/phase31/manifests/val.csv, N=685)
"""

import os
import sys
import time
import json
import csv
from collections import Counter, defaultdict
import numpy as np
from PIL import Image
import torch
import torch.nn.functional as F
import torchvision.transforms as T

# Project paths
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.inference_5class import (
    Investigational5ClassEnsemble,
    CLASS5_LABELS,
    CLASS5_TO_IDX,
    IDX_TO_CLASS5,
    NUM_CLASSES
)
from backend.preprocessing import letterbox_image

# Canonical Label Normalization
LABEL_MAP = {
    "normal": "NORMAL",
    "normal_bone": "NORMAL",
    "benign": "BENIGN",
    "benign_bone_lesion": "BENIGN",
    "osteosarcoma": "OSTEOSARCOMA",
    "ewing": "EWING",
    "ewings_sarcoma": "EWING",
    "chondrosarcoma": "CHONDROSARCOMA"
}

# ImageNet normalization tensors
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
NORM_MEAN_T = torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1)
NORM_STD_T = torch.tensor(IMAGENET_STD).view(1, 3, 1, 1)

# Preprocessing transforms
BASELINE_TRANSFORM = T.Compose([
    T.Resize((224, 224), interpolation=T.InterpolationMode.BILINEAR),
    T.ToTensor(),
    T.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
])


def preprocess_baseline(pil_img: Image.Image, device: torch.device) -> torch.Tensor:
    """Exact active inference preprocessing (direct bilinear squash to 224x224)."""
    rgb = pil_img.convert("RGB")
    return BASELINE_TRANSFORM(rgb).unsqueeze(0).to(device)


def preprocess_letterbox(pil_img: Image.Image, device: torch.device) -> torch.Tensor:
    """Aspect-ratio-preserving letterboxing with zero-padding to 224x224."""
    padded_np, _ = letterbox_image(pil_img, target_size=224, fill_value=0.0)
    # 3-channel RGB tensor
    rgb_np = np.stack([padded_np, padded_np, padded_np], axis=0) # [3, 224, 224]
    tensor = torch.from_numpy(rgb_np).float().unsqueeze(0).to(device) # [1, 3, 224, 224]
    tensor = (tensor - NORM_MEAN_T.to(device)) / NORM_STD_T.to(device)
    return tensor


def preprocess_letterbox_flipped(pil_img: Image.Image, device: torch.device) -> torch.Tensor:
    """Horizontally flipped letterbox for TTA."""
    flipped_img = pil_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return preprocess_letterbox(flipped_img, device)


def predict_tensor(ensemble: Investigational5ClassEnsemble, input_t: torch.Tensor) -> np.ndarray:
    """Forward pass through frozen backbone and all 25 heads; returns soft-voting probabilities [5]."""
    with torch.no_grad():
        feat = ensemble.features(input_t)
        pooled = torch.flatten(ensemble.avgpool(feat), 1)

        all_probs = []
        for (seed, fold), head in ensemble.heads.items():
            logits = head(pooled)
            probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
            all_probs.append(probs)

        ensemble_probs = np.mean(all_probs, axis=0)
    return ensemble_probs


def predict_tta(ensemble: Investigational5ClassEnsemble, pil_img: Image.Image) -> np.ndarray:
    """Test-time augmentation: letterbox + horizontal flip + 5% central crop."""
    t_std = preprocess_letterbox(pil_img, ensemble.device)
    p_std = predict_tensor(ensemble, t_std)

    t_flip = preprocess_letterbox_flipped(pil_img, ensemble.device)
    p_flip = predict_tensor(ensemble, t_flip)

    # 5% zoom crop
    w, h = pil_img.size
    crop_w, crop_h = int(w * 0.95), int(h * 0.95)
    left = (w - crop_w) // 2
    top = (h - crop_h) // 2
    cropped_img = pil_img.crop((left, top, left + crop_w, top + crop_h))
    t_crop = preprocess_letterbox(cropped_img, ensemble.device)
    p_crop = predict_tensor(ensemble, t_crop)

    # Average probabilities
    tta_probs = (p_std * 0.50) + (p_flip * 0.30) + (p_crop * 0.20)
    return tta_probs


def compute_metrics(y_true: list[int], y_pred: list[int], num_classes: int = 5):
    """Computes comprehensive per-class and overall classification metrics."""
    cm = np.zeros((num_classes, num_classes), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[t, p] += 1

    per_class = {}
    recalls = []
    f1s = []

    total_samples = len(y_true)
    correct_total = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    overall_accuracy = correct_total / total_samples if total_samples > 0 else 0.0

    for i in range(num_classes):
        cname = CLASS5_LABELS[i]
        tp = int(cm[i, i])
        fn = int(np.sum(cm[i, :]) - tp)
        fp = int(np.sum(cm[:, i]) - tp)
        tn = int(total_samples - tp - fn - fp)
        support = tp + fn

        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

        recalls.append(recall)
        f1s.append(f1)

        per_class[cname] = {
            "support": support,
            "tp": tp,
            "fn": fn,
            "fp": fp,
            "tn": tn,
            "recall_sensitivity": round(recall, 4),
            "precision_ppv": round(precision, 4),
            "specificity": round(specificity, 4),
            "f1_score": round(f1, 4)
        }

    balanced_accuracy = float(np.mean(recalls))
    macro_f1 = float(np.mean(f1s))

    return {
        "total_samples": total_samples,
        "overall_accuracy": round(overall_accuracy, 4),
        "balanced_accuracy": round(balanced_accuracy, 4),
        "macro_f1": round(macro_f1, 4),
        "confusion_matrix": cm.tolist(),
        "per_class": per_class
    }


def resolve_image_path(rel_or_abs: str, filename: str, class_name: str) -> str:
    """Finds physical image path across candidate directories."""
    candidates = [
        rel_or_abs,
        os.path.join(PROJECT_ROOT, rel_or_abs),
        os.path.join(PROJECT_ROOT, "dataset", rel_or_abs),
        os.path.join(PROJECT_ROOT, "dataset", class_name.lower(), filename),
        os.path.join(PROJECT_ROOT, "dataset", class_name, filename),
        os.path.join(PROJECT_ROOT, "raw_btxrd", "BTXRD", filename)
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise FileNotFoundError(f"Image not found: {filename} ({rel_or_abs})")


def run_evaluation_suite():
    log_file = os.path.join(MODULE_DIR, "eval_suite_progress.log")
    with open(log_file, "w", encoding="utf-8") as logger:
        def log(msg):
            logger.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
            logger.flush()
            print(msg, flush=True)

        log("Initializing OsteoXAI 25-Checkpoint Investigational Ensemble...")
        t0 = time.time()
        ensemble = Investigational5ClassEnsemble()
        log(f"Ensemble loaded in {round(time.time() - t0, 2)}s across {len(ensemble.heads)} checkpoints.")

        datasets_to_eval = [
            {
                "name": "locked_test",
                "manifest_path": os.path.join(PROJECT_ROOT, "outputs", "splits", "test_split_LOCKED.csv"),
                "is_locked": True
            },
            {
                "name": "val_fold0",
                "manifest_path": os.path.join(PROJECT_ROOT, "outputs", "phase31", "manifests", "val.csv"),
                "is_locked": False
            }
        ]

        conditions = ["baseline", "letterbox", "tta"]
        all_suite_metrics = {}
        all_predictions_by_ds = {}

        for ds_info in datasets_to_eval:
            ds_name = ds_info["name"]
            m_path = ds_info["manifest_path"]
            log(f"\n=======================================================")
            log(f"EVALUATING DATASET: {ds_name} ({m_path})")
            log(f"=======================================================")

            # Read dataset items
            items = []
            with open(m_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Extract raw class and resolve canonical name
                    raw_cname = str(row.get("class_name", "")).strip().lower()
                    if raw_cname in LABEL_MAP:
                        canonical_name = LABEL_MAP[raw_cname]
                    elif "class_5" in row and str(row["class_5"]).isdigit():
                        canonical_name = IDX_TO_CLASS5[int(row["class_5"])]
                    else:
                        continue

                    class_idx = CLASS5_TO_IDX[canonical_name]
                    fname = row.get("filename", os.path.basename(row.get("image_path", row.get("rel_path", ""))))
                    rel_p = row.get("image_path", row.get("rel_path", ""))
                    full_p = resolve_image_path(rel_p, fname, canonical_name)

                    items.append({
                        "filename": fname,
                        "image_path": full_p,
                        "true_idx": class_idx,
                        "true_class": canonical_name
                    })

            log(f"Loaded {len(items)} items for {ds_name}. Class distribution: {dict(Counter(it['true_class'] for it in items))}")

            all_suite_metrics[ds_name] = {}
            all_predictions_by_ds[ds_name] = {}

            for cond in conditions:
                log(f"\n--- Running Condition: {cond.upper()} on {ds_name} (N={len(items)}) ---")
                start_c = time.time()

                predictions_list = []
                y_true = []
                y_pred = []

                for idx, it in enumerate(items):
                    try:
                        pil_img = Image.open(it["image_path"]).convert("RGB")
                    except Exception as e:
                        log(f"Failed to open image {it['image_path']}: {e}")
                        continue

                    if cond == "baseline":
                        t_in = preprocess_baseline(pil_img, ensemble.device)
                        probs = predict_tensor(ensemble, t_in)
                    elif cond == "letterbox":
                        t_in = preprocess_letterbox(pil_img, ensemble.device)
                        probs = predict_tensor(ensemble, t_in)
                    elif cond == "tta":
                        probs = predict_tta(ensemble, pil_img)
                    else:
                        raise ValueError(f"Unknown condition: {cond}")

                    pred_idx = int(np.argmax(probs))
                    pred_class = CLASS5_LABELS[pred_idx]
                    conf = float(probs[pred_idx])
                    is_correct = bool(pred_idx == it["true_idx"])

                    y_true.append(it["true_idx"])
                    y_pred.append(pred_idx)

                    predictions_list.append({
                        "sample_idx": idx,
                        "filename": it["filename"],
                        "image_path": it["image_path"],
                        "true_idx": it["true_idx"],
                        "true_class": it["true_class"],
                        "pred_idx": pred_idx,
                        "pred_class": pred_class,
                        "confidence": round(conf, 6),
                        "is_correct": is_correct,
                        "prob_normal": round(float(probs[0]), 6),
                        "prob_benign": round(float(probs[1]), 6),
                        "prob_osteosarcoma": round(float(probs[2]), 6),
                        "prob_ewing": round(float(probs[3]), 6),
                        "prob_chondrosarcoma": round(float(probs[4]), 6)
                    })

                    if (idx + 1) % 100 == 0 or (idx + 1) == len(items):
                        elapsed = time.time() - start_c
                        log(f"  Processed {idx + 1}/{len(items)} in {round(elapsed, 1)}s ({round((idx + 1) / elapsed, 1)} img/s)")

                all_predictions_by_ds[ds_name][cond] = predictions_list

                # Compute metrics
                metrics = compute_metrics(y_true, y_pred, NUM_CLASSES)
                all_suite_metrics[ds_name][cond] = metrics

                log(f"Results for {ds_name} [{cond.upper()}]:")
                log(f"  Overall Accuracy : {metrics['overall_accuracy'] * 100:.2f}%")
                log(f"  Balanced Accuracy: {metrics['balanced_accuracy'] * 100:.2f}%")
                log(f"  Macro-F1         : {metrics['macro_f1']:.4f}")
                for cname in CLASS5_LABELS:
                    cm_c = metrics["per_class"][cname]
                    log(f"    {cname:<15}: Recall={cm_c['recall_sensitivity']*100:.1f}%, Precision={cm_c['precision_ppv']*100:.1f}%, F1={cm_c['f1_score']:.4f} (N={cm_c['support']})")

                # Save detailed per-image predictions CSV
                pred_csv = os.path.join(MODULE_DIR, "predictions", f"predictions_{ds_name}_{cond}.csv")
                with open(pred_csv, "w", newline="", encoding="utf-8") as f_out:
                    writer = csv.DictWriter(f_out, fieldnames=list(predictions_list[0].keys()))
                    writer.writeheader()
                    writer.writerows(predictions_list)
                log(f"  Saved per-sample predictions: {pred_csv}")

                # Save confusion matrix Markdown & JSON
                cm_file_json = os.path.join(MODULE_DIR, "confusion_matrices", f"cm_{ds_name}_{cond}.json")
                with open(cm_file_json, "w", encoding="utf-8") as f_cm:
                    json.dump({
                        "dataset": ds_name,
                        "condition": cond,
                        "classes": CLASS5_LABELS,
                        "confusion_matrix": metrics["confusion_matrix"]
                    }, f_cm, indent=2)

                cm_file_md = os.path.join(MODULE_DIR, "confusion_matrices", f"cm_{ds_name}_{cond}.md")
                with open(cm_file_md, "w", encoding="utf-8") as f_cm_md:
                    f_cm_md.write(f"# Confusion Matrix: {ds_name} ({cond.upper()})\n\n")
                    f_cm_md.write("| True \\ Pred | " + " | ".join(CLASS5_LABELS) + " | Total |\n")
                    f_cm_md.write("| :--- | " + " | ".join([":---:"] * NUM_CLASSES) + " | :---: |\n")
                    matrix = metrics["confusion_matrix"]
                    for i, true_name in enumerate(CLASS5_LABELS):
                        row_vals = [str(matrix[i][j]) for j in range(NUM_CLASSES)]
                        row_tot = str(sum(matrix[i]))
                        f_cm_md.write(f"| **{true_name}** | " + " | ".join(row_vals) + f" | **{row_tot}** |\n")

        # Save summary metrics
        metrics_summary_path = os.path.join(MODULE_DIR, "metrics", "summary_metrics.json")
        with open(metrics_summary_path, "w", encoding="utf-8") as f_sum:
            json.dump(all_suite_metrics, f_sum, indent=2)
        log(f"\nSaved overall metrics summary: {metrics_summary_path}")

        # Generate comparative Markdown report
        report_md_path = os.path.join(MODULE_DIR, "metrics", "COMPARATIVE_EXPERIMENT_REPORT.md")
        with open(report_md_path, "w", encoding="utf-8") as f_rep:
            f_rep.write("# Controlled Preprocessing & TTA Evaluation Benchmark Report\n\n")
            f_rep.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f_rep.write("**Model:** Frozen 25-Checkpoint EfficientNet-B0 Ensemble (`outputs/phase31/checkpoints/ensemble_deep`)\n\n")
            f_rep.write("### Experimental Conditions:\n")
            f_rep.write("1. **Baseline**: Direct bilinear resizing to $224 \\times 224$ (squashes natural aspect ratio).\n")
            f_rep.write("2. **Letterbox**: Isotropic scaling with centered zero-padding to $224 \\times 224$ (preserves aspect ratio).\n")
            f_rep.write("3. **TTA (Test-Time Augmentation)**: Letterbox + horizontal flip + 5% central crop probability averaging.\n\n")

            for ds_name in all_suite_metrics:
                f_rep.write(f"## Dataset: `{ds_name}`\n\n")
                f_rep.write("| Condition | Overall Acc | Balanced Acc | Macro F1 | Normal Rec | Benign Rec | Osteo Rec | Ewing Rec | Chondro Rec |\n")
                f_rep.write("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n")
                for cond in conditions:
                    m = all_suite_metrics[ds_name][cond]
                    pc = m["per_class"]
                    f_rep.write(
                        f"| **{cond.upper()}** | "
                        f"{m['overall_accuracy']*100:.2f}% | "
                        f"{m['balanced_accuracy']*100:.2f}% | "
                        f"{m['macro_f1']:.4f} | "
                        f"{pc['NORMAL']['recall_sensitivity']*100:.1f}% | "
                        f"{pc['BENIGN']['recall_sensitivity']*100:.1f}% | "
                        f"{pc['OSTEOSARCOMA']['recall_sensitivity']*100:.1f}% | "
                        f"{pc['EWING']['recall_sensitivity']*100:.1f}% | "
                        f"{pc['CHONDROSARCOMA']['recall_sensitivity']*100:.1f}% |\n"
                    )
                f_rep.write("\n")

        # Generate Misclassification Forensics Report
        forensics_md_path = os.path.join(MODULE_DIR, "metrics", "MISCLASSIFICATION_FORENSICS.md")
        with open(forensics_md_path, "w", encoding="utf-8") as f_for:
            f_for.write("# OsteoXAI Misclassification Forensics Report\n\n")
            f_for.write("Detailed audit of incorrectly classified radiographs across diagnostic classes.\n\n")

            for ds_name in all_predictions_by_ds:
                f_for.write(f"## Dataset: `{ds_name}`\n\n")
                for cond in ["baseline", "letterbox"]:
                    preds = all_predictions_by_ds[ds_name][cond]
                    misclassified = [p for p in preds if not p["is_correct"]]
                    f_for.write(f"### Condition: {cond.upper()} (Total Errors: {len(misclassified)} / {len(preds)})\n\n")

                    # Group errors by (true_class -> pred_class)
                    error_groups = defaultdict(list)
                    for m in misclassified:
                        error_groups[(m["true_class"], m["pred_class"])].append(m)

                    f_for.write("| Error Mode (True -> Predicted) | Count | Sample Filenames | Representative Probabilities |\n")
                    f_for.write("| :--- | :---: | :--- | :--- |\n")
                    for (t_c, p_c), err_list in sorted(error_groups.items(), key=lambda x: -len(x[1])):
                        fnames = ", ".join([e["filename"] for e in err_list[:3]])
                        if len(err_list) > 3:
                            fnames += f" (+{len(err_list)-3} more)"
                        rep = err_list[0]
                        prob_str = f"P({t_c})={rep['prob_' + t_c.lower()]:.3f}, P({p_c})={rep['prob_' + p_c.lower()]:.3f}"
                        f_for.write(f"| **{t_c} -> {p_c}** | {len(err_list)} | `{fnames}` | {prob_str} |\n")
                    f_for.write("\n")

        log(f"Generated comparative report: {report_md_path}")
        log(f"Generated forensics report: {forensics_md_path}")
        log("EVALUATION SUITE COMPLETE.")

if __name__ == "__main__":
    run_evaluation_suite()
