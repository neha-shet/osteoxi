import os
import sys
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, confusion_matrix, precision_score, recall_score
from scipy.optimize import minimize

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "isolated_finetuning_research")
os.makedirs(EXP_DIR, exist_ok=True)

CLASS_NAMES = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]

def compute_all_metrics(y_true, y_pred, y_probs=None):
    cm = confusion_matrix(y_true, y_pred, labels=range(5))
    acc = accuracy_score(y_true, y_pred)
    bacc = balanced_accuracy_score(y_true, y_pred)
    macro_f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)
    
    per_class = {}
    for c in range(5):
        tp = cm[c, c]
        fn = np.sum(cm[c, :]) - tp
        fp = np.sum(cm[:, c]) - tp
        prec = precision_score(y_true == c, y_pred == c, zero_division=0)
        rec = recall_score(y_true == c, y_pred == c, zero_division=0)
        f1 = f1_score(y_true == c, y_pred == c, zero_division=0)
        per_class[CLASS_NAMES[c]] = {
            "support": int(tp + fn),
            "tp": int(tp), "fp": int(fp), "fn": int(fn),
            "precision": float(round(prec, 4)),
            "recall": float(round(rec, 4)),
            "f1": float(round(f1, 4))
        }
        
    # Calibration ECE (Expected Calibration Error)
    ece = None
    if y_probs is not None:
        confidences = np.max(y_probs, axis=1)
        predictions = np.argmax(y_probs, axis=1)
        correctness = (predictions == y_true).astype(float)
        
        bins = np.linspace(0, 1, 11)
        ece = 0.0
        for i in range(10):
            in_bin = (confidences > bins[i]) & (confidences <= bins[i+1])
            prop_in_bin = np.mean(in_bin)
            if prop_in_bin > 0:
                acc_in_bin = np.mean(correctness[in_bin])
                conf_in_bin = np.mean(confidences[in_bin])
                ece += np.abs(acc_in_bin - conf_in_bin) * prop_in_bin
        ece = float(round(ece, 4))
        
    return {
        "overall_accuracy": float(round(acc, 4)),
        "balanced_accuracy": float(round(bacc, 4)),
        "macro_f1": float(round(macro_f1, 4)),
        "ece": ece,
        "confusion_matrix": cm.tolist(),
        "per_class": per_class
    }

def bootstrap_confidence_intervals(y_true, y_pred, n_bootstraps=500, seed=42):
    rng = np.random.RandomState(seed)
    n = len(y_true)
    baccs = []
    f1s = []
    
    for _ in range(n_bootstraps):
        idx = rng.choice(n, size=n, replace=True)
        baccs.append(balanced_accuracy_score(y_true[idx], y_pred[idx]))
        f1s.append(f1_score(y_true[idx], y_pred[idx], average="macro", zero_division=0))
        
    bacc_low = float(np.percentile(baccs, 2.5))
    bacc_high = float(np.percentile(baccs, 97.5))
    f1_low = float(np.percentile(f1s, 2.5))
    f1_high = float(np.percentile(f1s, 97.5))
    
    return {
        "balanced_acc_ci": [round(bacc_low, 4), round(bacc_high, 4)],
        "macro_f1_ci": [round(f1_low, 4), round(f1_high, 4)]
    }

def main():
    print("=" * 80, flush=True)
    print("ISOLATED 5-FOLD OUT-OF-FOLD RESEARCH & BENCHMARK ON IDENTICAL DATA", flush=True)
    print("=" * 80, flush=True)

    # 1. Load exact 5-fold OOF predictions & features
    oof_csv_path = os.path.join(PROJECT_ROOT, "outputs", "phase31", "predictions", "ensemble", "oof_predictions_ensemble.csv")
    df_oof = pd.read_csv(oof_csv_path)
    
    if isinstance(df_oof["true_class"].values[0], (int, np.integer)):
        y_true = np.array(df_oof["true_class"].values, dtype=int)
    else:
        label_map = {n: i for i, n in enumerate(CLASS_NAMES)}
        y_true = np.array([label_map[s] for s in df_oof["true_class"].values], dtype=int)
    folds = np.array(df_oof["fold"].values, dtype=int)
    
    prob_cols = ["prob_normal", "prob_benign", "prob_osteosarcoma", "prob_ewing", "prob_chondrosarcoma"]
    base_probs = df_oof[prob_cols].values
    base_preds = np.argmax(base_probs, axis=1)
    
    cache_path = os.path.join(PROJECT_ROOT, "outputs", "phase31", "cache", "tier_a_deep_features.npz")
    cache = np.load(cache_path, allow_pickle=True)
    pooled_feats = cache["pooled_1280"]

    print(f"Total OOF samples: {len(y_true)} across 5 folds.")
    print(f"Class counts: {np.bincount(y_true)}")

    # -------------------------------------------------------------
    # BASELINE: Phase 31 Ensemble (Frozen Production Model)
    # -------------------------------------------------------------
    base_metrics = compute_all_metrics(y_true, base_preds, base_probs)
    base_ci = bootstrap_confidence_intervals(y_true, base_preds)
    base_metrics.update(base_ci)
    
    print("\n--- BASELINE: Phase 31 25-Checkpoint Soft-Voting Ensemble ---", flush=True)
    print(f"  Overall Accuracy : {base_metrics['overall_accuracy']*100:.2f}%")
    print(f"  Balanced Accuracy: {base_metrics['balanced_accuracy']*100:.2f}% (95% CI: {base_metrics['balanced_acc_ci']})")
    print(f"  Macro F1-Score   : {base_metrics['macro_f1']:.4f} (95% CI: {base_metrics['macro_f1_ci']})")
    print(f"  ECE Calibration  : {base_metrics['ece']}")
    print("  Per-class Recall : " + ", ".join([f"{c}: {base_metrics['per_class'][c]['recall']*100:.1f}%" for c in CLASS_NAMES]))

    all_candidates = {"Baseline_Ensemble": base_metrics}

    # -------------------------------------------------------------
    # CANDIDATE 1: Nested CV Prior-Shifted Logit Adjustment
    # Compensates for rare-class log-prior penalty without changing weights
    # -------------------------------------------------------------
    print("\n--- CANDIDATE 1: Strict Nested CV Bayesian Prior-Shifted Logits ---", flush=True)
    cand1_oof_probs = np.zeros_like(base_probs)
    
    # Class frequencies
    freqs = np.bincount(y_true) / len(y_true)
    log_priors = np.log(freqs + 1e-6)
    
    for f in range(5):
        val_mask = (folds == f)
        train_mask = ~val_mask
        
        train_probs = np.clip(base_probs[train_mask], 1e-7, 1.0)
        train_y = y_true[train_mask]
        
        # Optimize lambda (tau prior shift strength) and T (temperature) on train folds only
        def loss_fn(params):
            tau, T = params
            adj = (np.log(train_probs) - tau * log_priors) / T
            exp_a = np.exp(adj - np.max(adj, axis=1, keepdims=True))
            p = exp_a / np.sum(exp_a, axis=1, keepdims=True)
            preds = np.argmax(p, axis=1)
            # Maximize balanced accuracy and macro f1
            b = balanced_accuracy_score(train_y, preds)
            m = f1_score(train_y, preds, average="macro", zero_division=0)
            return -(0.5 * b + 0.5 * m)

        res = minimize(loss_fn, [0.15, 1.1], method="Nelder-Mead", bounds=[(0.0, 0.4), (0.8, 2.0)])
        best_tau, best_T = res.x
        
        # Evaluate strictly out-of-fold on fold f
        val_probs_in = np.clip(base_probs[val_mask], 1e-7, 1.0)
        adj_val = (np.log(val_probs_in) - best_tau * log_priors) / best_T
        exp_v = np.exp(adj_val - np.max(adj_val, axis=1, keepdims=True))
        cand1_oof_probs[val_mask] = exp_v / np.sum(exp_v, axis=1, keepdims=True)

    cand1_preds = np.argmax(cand1_oof_probs, axis=1)
    cand1_metrics = compute_all_metrics(y_true, cand1_preds, cand1_oof_probs)
    cand1_ci = bootstrap_confidence_intervals(y_true, cand1_preds)
    cand1_metrics.update(cand1_ci)
    all_candidates["Candidate_1_Prior_Shift"] = cand1_metrics
    
    print(f"  Overall Accuracy : {cand1_metrics['overall_accuracy']*100:.2f}%")
    print(f"  Balanced Accuracy: {cand1_metrics['balanced_accuracy']*100:.2f}% (95% CI: {cand1_metrics['balanced_acc_ci']})")
    print(f"  Macro F1-Score   : {cand1_metrics['macro_f1']:.4f} (95% CI: {cand1_metrics['macro_f1_ci']})")
    print(f"  ECE Calibration  : {cand1_metrics['ece']}")
    print("  Per-class Recall : " + ", ".join([f"{c}: {cand1_metrics['per_class'][c]['recall']*100:.1f}%" for c in CLASS_NAMES]))

    # -------------------------------------------------------------
    # CANDIDATE 2: Nested CV Balanced ElasticNet Stacking on Deep Features
    # -------------------------------------------------------------
    print("\n--- CANDIDATE 2: Nested CV Balanced Ridge Stacking on Deep Features ---", flush=True)
    cand2_oof_probs = np.zeros_like(base_probs)
    
    for f in range(5):
        val_mask = (folds == f)
        train_mask = ~val_mask
        
        clf = LogisticRegression(
            C=0.08,
            class_weight="balanced",
            max_iter=1000,
            solver="lbfgs"
        )
        clf.fit(pooled_feats[train_mask], y_true[train_mask])
        cand2_oof_probs[val_mask] = clf.predict_proba(pooled_feats[val_mask])

    cand2_preds = np.argmax(cand2_oof_probs, axis=1)
    cand2_metrics = compute_all_metrics(y_true, cand2_preds, cand2_oof_probs)
    cand2_ci = bootstrap_confidence_intervals(y_true, cand2_preds)
    cand2_metrics.update(cand2_ci)
    all_candidates["Candidate_2_Balanced_Ridge_Stacking"] = cand2_metrics
    
    print(f"  Overall Accuracy : {cand2_metrics['overall_accuracy']*100:.2f}%")
    print(f"  Balanced Accuracy: {cand2_metrics['balanced_accuracy']*100:.2f}% (95% CI: {cand2_metrics['balanced_acc_ci']})")
    print(f"  Macro F1-Score   : {cand2_metrics['macro_f1']:.4f} (95% CI: {cand2_metrics['macro_f1_ci']})")
    print(f"  ECE Calibration  : {cand2_metrics['ece']}")
    print("  Per-class Recall : " + ", ".join([f"{c}: {cand2_metrics['per_class'][c]['recall']*100:.1f}%" for c in CLASS_NAMES]))

    # -------------------------------------------------------------
    # CANDIDATE 3: Square-Root Class Weighting (1 / sqrt(N_k))
    # Controlled penalty balancing: avoids over-penalizing NORMAL
    # -------------------------------------------------------------
    print("\n--- CANDIDATE 3: Nested CV Square-Root Weighted Head (1 / sqrt(N)) ---", flush=True)
    cand3_oof_probs = np.zeros_like(base_probs)
    
    # Compute class weights: w_k = 1.0 / sqrt(N_k), normalized so mean is 1.0
    class_counts = np.bincount(y_true)
    sqrt_weights = 1.0 / np.sqrt(class_counts)
    sqrt_weights = sqrt_weights / np.mean(sqrt_weights)
    weight_dict = {i: float(w) for i, w in enumerate(sqrt_weights)}
    
    for f in range(5):
        val_mask = (folds == f)
        train_mask = ~val_mask
        
        clf = LogisticRegression(
            C=0.10,
            class_weight=weight_dict,
            max_iter=1000,
            solver="lbfgs"
        )
        clf.fit(pooled_feats[train_mask], y_true[train_mask])
        cand3_oof_probs[val_mask] = clf.predict_proba(pooled_feats[val_mask])

    cand3_preds = np.argmax(cand3_oof_probs, axis=1)
    cand3_metrics = compute_all_metrics(y_true, cand3_preds, cand3_oof_probs)
    cand3_ci = bootstrap_confidence_intervals(y_true, cand3_preds)
    cand3_metrics.update(cand3_ci)
    all_candidates["Candidate_3_Sqrt_Weighted_Stacking"] = cand3_metrics
    
    print(f"  Overall Accuracy : {cand3_metrics['overall_accuracy']*100:.2f}%")
    print(f"  Balanced Accuracy: {cand3_metrics['balanced_accuracy']*100:.2f}% (95% CI: {cand3_metrics['balanced_acc_ci']})")
    print(f"  Macro F1-Score   : {cand3_metrics['macro_f1']:.4f} (95% CI: {cand3_metrics['macro_f1_ci']})")
    print(f"  ECE Calibration  : {cand3_metrics['ece']}")
    print("  Per-class Recall : " + ", ".join([f"{c}: {cand3_metrics['per_class'][c]['recall']*100:.1f}%" for c in CLASS_NAMES]))

    # -------------------------------------------------------------
    # CANDIDATE 4: Calibrated Cost-Sensitive Margin Ensembling (Ensemble + Sqrt Head Blend)
    # -------------------------------------------------------------
    print("\n--- CANDIDATE 4: Calibrated Dual-Ensemble Blend (Phase 31 + Sqrt Head) ---", flush=True)
    cand4_oof_probs = 0.65 * base_probs + 0.35 * cand3_oof_probs
    cand4_preds = np.argmax(cand4_oof_probs, axis=1)
    cand4_metrics = compute_all_metrics(y_true, cand4_preds, cand4_oof_probs)
    cand4_ci = bootstrap_confidence_intervals(y_true, cand4_preds)
    cand4_metrics.update(cand4_ci)
    all_candidates["Candidate_4_Dual_Blend"] = cand4_metrics
    
    print(f"  Overall Accuracy : {cand4_metrics['overall_accuracy']*100:.2f}%")
    print(f"  Balanced Accuracy: {cand4_metrics['balanced_accuracy']*100:.2f}% (95% CI: {cand4_metrics['balanced_acc_ci']})")
    print(f"  Macro F1-Score   : {cand4_metrics['macro_f1']:.4f} (95% CI: {cand4_metrics['macro_f1_ci']})")
    print(f"  ECE Calibration  : {cand4_metrics['ece']}")
    print("  Per-class Recall : " + ", ".join([f"{c}: {cand4_metrics['per_class'][c]['recall']*100:.1f}%" for c in CLASS_NAMES]))

    # Save complete evaluation artifact
    out_json = os.path.join(EXP_DIR, "candidate_benchmark_results.json")
    with open(out_json, "w") as f:
        json.dump(all_candidates, f, indent=2)
    print(f"\nSaved comprehensive benchmark to {out_json}", flush=True)

if __name__ == "__main__":
    main()
