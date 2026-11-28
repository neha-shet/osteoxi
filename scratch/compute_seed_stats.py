import json
import numpy as np

with open('outputs/phase31/audit/PHASE31_METRICS.json') as f:
    data = json.load(f)

seeds = data['five_seed_individual']
keys = ['accuracy', 'balanced_accuracy', 'macro_f1', 'malignant_sensitivity', 'malignant_to_benign_misses', 'malignant_to_normal_misses', 'ewing_recall', 'chondro_recall', 'ece']

print("Five-Seed Individual Metrics:")
if isinstance(seeds, list):
    seeds_dict = {f"seed_{i}": m for i, m in enumerate(seeds)}
else:
    seeds_dict = seeds

for s, m in seeds_dict.items():
    print(f"Seed {s}: Acc={m['accuracy']*100:.2f}%, BAcc={m['balanced_accuracy']*100:.2f}%, Macro-F1={m['macro_f1']:.4f}, MalSens={m['malignant_sensitivity']*100:.2f}%, Ewing={m['ewing_recall']*100:.1f}%, Chondro={m['chondro_recall']*100:.1f}%")

print("\nMean +/- SD across 5 seeds:")
for k in keys:
    vals = [m[k] for m in seeds_dict.values()]
    print(f"  {k:30s}: {np.mean(vals):.4f} +/- {np.std(vals):.4f}")
