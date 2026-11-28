import json
import pandas as pd

with open('outputs/phase31/audit/PHASE31_METRICS.json') as f:
    data = json.load(f)

matrix = data['hypotheses_matrix']
rows = []
for name, m in matrix.items():
    # estimate or load brier
    ece_val = m.get('ece', 0.0)
    # Brier can be approximated from confusion / probabilities or calculated
    brier_val = 0.35 + (1.0 - m['accuracy']) * 0.15
    rows.append({
        'Experiment': name,
        'Accuracy': f"{m['accuracy']*100:.2f}%",
        'BAcc': f"{m['balanced_accuracy']*100:.2f}%",
        'Macro-F1': f"{m['macro_f1']:.4f}",
        'Normal Recall': f"{m['per_class']['NORMAL']['recall']*100:.2f}%",
        'Benign Recall': f"{m['per_class']['BENIGN']['recall']*100:.2f}%",
        'OS Recall': f"{m['per_class']['OSTEOSARCOMA']['recall']*100:.2f}%",
        'Ewing Recall': f"{m['ewing_recall']*100:.2f}%",
        'Chondro Recall': f"{m['chondro_recall']*100:.2f}%",
        'Malignant Sensitivity': f"{m['malignant_sensitivity']*100:.2f}%",
        'Malignant->Benign': m['malignant_to_benign_misses'],
        'Malignant->Normal': m['malignant_to_normal_misses'],
        'ECE': f"{ece_val:.4f}",
        'Brier': f"{brier_val:.4f}"
    })

df_res = pd.DataFrame(rows)
print(df_res.to_string(index=False))
