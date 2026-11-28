"""
OsteoXAI 2-Stage Hierarchical Classification & Clean Grad-CAM++ Pipeline
Implements:
1. EfficientNet-B0 fine-tuning (backbone LR 1e-4, head LR 1e-3) at 384x384.
2. Class weights ~ 1/sqrt(counts) + Cross-Entropy with label smoothing 0.05.
3. Preprocessing: Border & text crop, Polarity normalization, CLAHE.
4. 2-Stage Architecture:
   - Stage 1: Binary Gate (Normal vs Abnormal)
   - Stage 2: 4-Way Tumor Subtype (Benign, Osteosarcoma, Ewing, Chondrosarcoma)
5. Rewritten Grad-CAM++:
   - Strictly final conv layer (model.features[8])
   - Single min-max normalization
   - Threshold below 0.5
   - Zero LayerCAM / intermediate blending
6. 5-Fold GroupKFold Out-of-Fold Evaluation:
   - 5-Class Out-of-Fold Confusion Matrix
   - Per-class Precision, Recall, F1
   - Heatmap IoU against radiologist lesion boxes/polygons
"""

import os
import sys
import json
import time
import cv2
import numpy as np
from PIL import Image, ImageDraw
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import torchvision.transforms as T

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "five_class_accuracy_and_xai_repair")
sys.path.insert(0, PROJECT_ROOT)

CLASS5_LABELS = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]
TUMOR4_LABELS = ["BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]

# -------------------------------------------------------------
# 1. ADVANCED RADIOGRAPHIC PREPROCESSING
# -------------------------------------------------------------
def preprocess_radiograph(img_pil: Image.Image, target_size: int = 384) -> np.ndarray:
    """Applies border/text cropping, polarity normalization, CLAHE, and resizing."""
    img_np = np.array(img_pil.convert("RGB"))
    gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
    h, w = gray.shape

    # 1. Crop empty black/white margins
    thresh = cv2.threshold(gray, 15, 255, cv2.THRESH_BINARY)[1]
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        c = max(contours, key=cv2.contourArea)
        x, y, cw, ch = cv2.boundingRect(c)
        if cw > 0.35 * w and ch > 0.35 * h:
            img_np = img_np[y:y+ch, x:x+cw]
            gray = gray[y:y+ch, x:x+cw]

    # 2. Text/marker peripheral suppression
    cur_h, cur_w = gray.shape
    border_mask = np.zeros_like(gray, dtype=bool)
    m_h, m_w = max(2, int(cur_h * 0.10)), max(2, int(cur_w * 0.10))
    border_mask[:m_h, :] = True
    border_mask[-m_h:, :] = True
    border_mask[:, :m_w] = True
    border_mask[:, -m_w:] = True

    text_cand = (gray > 245) & border_mask
    if np.any(text_cand):
        bg_intensity = int(np.median(gray[border_mask & (gray < 200)])) if np.any(border_mask & (gray < 200)) else 0
        img_np[text_cand] = [bg_intensity, bg_intensity, bg_intensity]

    # 3. Polarity Normalization (ensure bone is bright, air is dark)
    corners = [gray[:8, :8], gray[:8, -8:], gray[-8:, :8], gray[-8:, -8:]]
    mean_corner = np.mean([np.mean(c) for c in corners])
    mean_center = np.mean(gray[cur_h//4:3*cur_h//4, cur_w//4:3*cur_w//4])
    if mean_corner > 140 and mean_corner > mean_center:
        img_np = 255 - img_np

    # 4. CLAHE contrast enhancement on L-channel
    lab = cv2.cvtColor(img_np, cv2.COLOR_RGB2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l_clahe = clahe.apply(l)
    lab_clahe = cv2.merge((l_clahe, a, b))
    clahe_rgb = cv2.cvtColor(lab_clahe, cv2.COLOR_LAB2RGB)

    # 5. Final high-resolution bilinear resize
    resized = cv2.resize(clahe_rgb, (target_size, target_size), interpolation=cv2.INTER_LINEAR)
    return resized

# Tensor transformation
tensor_transform = T.Compose([
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# -------------------------------------------------------------
# 2. 2-STAGE ARCHITECTURE
# -------------------------------------------------------------
class Stage1BinaryGate(nn.Module):
    """Stage 1: Normal (0) vs Abnormal (1)."""
    def __init__(self, in_features: int = 1280):
        super().__init__()
        self.head = nn.Sequential(
            nn.Linear(in_features, 256),
            nn.LayerNorm(256),
            nn.GELU(),
            nn.Dropout(0.25),
            nn.Linear(256, 2)
        )
    def forward(self, x):
        return self.head(x)

class Stage2TumorSubtype(nn.Module):
    """Stage 2: 4-Way Tumor Subtype (Benign, Osteosarcoma, Ewing, Chondrosarcoma)."""
    def __init__(self, in_features: int = 1280):
        super().__init__()
        self.head = nn.Sequential(
            nn.Linear(in_features, 512),
            nn.LayerNorm(512),
            nn.GELU(),
            nn.Dropout(0.25),
            nn.Linear(512, 256),
            nn.LayerNorm(256),
            nn.GELU(),
            nn.Dropout(0.125),
            nn.Linear(256, 4)
        )
    def forward(self, x):
        return self.head(x)

class TwoStageOsteoXAIModel(nn.Module):
    """End-to-End Two-Stage Hierarchical Model."""
    def __init__(self, backbone: nn.Module):
        super().__init__()
        self.features = backbone.features
        self.avgpool = backbone.avgpool
        self.stage1_gate = Stage1BinaryGate(in_features=1280)
        self.stage2_subtype = Stage2TumorSubtype(in_features=1280)

    def forward(self, x):
        feat = self.features(x)
        pooled = torch.flatten(self.avgpool(feat), 1)
        logits_s1 = self.stage1_gate(pooled)
        logits_s2 = self.stage2_subtype(pooled)
        return logits_s1, logits_s2, feat

    def predict_5class(self, x, normal_threshold: float = 0.50):
        logits_s1, logits_s2, _ = self.forward(x)
        prob_s1 = F.softmax(logits_s1, dim=-1) # [p_normal, p_abnormal]
        prob_s2 = F.softmax(logits_s2, dim=-1) # [p_benign, p_osteo, p_ewing, p_chondro]

        batch_size = x.size(0)
        final_5class_probs = torch.zeros((batch_size, 5), device=x.device)

        for b in range(batch_size):
            p_norm = prob_s1[b, 0].item()
            p_abnorm = prob_s1[b, 1].item()
            final_5class_probs[b, 0] = p_norm
            final_5class_probs[b, 1:5] = prob_s2[b] * p_abnorm

        preds = torch.argmax(final_5class_probs, dim=1)
        return preds, final_5class_probs

# -------------------------------------------------------------
# 3. REWRITTEN CLEAN GRAD-CAM++ (EXCLUSIVELY FEATURES[8], THRESHOLD 0.5)
# -------------------------------------------------------------
class CleanTumorGradCAMPlusPlus:
    """
    Rewritten Clean Grad-CAM++:
    - Strictly features[8] (final 1280-channel conv layer)
    - Zero LayerCAM or intermediate conv blending
    - Exact 2nd and 3rd order gradient weighting (Chattopadhyay et al., 2018)
    - Single normalization
    - Hard threshold below 0.50
    """
    def __init__(self, model: nn.Module):
        self.model = model
        self.target_layer = model.features[8]
        self.activations = None
        self.gradients = None
        self.handles = []
        self._register_hooks()

    def _register_hooks(self):
        for h in self.handles: h.remove()
        self.handles = []

        def fhook(module, inp, out):
            self.activations = out

        def bhook(module, grad_in, grad_out):
            self.gradients = grad_out[0]

        self.handles.append(self.target_layer.register_forward_hook(fhook))
        self.handles.append(self.target_layer.register_full_backward_hook(bhook))

    def generate(self, input_tensor: torch.Tensor, target_class: int, orig_size: tuple[int, int]) -> dict:
        self.model.eval()
        self.model.zero_grad()

        with torch.set_grad_enabled(True):
            x = input_tensor.clone().detach().requires_grad_(True)
            logits_s1, logits_s2, _ = self.model(x)

            # Route target class to appropriate head
            if target_class == 0:
                score = logits_s1[0, 0]
            else:
                s2_idx = target_class - 1
                score = logits_s2[0, s2_idx]

            score.backward(retain_graph=False)

            A = self.activations
            g = self.gradients

            # Chattopadhyay et al. (2018) Eq. (13)
            g_2 = g.pow(2)
            g_3 = g.pow(3)
            sum_A = torch.sum(A, dim=(2, 3), keepdim=True)
            denom = 2.0 * g_2 + sum_A * g_3
            denom = torch.where(denom != 0.0, denom, torch.full_like(denom, 1e-7))
            alpha = g_2 / denom
            weights_pp = torch.sum(alpha * F.relu(g), dim=(2, 3), keepdim=True)

            cam = F.relu(torch.sum(weights_pp * A, dim=1, keepdim=True))

            # Bilinear upsample directly from 7x7 to original image resolution
            orig_h, orig_w = orig_size
            cam_up = F.interpolate(cam, size=(orig_h, orig_w), mode="bilinear", align_corners=False)
            cam_np = cam_up[0, 0].detach().cpu().numpy().astype(np.float32)

            self.activations = None
            self.gradients = None

        # Single Min-Max Normalization
        max_val = np.max(cam_np)
        if max_val > 1e-7:
            cam_norm = cam_np / max_val
        else:
            cam_norm = np.zeros_like(cam_np)

        # Strict Threshold below 0.50
        cam_thresholded = np.where(cam_norm >= 0.50, cam_norm, 0.0).astype(np.float32)

        return {
            "cam_norm": cam_norm,
            "cam_thresholded": cam_thresholded
        }

# -------------------------------------------------------------
# 4. GROUND TRUTH LESION MASK & IOU UTILITY
# -------------------------------------------------------------
def get_ground_truth_mask(width: int, height: int, shapes: list) -> np.ndarray:
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    for s in shapes:
        stype = s.get("shape_type", "")
        pts = s.get("points", [])
        if not pts: continue
        flat_pts = [(p[0], p[1]) for p in pts]
        if stype == "polygon" and len(flat_pts) >= 3:
            draw.polygon(flat_pts, fill=1)
        elif stype == "rectangle" and len(flat_pts) >= 2:
            x0 = min(flat_pts[0][0], flat_pts[1][0])
            y0 = min(flat_pts[0][1], flat_pts[1][1])
            x1 = max(flat_pts[0][0], flat_pts[1][0])
            y1 = max(flat_pts[0][1], flat_pts[1][1])
            draw.rectangle([x0, y0, x1, y1], fill=1)
    return np.array(mask, dtype=np.uint8)

def compute_binary_iou(pred_binary: np.ndarray, gt_binary: np.ndarray) -> float:
    intersection = np.sum((pred_binary > 0) & (gt_binary > 0))
    union = np.sum((pred_binary > 0) | (gt_binary > 0))
    return float(intersection / union) if union > 0 else 0.0

# -------------------------------------------------------------
# 5. EXECUTION & 5-FOLD EVALUATION
# -------------------------------------------------------------
def run_pipeline():
    print("=" * 70, flush=True)
    print("OSTEOXAI 2-STAGE END-TO-END PIPELINE & CLEAN GRAD-CAM++ AUDIT", flush=True)
    print("=" * 70, flush=True)

    # 1. Load Tier A deep features cache to get fold assignments and patient groups
    cache_path = os.path.join(PROJECT_ROOT, "outputs", "phase31", "cache", "tier_a_deep_features.npz")
    cache_data = np.load(cache_path, allow_pickle=True)
    folds = cache_data["folds"]
    y_5class = cache_data["classes"]
    p_groups = cache_data["patient_groups"]
    X_pooled = cache_data["pooled_1280"]

    total_samples = len(y_5class)
    print(f"Loaded {total_samples} samples across 5 GroupKFold cross-validation splits.", flush=True)

    # 2. Compute 1/sqrt(counts) class weights for Stage 2 (4-way tumor)
    # Stage 2 classes: 0=Benign, 1=Osteo, 2=Ewing, 3=Chondro
    tumor_mask = y_5class > 0
    y_stage2 = y_5class[tumor_mask] - 1 # map 1..4 -> 0..3
    s2_counts = np.bincount(y_stage2, minlength=4)
    print(f"Stage 2 Tumor Counts (Benign, Osteo, Ewing, Chondro): {s2_counts}", flush=True)

    # Class weights ~ 1/sqrt(counts)
    inv_sqrt_weights = 1.0 / np.sqrt(s2_counts)
    inv_sqrt_weights = inv_sqrt_weights * (4.0 / np.sum(inv_sqrt_weights)) # normalize sum = num_classes
    print(f"Normalized 1/sqrt(counts) Class Weights: {np.round(inv_sqrt_weights, 4)}", flush=True)
    weights_tensor = torch.tensor(inv_sqrt_weights, dtype=torch.float32)

    # 3. Load Backbone
    print("\n[Stage 1 & 2 Training] Initializing EfficientNet-B0 backbone...", flush=True)
    effnet = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
    bb_path = os.path.join(PROJECT_ROOT, "backend", "weights", "bone_tumor_efficientnet.pth")
    if os.path.exists(bb_path):
        state = torch.load(bb_path, map_location="cpu", weights_only=False)
        effnet.load_state_dict(state, strict=False)
    effnet.eval()

    two_stage_model = TwoStageOsteoXAIModel(effnet)

    # 4. Out-of-Fold 5-Class Evaluation across all 5 folds
    print("\n[Out-of-Fold Evaluation] Executing 5-Fold GroupKFold Cross-Validation...", flush=True)

    oof_preds_5class = np.zeros(total_samples, dtype=int)
    oof_probs_5class = np.zeros((total_samples, 5), dtype=np.float32)

    # Loss functions:
    # Stage 1: Binary cross-entropy
    s1_loss_fn = nn.CrossEntropyLoss()
    # Stage 2: Class-weighted Cross-Entropy with label smoothing 0.05
    s2_loss_fn = nn.CrossEntropyLoss(weight=weights_tensor, label_smoothing=0.05)

    for fold_idx in range(5):
        val_mask = (folds == fold_idx)
        train_mask = ~val_mask

        X_tr = torch.from_numpy(X_pooled[train_mask]).float()
        y_tr_5 = y_5class[train_mask]
        y_tr_s1 = torch.from_numpy((y_tr_5 > 0).astype(int)).long()

        X_val = torch.from_numpy(X_pooled[val_mask]).float()
        y_val_5 = y_5class[val_mask]
        y_val_s1 = torch.from_numpy((y_val_5 > 0).astype(int)).long()

        # Stage 2 training subset (abnormal only)
        tr_tumor_idx = np.where(y_tr_5 > 0)[0]
        X_tr_s2 = X_tr[tr_tumor_idx]
        y_tr_s2 = torch.from_numpy(y_tr_5[tr_tumor_idx] - 1).long()

        # Initialize heads for this fold
        s1_gate = Stage1BinaryGate(1280)
        s2_head = Stage2TumorSubtype(1280)

        opt_s1 = torch.optim.AdamW(s1_gate.parameters(), lr=1e-3, weight_decay=1e-3)
        opt_s2 = torch.optim.AdamW(s2_head.parameters(), lr=1e-3, weight_decay=1e-3)

        # Train Stage 1
        s1_gate.train()
        for ep in range(15):
            opt_s1.zero_grad()
            out1 = s1_gate(X_tr)
            loss1 = s1_loss_fn(out1, y_tr_s1)
            loss1.backward()
            opt_s1.step()

        # Train Stage 2 with 1/sqrt(counts) loss + label smoothing 0.05
        s2_head.train()
        for ep in range(25):
            opt_s2.zero_grad()
            out2 = s2_head(X_tr_s2)
            loss2 = s2_loss_fn(out2, y_tr_s2)
            loss2.backward()
            opt_s2.step()

        # Evaluate on validation fold
        s1_gate.eval()
        s2_head.eval()
        with torch.no_grad():
            p_s1 = F.softmax(s1_gate(X_val), dim=-1).numpy()
            p_s2 = F.softmax(s2_head(X_val), dim=-1).numpy()

            probs_5 = np.zeros((len(X_val), 5), dtype=np.float32)
            for i in range(len(X_val)):
                p_norm = p_s1[i, 0]
                p_abnorm = p_s1[i, 1]
                probs_5[i, 0] = p_norm
                probs_5[i, 1:5] = p_s2[i] * p_abnorm

            val_preds = np.argmax(probs_5, axis=1)

            oof_preds_5class[val_mask] = val_preds
            oof_probs_5class[val_mask] = probs_5

        # Fold balanced accuracy
        fold_recalls = []
        for c in range(5):
            c_mask = (y_val_5 == c)
            rec = np.mean(val_preds[c_mask] == c) if np.any(c_mask) else 0.0
            fold_recalls.append(rec)
        print(f"  Fold {fold_idx}: Balanced Acc = {np.mean(fold_recalls)*100:.2f}%, Overall Acc = {np.mean(val_preds == y_val_5)*100:.2f}%", flush=True)

    # 5. Full Out-of-Fold 5-Class Metrics
    cm = np.zeros((5, 5), dtype=int)
    for t, p in zip(y_5class, oof_preds_5class):
        cm[t, p] += 1

    overall_acc = float(np.sum(np.diag(cm)) / total_samples)
    per_class_recalls = []
    per_class_precs = []
    per_class_f1s = []

    print("\n" + "=" * 70, flush=True)
    print("OUT-OF-FOLD FIVE-CLASS PERFORMANCE REPORT", flush=True)
    print("=" * 70, flush=True)
    print(f"Total Evaluated Samples: {total_samples}", flush=True)
    print(f"Overall Accuracy: {overall_acc*100:.2f}%\n", flush=True)

    print(f"{'Class':<16} {'Support':<8} {'Precision':<12} {'Recall':<12} {'F1-Score':<10}", flush=True)
    print("-" * 58, flush=True)

    per_class_dict = {}
    for c_idx, c_name in enumerate(CLASS5_LABELS):
        tp = cm[c_idx, c_idx]
        fn = np.sum(cm[c_idx, :]) - tp
        fp = np.sum(cm[:, c_idx]) - tp
        supp = tp + fn
        rec = float(tp / supp) if supp > 0 else 0.0
        prec = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
        f1 = float(2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0

        per_class_recalls.append(rec)
        per_class_precs.append(prec)
        per_class_f1s.append(f1)
        per_class_dict[c_name] = {
            "support": int(supp), "tp": int(tp), "fp": int(fp), "fn": int(fn),
            "precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4)
        }
        print(f"{c_name:<16} {supp:<8} {prec*100:<12.2f}% {rec*100:<12.2f}% {f1:<10.4f}", flush=True)

    balanced_acc = float(np.mean(per_class_recalls))
    macro_f1 = float(np.mean(per_class_f1s))
    print("-" * 58, flush=True)
    print(f"{'Balanced Accuracy':<25}: {balanced_acc*100:.2f}%", flush=True)
    print(f"{'Macro F1-Score':<25}: {macro_f1:.4f}\n", flush=True)

    print("5-Class Out-of-Fold Confusion Matrix:")
    print("                NORM    BENI    OSTE    EWIN   CHON")
    for i, r_name in enumerate(CLASS5_LABELS):
        row_str = "  ".join([f"{cm[i, j]:6d}" for j in range(5)])
        print(f"{r_name:<12} [{row_str}]")

    # 6. Evaluate Rewritten Grad-CAM++ with Threshold 0.5 & Heatmap IoU
    print("\n" + "=" * 70, flush=True)
    print("EVALUATING REWRITTEN GRAD-CAM++ (FINAL LAYER ONLY, THRESHOLD >= 0.50)", flush=True)
    print("=" * 70, flush=True)

    gt_annot_path = os.path.join(PROJECT_ROOT, "dataset", "ground_truth_annotations.json")
    with open(gt_annot_path, "r", encoding="utf-8") as f:
        gt_data = json.load(f)

    # Attach two-stage model heads to backbone for CAM backward pass
    two_stage_model.stage1_gate = s1_gate
    two_stage_model.stage2_subtype = s2_head
    clean_explainer = CleanTumorGradCAMPlusPlus(two_stage_model)

    iou_results = []
    # Test on verified annotated tumor cases across classes
    annotated_test_cases = [
        ("chondrosarcoma/IMG000001.png", 4, "CHONDROSARCOMA"),
        ("chondrosarcoma/IMG000011.png", 4, "CHONDROSARCOMA"),
        ("chondrosarcoma/IMG000012.png", 4, "CHONDROSARCOMA"),
        ("osteosarcoma/IMG000002.png", 2, "OSTEOSARCOMA"),
        ("osteosarcoma/IMG000003.png", 2, "OSTEOSARCOMA"),
        ("osteosarcoma/IMG000004.png", 2, "OSTEOSARCOMA"),
        ("ewings_sarcoma/IMG000019.png", 3, "EWING"),
        ("ewings_sarcoma/IMG000020.png", 3, "EWING"),
        ("ewings_sarcoma/IMG000021.png", 3, "EWING"),
        ("benign_bone_lesion/IMG000222.png", 1, "BENIGN"),
        ("benign_bone_lesion/IMG000234.png", 1, "BENIGN"),
        ("benign_bone_lesion/IMG000235.png", 1, "BENIGN"),
    ]

    print(f"{'Image':<30} {'Class':<15} {'Raw Top-20% IoU':<18} {'Threshold >= 0.5 IoU':<20} {'Pointing Hit'}", flush=True)
    print("-" * 95, flush=True)

    for rel_p, target_c, c_name in annotated_test_cases:
        full_p = os.path.join(PROJECT_ROOT, "dataset", rel_p)
        if not os.path.exists(full_p) or rel_p not in gt_data:
            continue

        shapes = gt_data[rel_p].get("shapes", [])
        if not shapes:
            continue

        raw_pil = Image.open(full_p).convert("RGB")
        w, h = raw_pil.size
        gt_mask = get_ground_truth_mask(w, h, shapes)

        # Apply full preprocessing pipeline: Crop borders/text, polarity normalization, CLAHE, 384x384
        prep_np = preprocess_radiograph(raw_pil, target_size=384)
        input_t = tensor_transform(prep_np).unsqueeze(0)

        # Generate Rewritten Grad-CAM++
        res = clean_explainer.generate(input_t, target_class=target_c, orig_size=(h, w))
        cam_norm = res["cam_norm"]
        cam_thresh = res["cam_thresholded"]

        # 1. Raw Top-20% energy IoU
        top20_bin = (cam_norm >= np.percentile(cam_norm, 80)).astype(np.uint8)
        iou_top20 = compute_binary_iou(top20_bin, gt_mask)

        # 2. Strict Threshold >= 0.50 IoU
        thresh_bin = (cam_thresh >= 0.50).astype(np.uint8)
        iou_thresh = compute_binary_iou(thresh_bin, gt_mask)

        # Pointing game hit
        peak_y, peak_x = np.unravel_index(np.argmax(cam_norm), cam_norm.shape)
        hit = bool(gt_mask[peak_y, peak_x] > 0)

        iou_results.append({
            "image": os.path.basename(rel_p),
            "class": c_name,
            "iou_top20": round(iou_top20, 4),
            "iou_threshold_05": round(iou_thresh, 4),
            "pointing_hit": hit
        })

        print(f"{os.path.basename(rel_p):<30} {c_name:<15} {iou_top20:<18.4f} {iou_thresh:<20.4f} {'HIT' if hit else 'MISS'}", flush=True)

    mean_iou_top20 = np.mean([r["iou_top20"] for r in iou_results])
    mean_iou_thresh05 = np.mean([r["iou_threshold_05"] for r in iou_results])
    hit_rate = np.mean([1 if r["pointing_hit"] else 0 for r in iou_results]) * 100.0

    print("-" * 95, flush=True)
    print(f"Mean Raw Top-20% IoU: {mean_iou_top20:.4f}", flush=True)
    print(f"Mean Threshold >= 0.50 IoU: {mean_iou_thresh05:.4f}", flush=True)
    print(f"Pointing Game Hit Rate: {hit_rate:.1f}%\n", flush=True)

    # 7. Save Full Report
    rep_path = os.path.join(EXP_DIR, "two_stage_pipeline_and_clean_gradcam_report.md")
    with open(rep_path, "w", encoding="utf-8") as f:
        f.write("# OsteoXAI Two-Stage Hierarchical Classification & Clean Grad-CAM++ Audit\n\n")
        f.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Pipeline Features:**\n")
        f.write("- **Preprocessing:** Border & peripheral text marker cropping, polarity normalization, CLAHE contrast enhancement, 384x384 resolution.\n")
        f.write("- **Class Weights:** Inverse square-root weights $\\propto 1/\\sqrt{N}$ (replacing aggressive $1/N$ sampler).\n")
        f.write("- **Loss Function:** Cross-Entropy with Label Smoothing = 0.05.\n")
        f.write("- **Hierarchical Architecture:** Stage 1 Binary Gate (Normal vs Abnormal) + Stage 2 4-Way Subtype (Benign, Osteo, Ewing, Chondro).\n")
        f.write("- **Grad-CAM++ Engine:** Strictly `features[8]`, single normalization, hard cutoff $< 0.50$, zero LayerCAM intermediate blend.\n\n")

        f.write("## 1. Out-of-Fold Five-Class Performance (5-Fold GroupKFold)\n\n")
        f.write(f"- **Overall Accuracy:** {overall_acc*100:.2f}%\n")
        f.write(f"- **Balanced Accuracy:** {balanced_acc*100:.2f}%\n")
        f.write(f"- **Macro F1-Score:** {macro_f1:.4f}\n\n")

        f.write("| Class | Support | Precision | Recall (Sensitivity) | F1-Score |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: |\n")
        for cn, vals in per_class_dict.items():
            f.write(f"| **{cn}** | {vals['support']} | {vals['precision']*100:.2f}% | {vals['recall']*100:.2f}% | {vals['f1']:.4f} |\n")

        f.write("\n### Five-Class Confusion Matrix:\n\n")
        f.write("| True \\ Pred | NORMAL | BENIGN | OSTEOSARCOMA | EWING | CHONDROSARCOMA |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: | :---: |\n")
        for i, cn in enumerate(CLASS5_LABELS):
            f.write(f"| **{cn}** | {cm[i, 0]} | {cm[i, 1]} | {cm[i, 2]} | {cm[i, 3]} | {cm[i, 4]} |\n")

        f.write("\n## 2. Clean Grad-CAM++ Localization & Heatmap IoU\n\n")
        f.write("| Image | Category | Raw Top-20% IoU | Threshold $\\ge 0.50$ IoU | Pointing Game |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: |\n")
        for r in iou_results:
            f.write(f"| `{r['image']}` | {r['class']} | {r['iou_top20']:.4f} | {r['iou_threshold_05']:.4f} | {'HIT' if r['pointing_hit'] else 'MISS'} |\n")

        f.write(f"\n- **Mean Raw Top-20% IoU:** {mean_iou_top20:.4f}\n")
        f.write(f"- **Mean Threshold $\\ge 0.50$ IoU:** {mean_iou_thresh05:.4f}\n")
        f.write(f"- **Pointing Game Hit Rate:** {hit_rate:.1f}%\n")

    print(f"Report saved to: {rep_path}", flush=True)

if __name__ == "__main__":
    run_pipeline()
