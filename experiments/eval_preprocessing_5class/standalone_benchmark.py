"""
OsteoXAI Standalone 5-Class Controlled Preprocessing & TTA Benchmark
Evaluates the frozen 25-checkpoint EfficientNet-B0 ensemble directly on:
1. Locked Test Split (outputs/splits/test_split_LOCKED.csv, N=390)
2. Fold 0 Out-of-Sample Validation Cohort (outputs/phase31/manifests/val.csv, N=685)

Under 3 rigorous experimental conditions:
- Branch A (Baseline): Active direct bilinear squashing to 224x224
- Branch B (Letterbox): Aspect-ratio preserving isotropic scaling with centered zero-padding
- Branch C (TTA): Letterbox + horizontal flip + 5% central crop probability averaging
"""

import os
import sys
import time
import json
import csv
from collections import Counter, defaultdict
import numpy as np
from PIL import Image

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
MODULE_DIR = os.path.join(PROJECT_ROOT, "experiments", "eval_preprocessing_5class")
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

LOG_PATH = os.path.join(MODULE_DIR, "standalone_benchmark.log")

def get_logger():
    log_f = open(LOG_PATH, "w", encoding="utf-8")
    def log(msg):
        t_str = time.strftime("%H:%M:%S")
        log_f.write(f"[{t_str}] {msg}\n")
        log_f.flush()
        print(f"[{t_str}] {msg}", flush=True)
    return log, log_f

log, log_f = get_logger()
log("Starting standalone benchmark script...")

t_start = time.time()
log("Importing PyTorch, torchvision, and backend dependencies...")
import torch
import torch.nn.functional as F
import torchvision.transforms as T
from backend.investigational_5class.inference_5class import (
    Investigational5ClassEnsemble,
    CLASS5_LABELS,
    CLASS5_TO_IDX,
    IDX_TO_CLASS5,
    NUM_CLASSES
)
from backend.preprocessing import letterbox_image

log(f"Imports completed in {round(time.time() - t_start, 2)}s.")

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

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
NORM_MEAN_T = torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1)
NORM_STD_T = torch.tensor(IMAGENET_STD).view(1, 3, 1, 1)

BASELINE_TRANSFORM = T.Compose([
    T.Resize((224, 224), interpolation=T.InterpolationMode.BILINEAR),
    T.ToTensor(),
    T.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
])


def preprocess_baseline(pil_img: Image.Image, device: torch.device) -> torch.Tensor:
    rgb = pil_img.convert("RGB")
    return BASELINE_TRANSFORM(rgb).unsqueeze(0).to(device)


def preprocess_letterbox(pil_img: Image.Image, device: torch.device) -> torch.Tensor:
    padded_np, _ = letterbox_image(pil_img, target_size=224, fill_value=0.0)
    rgb_np = np.stack([padded_np, padded_np, padded_np], axis=0)
    tensor = torch.from_numpy(rgb_np).float().unsqueeze(0).to(device)
    tensor = (tensor - NORM_MEAN_T.to(device)) / NORM_STD_T.to(device)
    return tensor


def preprocess_letterbox_flipped(pil_img: Image.Image, device: torch.device) -> torch.Tensor:
    flipped_img = pil_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return preprocess_letterbox(flipped_img, device)


def predict_tensor(ensemble: Investigational5ClassEnsemble, input_t: torch.Tensor) -> np.ndarray:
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
    t_std = preprocess_letterbox(pil_img, ensemble.device)
    p_std = predict_tensor(ensemble, t_std)

    t_flip = preprocess_letterbox_flipped(pil_img, ensemble.device)
    p_flip = predict_tensor(ensemble, t_flip)

    w, h = pil_img.size
    crop_w, crop_h = int(w * 0.95), int(h * 0.95)
    left = (w - crop_w) // 2
    top = (h - crop_h) // 2
    cropped_img = pil_img.crop((left, top, left + crop_w, top + crop_h))
    t_crop = preprocess_letterbox(cropped_img, ensemble.device)
    p_crop = predict_tensor(ensemble, t_crop)

    return (p_std * 0.50) + (p_flip * 0.30) + (p_crop * 0.20)


def compute_metrics(y_true: list[int], y_pred: list[int], num_classes: int = 5):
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


def run():
    t_ens = time.time()
    log("Loading 25-checkpoint ensemble into memory...")
    ensemble = Investigational5ClassEnsemble()
    log(f"Ensemble loaded successfully in {round(time.time() - t_ens, 2)}s across {len(ensemble.heads)} heads.")

    datasets = [
        {
            "name": "locked_test",
            "manifest_path": os.path.join(PROJECT_ROOT, "outputs", "splits", "test_split_LOCKED.csv")
        },
        {
            "name": "val_fold0",
            "manifest_path": os.path.join(PROJECT_ROOT, "outputs", "phase31", "manifests", "val.csv")
        }
    ]

    conditions = ["baseline", "letterbox", "tta"]
    all_metrics = {}
    all_predictions = {}

    for ds in datasets:
        ds_name = ds["name"]
        m_path = ds["manifest_path"]
        log(f"\n=======================================================")
        log(f"EVALUATING DATASET: {ds_name} ({m_path})")
        log(f"=======================================================")

        items = []
        with open(m_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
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

        log(f"Loaded {len(items)} images. Class counts: {dict(Counter(it['true_class'] for it in items))}")
        all_metrics[ds_name] = {}
        all_predictions[ds_name] = {}

        for cond in conditions:
            log(f"\n--- Running Condition: {cond.upper()} on {ds_name} (N={len(items)}) ---")
            start_cond = time.time()
            y_true = []
            y_pred = []
            pred_records = []

            for idx, it in enumerate(items):
                try:
                    pil_img = Image.open(it["image_path"]).convert("RGB")
                except Exception as exc:
                    log(f"Error opening {it['image_path']}: {exc}")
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
                pred_cname = CLASS5_LABELS[pred_idx]
                conf = float(probs[pred_idx])
                is_correct = bool(pred_idx == it["true_idx"])

                y_true.append(it["true_idx"])
                y_pred.append(pred_idx)

                pred_records.append({
                    "sample_idx": idx,
                    "filename": it["filename"],
                    "image_path": it["image_path"],
                    "true_idx": it["true_idx"],
                    "true_class": it["true_class"],
                    "pred_idx": pred_idx,
                    "pred_class": pred_cname,
                    "confidence": round(conf, 6),
                    "is_correct": is_correct,
                    "prob_normal": round(float(probs[0]), 6),
                    "prob_benign": round(float(probs[1]), 6),
                    "prob_osteosarcoma": round(float(probs[2]), 6),
                    "prob_ewing": round(float(probs[3]), 6),
                    "prob_chondrosarcoma": round(float(probs[4]), 6)
                })

                if (idx + 1) % 100 == 0 or (idx + 1) == len(items):
                    el = time.time() - start_cond
                    sp = round((idx + 1) / el, 1) if el > 0 else 0
                    log(f"  [{cond.upper()}] Processed {idx + 1}/{len(items)} in {round(el, 1)}s ({sp} img/s)")

            metrics = compute_metrics(y_true, y_pred, NUM_CLASSES)
            all_metrics[ds_name][cond] = metrics
            all_predictions[ds_name][cond] = pred_records

            log(f"Results for {ds_name} [{cond.upper()}]:")
            log(f"  Overall Accuracy : {metrics['overall_accuracy'] * 100:.2f}%")
            log(f"  Balanced Accuracy: {metrics['balanced_accuracy'] * 100:.2f}%")
            log(f"  Macro-F1         : {metrics['macro_f1']:.4f}")
            for cname in CLASS5_LABELS:
                pc = metrics["per_class"][cname]
                log(f"    {cname:<15}: Rec={pc['recall_sensitivity']*100:.1f}%, Prec={pc['precision_ppv']*100:.1f}%, F1={pc['f1_score']:.4f} (N={pc['support']})")

            # Save predictions CSV
            pred_csv_path = os.path.join(MODULE_DIR, "predictions", f"predictions_{ds_name}_{cond}.csv")
            with open(pred_csv_path, "w", newline="", encoding="utf-8") as f_csv:
                writer = csv.DictWriter(f_csv, fieldnames=list(pred_records[0].keys()))
                writer.writeheader()
                writer.writerows(pred_records)

            # Save confusion matrix JSON & MD
            cm_json_path = os.path.join(MODULE_DIR, "confusion_matrices", f"cm_{ds_name}_{cond}.json")
            with open(cm_json_path, "w", encoding="utf-8") as f_cm_j:
                json.dump({
                    "dataset": ds_name,
                    "condition": cond,
                    "classes": CLASS5_LABELS,
                    "matrix": metrics["confusion_matrix"]
                }, f_cm_j, indent=2)

            cm_md_path = os.path.join(MODULE_DIR, "confusion_matrices", f"cm_{ds_name}_{cond}.md")
            with open(cm_md_path, "w", encoding="utf-8") as f_cm_m:
                f_cm_m.write(f"# Confusion Matrix: {ds_name} ({cond.upper()})\n\n")
                f_cm_m.write("| True \\ Pred | " + " | ".join(CLASS5_LABELS) + " | Total |\n")
                f_cm_m.write("| :--- | " + " | ".join([":---:"] * NUM_CLASSES) + " | :---: |\n")
                matrix = metrics["confusion_matrix"]
                for i, true_name in enumerate(CLASS5_LABELS):
                    row_vals = [str(matrix[i][j]) for j in range(NUM_CLASSES)]
                    row_tot = str(sum(matrix[i]))
                    f_cm_m.write(f"| **{true_name}** | " + " | ".join(row_vals) + f" | **{row_tot}** |\n")

    # Save Summary Metrics
    summary_path = os.path.join(MODULE_DIR, "metrics", "summary_metrics.json")
    with open(summary_path, "w", encoding="utf-8") as f_sum:
        json.dump(all_metrics, f_sum, indent=2)
    log(f"\nSaved overall metrics summary: {summary_path}")

    # Comparative Experiment Report
    report_path = os.path.join(MODULE_DIR, "metrics", "COMPARATIVE_EXPERIMENT_REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f_rep:
        f_rep.write("# Controlled Preprocessing & TTA Evaluation Benchmark Report\n\n")
        f_rep.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f_rep.write("**Model:** Frozen 25-Checkpoint EfficientNet-B0 Ensemble (`outputs/phase31/checkpoints/ensemble_deep`)\n\n")
        f_rep.write("### Experimental Conditions:\n")
        f_rep.write("1. **Baseline**: Direct bilinear resizing to $224 \\times 224$ (squashes natural aspect ratio).\n")
        f_rep.write("2. **Letterbox**: Isotropic scaling with centered zero-padding to $224 \\times 224$ (preserves aspect ratio).\n")
        f_rep.write("3. **TTA (Test-Time Augmentation)**: Letterbox + horizontal flip + 5% central crop probability averaging.\n\n")

        for ds_name in all_metrics:
            f_rep.write(f"## Dataset: `{ds_name}`\n\n")
            f_rep.write("| Condition | Overall Acc | Balanced Acc | Macro F1 | Normal Rec | Benign Rec | Osteo Rec | Ewing Rec | Chondro Rec |\n")
            f_rep.write("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n")
            for cond in conditions:
                m = all_metrics[ds_name][cond]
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

    # Forensics Report
    forensics_path = os.path.join(MODULE_DIR, "metrics", "MISCLASSIFICATION_FORENSICS.md")
    with open(forensics_path, "w", encoding="utf-8") as f_for:
        f_for.write("# OsteoXAI Misclassification Forensics Report\n\n")
        f_for.write("Comprehensive catalog of incorrectly classified radiographs across diagnostic classes.\n\n")

        for ds_name in all_predictions:
            f_for.write(f"## Dataset: `{ds_name}`\n\n")
            for cond in ["baseline", "letterbox"]:
                preds = all_predictions[ds_name][cond]
                misclassified = [p for p in preds if not p["is_correct"]]
                f_for.write(f"### Condition: {cond.upper()} (Total Errors: {len(misclassified)} / {len(preds)})\n\n")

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

    log(f"Generated comparative report: {report_path}")
    log(f"Generated forensics report: {forensics_path}")
    log("BENCHMARK COMPLETE!")

if __name__ == "__main__":
    run()
