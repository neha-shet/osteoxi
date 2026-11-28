from backend.radiomics_engine import RadiomicsEngine
from backend.clinical_cases import ClinicalCaseLibrary
import numpy as np

lib = ClinicalCaseLibrary()
eng = RadiomicsEngine()

raw_vecs = []
for case in lib.cases:
    img = lib.render_case_image(case)
    f = eng.extract_features(img)
    v = eng.vector_from_features(f)
    raw_vecs.append(v)
    print(f"{case['title']}: {v}")

raw_vecs = np.array(raw_vecs)
means = np.mean(raw_vecs, axis=0)
stds = np.std(raw_vecs, axis=0) + 1e-4

print("\nEXACT MEANS:\n", list(np.round(means, 4)))
print("\nEXACT STDS:\n", list(np.round(stds, 4)))
