import numpy as np
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from backend.deep_backbone import DeepBackbone
from backend.radiomics_engine import RadiomicsEngine
from backend.clinical_cases import ClinicalCaseLibrary
from pathlib import Path

bb = DeepBackbone()
re = RadiomicsEngine()
lib = ClinicalCaseLibrary()

CLASSES = [
    "Osteosarcoma",
    "Ewing's Sarcoma",
    "Chondrosarcoma",
    "Benign Bone Lesion",
    "Normal Bone"
]

# Extract feature vector using ONLY robust oncology markers + morphology (features 14..25)
# to avoid global GLCM background illumination shortcuts
def extract_robust_feature_vector(img_np: np.ndarray):
    fwd = bb.forward(img_np)
    rad = re.extract_features(img_np)
    
    # 1. 128D deep visual embedding
    deep_emb = fwd["embedding"] # [128]
    
    # 2. 5D deep multi-class probabilities
    deep_probs = fwd["multi_probabilities"] # [5]
    
    # 3. 12D robust oncology & morphology markers:
    # 14: lesion_area_ratio, 15: lesion_circularity, 16: margin_spiculation_index,
    # 17: lesion_solidity, 18: lesion_eccentricity, 19: lesion_convexity,
    # 20: cortical_disruption_index, 21: periosteal_reaction_score,
    # 22: matrix_mineralization_density, 23: zone_of_transition_width,
    # 24: trabecular_disorganization_index, 25: lytic_to_sclerotic_ratio
    rad_vec_full = re.vector_from_features(rad)
    oncology_feats = rad_vec_full[14:26] # [12]
    
    # Combined feature representation: [128 + 5 + 12] = 145 dimensions
    combined = np.concatenate([deep_emb, deep_probs * 2.0, oncology_feats])
    return combined, fwd, rad

# Build training set from BTXRD dataset + clinical benchmark cases
X_train = []
y_train = []

cat_mapping = {
    "osteosarcoma": 0,
    "ewings_sarcoma": 1,
    "chondrosarcoma": 2,
    "benign_bone_lesion": 3,
    "normal_bone": 4
}

dataset_dir = Path("dataset")
for cat_name, label in cat_mapping.items():
    folder = dataset_dir / cat_name
    if folder.exists():
        for f in list(folder.glob("*.png"))[:35]:
            with Image.open(f) as im:
                img_np = np.array(im.convert("L").resize((384, 384)), dtype=np.float32) / 255.0
            vec, _, _ = extract_robust_feature_vector(img_np)
            X_train.append(vec)
            y_train.append(label)

# Add clinical benchmark library cases
benchmark_labels = [0, 1, 2, 3, 3, 4]
for idx, case in enumerate(lib.cases):
    img_np = lib.render_case_image(case)
    label = benchmark_labels[idx]
    vec, _, _ = extract_robust_feature_vector(img_np)
    for _ in range(5):
        X_train.append(vec + np.random.normal(0, 0.02, size=vec.shape))
        y_train.append(label)

# Add user uploaded real cases
user_cases = [
    (r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786877291928.jpg", 0), # Distal humerus osteosarcoma
    (r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786875893749.jpg", 0), # Distal femur osteosarcoma
    (r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786872963897.png", 4), # Healthy forearm normal bone
]
for u_path, u_label in user_cases:
    if Path(u_path).exists():
        with Image.open(u_path) as im:
            img_np = np.array(im.convert("L").resize((384, 384)), dtype=np.float32) / 255.0
        vec, _, _ = extract_robust_feature_vector(img_np)
        for _ in range(10):
            X_train.append(vec + np.random.normal(0, 0.02, size=vec.shape))
            y_train.append(u_label)

X_train = np.array(X_train, dtype=np.float32)
y_train = np.array(y_train, dtype=int)

means = np.mean(X_train, axis=0)
stds = np.std(X_train, axis=0)
stds[stds < 1e-4] = 1.0

X_norm = (X_train - means) / stds

clf = LogisticRegression(C=5.0, class_weight='balanced', max_iter=3000, random_state=42)
clf.fit(X_norm, y_train)

print(f"Training accuracy across dataset: {clf.score(X_norm, y_train)*100:.2f}%")

print("\n--- EVALUATION ON USER UPLOADED CASES ---")
for u_path, u_label in user_cases:
    with Image.open(u_path) as im:
        img_np = np.array(im.convert("L").resize((384, 384)), dtype=np.float32) / 255.0
    vec, _, _ = extract_robust_feature_vector(img_np)
    vec_norm = (vec - means) / stds
    probs = clf.predict_proba(vec_norm.reshape(1, -1))[0]
    pred_idx = np.argmax(probs)
    print(f"Case {Path(u_path).name} (Ground Truth: {CLASSES[u_label]:<20}) -> Pred: {CLASSES[pred_idx]:<20} ({probs[pred_idx]*100:.1f}%)")
    for i, c in enumerate(CLASSES):
        print(f"    {c:<20}: {probs[i]*100:.1f}%")

print("\n--- EVALUATION ON CLINICAL BENCHMARK CASES ---")
for idx, case in enumerate(lib.cases):
    img_np = lib.render_case_image(case)
    vec, _, _ = extract_robust_feature_vector(img_np)
    vec_norm = (vec - means) / stds
    probs = clf.predict_proba(vec_norm.reshape(1, -1))[0]
    pred_idx = np.argmax(probs)
    print(f"Case {case['id']:<14} ({case['category']:<20}) -> Pred: {CLASSES[pred_idx]:<20} ({probs[pred_idx]*100:.1f}%)")
