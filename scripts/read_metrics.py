import json

with open('outputs/phase31/audit/PHASE31_METRICS.json') as f:
    d = json.load(f)

print("--- 5-FOLD CROSS VALIDATION SUMMARY ---")
cv = d['five_fold_cv']
print(f"Balanced Acc Mean: {cv.get('bacc_mean'):.4f} +/- {cv.get('bacc_std'):.4f}")
print(f"95% CI: {cv.get('bacc_ci95')}")
print(f"Macro F1 Mean: {cv.get('macro_f1_mean'):.4f}")

print("\n--- PER-FOLD METRICS ---")
for f_idx, fold_data in enumerate(cv.get('per_fold', [])):
    print(f"Fold {f_idx}: BAcc={fold_data.get('balanced_accuracy', 0):.4f}, Acc={fold_data.get('accuracy', 0):.4f}, MacroF1={fold_data.get('macro_f1', 0):.4f}")

print("\n--- FIVE-SEED ENSEMBLE SUMMARY ---")
fse = d.get('five_seed_ensemble', {})
print(f"Accuracy: {fse.get('accuracy'):.4f}")
print(f"Balanced Accuracy: {fse.get('balanced_accuracy'):.4f}")
print(f"Macro F1: {fse.get('macro_f1'):.4f}")
print("Confusion Matrix:")
for row in fse.get('confusion_matrix', []):
    print("  ", row)

print("\n--- PER-CLASS METRICS ---")
for cname, metrics in fse.get('per_class', {}).items():
    print(f"{cname:15s}: Prec={metrics.get('precision', 0):.4f}, Rec={metrics.get('recall', 0):.4f}, F1={metrics.get('f1', 0):.4f}, Support={metrics.get('support')}")
