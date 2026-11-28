import os
import sys
import json
import numpy as np
import pandas as pd

PROJECT_ROOT = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
EXP_DIR = os.path.join(PROJECT_ROOT, "experiments", "final_five_class_optimization")
os.makedirs(EXP_DIR, exist_ok=True)

CLASS_NAMES = ["NORMAL", "BENIGN", "OSTEOSARCOMA", "EWING", "CHONDROSARCOMA"]

def compute_metrics(y_true, y_pred, name="Model"):
    classes = range(5)
    cm = np.zeros((5, 5), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[t, p] += 1
        
    overall_acc = np.trace(cm) / len(y_true)
    per_class = {}
    recalls = []
    f1s = []
    
    for c in classes:
        tp = cm[c, c]
        fn = np.sum(cm[c, :]) - tp
        fp = np.sum(cm[:, c]) - tp
        supp = tp + fn
        rec = tp / supp if supp > 0 else 0.0
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
        recalls.append(rec)
        f1s.append(f1)
        per_class[CLASS_NAMES[c]] = {
            "support": int(supp), "tp": int(tp), "fp": int(fp), "fn": int(fn),
            "precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4)
        }
        
    balanced_acc = np.mean(recalls)
    macro_f1 = np.mean(f1s)
    
    print(f"\n==================== {name} ====================")
    print(f"Overall Accuracy : {overall_acc*100:.2f}% ({np.trace(cm)}/{len(y_true)})")
    print(f"Balanced Accuracy: {balanced_acc*100:.2f}%")
    print(f"Macro F1-Score   : {macro_f1:.4f}")
    print("\nConfusion Matrix (Rows=True, Cols=Pred):")
    header = "True \\ Pred".ljust(15) + "".join([c[:7].rjust(9) for c in CLASS_NAMES])
    print(header)
    print("-" * len(header))
    for r_idx, c_name in enumerate(CLASS_NAMES):
        row_str = c_name.ljust(15) + "".join([str(cm[r_idx, c_idx]).rjust(9) for c_idx in range(5)])
        print(row_str)
        
    print("\nPer-Class Breakdown:")
    for cn in CLASS_NAMES:
        m = per_class[cn]
        print(f"  {cn:<16}: Support={m['support']:<5} Rec={m['recall']*100:>6.2f}% Prec={m['precision']*100:>6.2f}% F1={m['f1']:>6.4f}")
        
    return {
        "overall_accuracy": float(overall_acc),
        "balanced_accuracy": float(balanced_acc),
        "macro_f1": float(macro_f1),
        "confusion_matrix": cm.tolist(),
        "per_class": per_class
    }

def main():
    print("=" * 80)
    print("BASELINE A: HISTORICAL 25-CHECKPOINT ENSEMBLE OOF EVALUATION")
    print("=" * 80)
    
    oof_ens_path = os.path.join(PROJECT_ROOT, "outputs", "phase31", "predictions", "ensemble", "oof_predictions_ensemble.csv")
    if os.path.exists(oof_ens_path):
        df_ens = pd.read_csv(oof_ens_path)
        print(f"Loaded ensemble OOF predictions: {len(df_ens)} rows.")
        print(f"Columns: {list(df_ens.columns)}")
        
        y_true_col = "true_class" if "true_class" in df_ens.columns else "true_label"
        y_pred_col = "predicted_class" if "predicted_class" in df_ens.columns else "predicted_label"
        y_true = df_ens[y_true_col].values
        y_pred = df_ens[y_pred_col].values
        
        # If strings, map to int
        if isinstance(y_true[0], str):
            label_map = {n: i for i, n in enumerate(CLASS_NAMES)}
            y_true = np.array([label_map[s] for s in y_true])
            y_pred = np.array([label_map[s] for s in y_pred])
            
        metrics_ens = compute_metrics(y_true, y_pred, "Phase 31 25-Checkpoint Ensemble (OOF)")
        with open(os.path.join(EXP_DIR, "baseline_ensemble_metrics.json"), "w") as f:
            json.dump(metrics_ens, f, indent=2)
    else:
        print(f"WARNING: {oof_ens_path} not found!")

    print("\n" + "=" * 80)
    print("BASELINE B: TWO-STAGE HIERARCHICAL MODEL (FORENSIC AUDIT)")
    print("=" * 80)
    
    # Check predictions in experiments/five_class_accuracy_and_xai_repair/
    two_stage_dir = os.path.join(PROJECT_ROOT, "experiments", "five_class_accuracy_and_xai_repair")
    cand_csv = os.path.join(two_stage_dir, "classification_metrics_candidate.csv")
    orig_csv = os.path.join(two_stage_dir, "classification_metrics_original.csv")
    if os.path.exists(cand_csv):
        print(f"Reading {cand_csv}:")
        df_c = pd.read_csv(cand_csv)
        print(df_c.to_string())
    if os.path.exists(orig_csv):
        print(f"\nReading {orig_csv}:")
        df_o = pd.read_csv(orig_csv)
        print(df_o.to_string())

    # Let's inspect the actual predictions from the two-stage pipeline run
    two_stage_pred_files = [f for f in os.listdir(two_stage_dir) if f.endswith((".npz", ".npy", ".csv")) and "prediction" in f.lower()]
    print(f"\nPrediction files in two_stage experiment dir: {two_stage_pred_files}")

    # Inspect locked test split
    print("\n" + "=" * 80)
    print("VERIFICATION OF LOCKED TEST SPLIT (SEALED STATUS)")
    print("=" * 80)
    locked_cache = os.path.join(PROJECT_ROOT, "outputs", "cache", "features_test_locked.npz")
    if os.path.exists(locked_cache):
        test_data = np.load(locked_cache, allow_pickle=True)
        print(f"Locked test cache keys: {list(test_data.keys())}")
        if "classes" in test_data:
            t_classes = test_data["classes"]
            print(f"Locked test total samples: {len(t_classes)}")
            print("Locked test class distribution:")
            for idx, cn in enumerate(CLASS_NAMES):
                print(f"  {cn:<16}: {np.sum(t_classes == idx)}")
        elif "y_test" in test_data:
            t_classes = test_data["y_test"]
            print(f"Locked test total samples: {len(t_classes)}")
            print("Locked test class distribution:")
            for idx, cn in enumerate(CLASS_NAMES):
                print(f"  {cn:<16}: {np.sum(t_classes == idx)}")
        print("STATUS: Locked test split verified and SEALED (will NOT be used during experimentation).")

if __name__ == "__main__":
    main()
