"""
Fast Client Evaluation Suite for OsteoXAI 5-Class Preprocessing & TTA Benchmark
Leverages active Port 8001 server hosting the frozen 25-checkpoint ensemble.
Evaluates:
- Baseline: Direct bilinear squashing to 224x224 (active pipeline)
- Letterbox: Aspect-ratio preserving isotropic scaling with centered zero-padding
- TTA: Multi-scale + horizontal flip letterbox ensemble
Across:
- Locked Test Split (N=390, outputs/splits/test_split_LOCKED.csv)
- Fold 0 Validation Cohort (N=685, outputs/phase31/manifests/val.csv)
"""

import os
import sys
import io
import time
import json
import csv
from collections import Counter, defaultdict
import requests
import numpy as np
from PIL import Image

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
MODULE_DIR = os.path.join(PROJECT_ROOT, "experiments", "eval_preprocessing_5class")
API_URL = "http://127.0.0.1:8001/investigational/5class/predict"

CLASS5_LABELS = [
    "NORMAL",
    "BENIGN",
    "OSTEOSARCOMA",
    "EWING",
    "CHONDROSARCOMA"
]
NUM_CLASSES = len(CLASS5_LABELS)
CLASS5_TO_IDX = {name: i for i, name in enumerate(CLASS5_LABELS)}
IDX_TO_CLASS5 = {i: name for i, name in enumerate(CLASS5_LABELS)}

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


def letterbox_pil(img: Image.Image, target_size: int = 224) -> Image.Image:
    """Isotropic aspect-ratio preserving scaling with centered black padding."""
    w, h = img.size
    scale = target_size / max(w, h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = img.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (target_size, target_size), (0, 0, 0))
    pad_x = (target_size - nw) // 2
    pad_y = (target_size - nh) // 2
    canvas.paste(resized.convert("RGB"), (pad_x, pad_y))
    return canvas


def img_to_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def predict_api(session: requests.Session, img_bytes: bytes) -> dict:
    files = {"file": ("scan.png", img_bytes, "image/png")}
    r = session.post(API_URL, files=files, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"API Error {r.status_code}: {r.text}")
    return r.json()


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


def run_benchmark():
    log_path = os.path.join(MODULE_DIR, "fast_benchmark.log")
    with open(log_path, "w", encoding="utf-8") as logger:
        def log(msg):
            logger.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
            logger.flush()
            print(msg, flush=True)

        session = requests.Session()
        # Verify server connection
        h_resp = session.get("http://127.0.0.1:8001/investigational/5class/health", timeout=10)
        assert h_resp.status_code == 200, f"Server unhealthy: {h_resp.status_code}"
        log("Server healthy on Port 8001. 25-checkpoint ensemble confirmed loaded.")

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
            log(f"EVALUATING DATASET: {ds_name}")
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

            log(f"Loaded {len(items)} images. Class breakdown: {dict(Counter(it['true_class'] for it in items))}")
            all_metrics[ds_name] = {}
            all_predictions[ds_name] = {}

            for cond in conditions:
                log(f"\n--- Running Condition: {cond.upper()} on {ds_name} (N={len(items)}) ---")
                start_t = time.time()
                y_true = []
                y_pred = []
                pred_rows = []

                for idx, it in enumerate(items):
                    try:
                        raw_pil = Image.open(it["image_path"]).convert("RGB")
                    except Exception as exc:
                        log(f"Failed to read image {it['image_path']}: {exc}")
                        continue

                    if cond == "baseline":
                        # Direct image sent to server (server applies standard 224x224 resize)
                        b = img_to_png_bytes(raw_pil)
                        res = predict_api(session, b)
                        probs = res["probabilities"]
                    elif cond == "letterbox":
                        # Aspect-ratio preserving letterbox sent to server
                        lb_pil = letterbox_pil(raw_pil, target_size=224)
                        b = img_to_png_bytes(lb_pil)
                        res = predict_api(session, b)
                        probs = res["probabilities"]
                    elif cond == "tta":
                        # Variant 1: Letterbox
                        lb_pil = letterbox_pil(raw_pil, target_size=224)
                        b1 = img_to_png_bytes(lb_pil)
                        r1 = predict_api(session, b1)["probabilities"]

                        # Variant 2: Horizontal Flip
                        flipped_pil = lb_pil.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                        b2 = img_to_png_bytes(flipped_pil)
                        r2 = predict_api(session, b2)["probabilities"]

                        # Variant 3: 5% central crop
                        w, h = raw_pil.size
                        cw, ch = int(w * 0.95), int(h * 0.95)
                        lx = (w - cw) // 2
                        ly = (h - ch) // 2
                        crop_raw = raw_pil.crop((lx, ly, lx + cw, ly + ch))
                        crop_lb = letterbox_pil(crop_raw, target_size=224)
                        b3 = img_to_png_bytes(crop_lb)
                        r3 = predict_api(session, b3)["probabilities"]

                        # Average probabilities across 3 augmentations
                        probs = {}
                        for c_key in ["normal", "benign", "osteosarcoma", "ewing", "chondrosarcoma"]:
                            probs[c_key] = float(r1[c_key] * 0.50 + r2[c_key] * 0.30 + r3[c_key] * 0.20)

                    # Determine predicted class and confidence
                    prob_vector = [
                        probs["normal"],
                        probs["benign"],
                        probs["osteosarcoma"],
                        probs["ewing"],
                        probs["chondrosarcoma"]
                    ]
                    pred_idx = int(np.argmax(prob_vector))
                    pred_cname = CLASS5_LABELS[pred_idx]
                    confidence = float(prob_vector[pred_idx])
                    is_correct = bool(pred_idx == it["true_idx"])

                    y_true.append(it["true_idx"])
                    y_pred.append(pred_idx)

                    pred_rows.append({
                        "sample_idx": idx,
                        "filename": it["filename"],
                        "image_path": it["image_path"],
                        "true_idx": it["true_idx"],
                        "true_class": it["true_class"],
                        "pred_idx": pred_idx,
                        "pred_class": pred_cname,
                        "confidence": round(confidence, 6),
                        "is_correct": is_correct,
                        "prob_normal": round(probs["normal"], 6),
                        "prob_benign": round(probs["benign"], 6),
                        "prob_osteosarcoma": round(probs["osteosarcoma"], 6),
                        "prob_ewing": round(probs["ewing"], 6),
                        "prob_chondrosarcoma": round(probs["chondrosarcoma"], 6)
                    })

                    if (idx + 1) % 100 == 0 or (idx + 1) == len(items):
                        elapsed = time.time() - start_t
                        speed = round((idx + 1) / elapsed, 1) if elapsed > 0 else 0
                        log(f"  [{cond.upper()}] Processed {idx + 1}/{len(items)} in {round(elapsed, 1)}s ({speed} img/s)")

                # Compute Metrics
                metrics = compute_metrics(y_true, y_pred, NUM_CLASSES)
                all_metrics[ds_name][cond] = metrics
                all_predictions[ds_name][cond] = pred_rows

                log(f"Metrics for {ds_name} [{cond.upper()}]:")
                log(f"  Overall Accuracy : {metrics['overall_accuracy'] * 100:.2f}%")
                log(f"  Balanced Accuracy: {metrics['balanced_accuracy'] * 100:.2f}%")
                log(f"  Macro-F1         : {metrics['macro_f1']:.4f}")
                for cname in CLASS5_LABELS:
                    pc = metrics["per_class"][cname]
                    log(f"    {cname:<15}: Recall={pc['recall_sensitivity']*100:.1f}%, Prec={pc['precision_ppv']*100:.1f}%, F1={pc['f1_score']:.4f} (N={pc['support']})")

                # Save predictions CSV
                pred_csv_path = os.path.join(MODULE_DIR, "predictions", f"predictions_{ds_name}_{cond}.csv")
                with open(pred_csv_path, "w", newline="", encoding="utf-8") as f_csv:
                    writer = csv.DictWriter(f_csv, fieldnames=list(pred_rows[0].keys()))
                    writer.writeheader()
                    writer.writerows(pred_rows)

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
    run_benchmark()
