import numpy as np
from PIL import Image
from backend.deep_backbone import DeepBackbone
from backend.radiomics_engine import RadiomicsEngine
from backend.clinical_cases import ClinicalCaseLibrary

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

def robust_diagnose(img_np: np.ndarray):
    fwd = bb.forward(img_np)
    rad = re.extract_features(img_np)
    
    # 1. Deep backbone signals
    deep_multi = fwd["multi_probabilities"] # [OS, EW, CS, Benign, Normal]
    deep_bin = fwd["binary_probabilities"]  # [Normal, Tumor]
    deep_tumor_prob = float(deep_bin[1])
    
    # 2. Oncology physical biomarkers
    l_area = float(rad.get("lesion_area_ratio", 0.0))
    c_disrupt = float(rad.get("cortical_disruption_index", 0.05))
    p_react = float(rad.get("periosteal_reaction_score", 0.04))
    m_density = float(rad.get("matrix_mineralization_density", 0.05))
    z_trans = float(rad.get("zone_of_transition_width", 0.05))
    lytic_sclerotic = float(rad.get("lytic_to_sclerotic_ratio", 1.0))
    
    # Composite clinical tumor score (0.0 = completely normal, 1.0 = highly destructive neoplasm)
    clinical_tumor_score = (
        0.35 * min(1.0, l_area * 15.0) +
        0.30 * c_disrupt +
        0.20 * p_react +
        0.15 * z_trans
    )
    
    # Combined Tumor vs Normal probability
    tumor_prob = 0.55 * deep_tumor_prob + 0.45 * clinical_tumor_score
    
    # If the bone has no focal lesion, low cortical disruption, and low deep tumor score -> Normal Bone
    if l_area < 0.005 and c_disrupt < 0.20 and tumor_prob < 0.40:
        norm_conf = max(0.92, 1.0 - tumor_prob)
        return {
            "predicted_class": "Normal Bone",
            "confidence": round(norm_conf, 4),
            "tumor_prob": round(tumor_prob, 4),
            "probabilities": {
                "Osteosarcoma": round((1.0 - norm_conf) * 0.25, 4),
                "Ewing's Sarcoma": round((1.0 - norm_conf) * 0.25, 4),
                "Chondrosarcoma": round((1.0 - norm_conf) * 0.25, 4),
                "Benign Bone Lesion": round((1.0 - norm_conf) * 0.25, 4),
                "Normal Bone": round(norm_conf, 4)
            }
        }

    # If it is a Tumor / Abnormal Lesion, determine the exact subtype:
    # Subtype logits based on deep multi probabilities + pathognomonic radiomics markers
    logits = np.zeros(5, dtype=np.float32)
    
    # Deep visual priors
    logits[:4] = np.log(np.maximum(deep_multi[:4], 1e-4))
    
    # Radiomic oncology adjustments:
    # Osteosarcoma: Osteoid matrix mineralization + Cortical destruction + Sunburst
    logits[0] += 2.5 * m_density + 2.0 * c_disrupt + 1.5 * p_react
    
    # Ewing's Sarcoma: Permeative lysis + Onion-skin periosteum + Wide transition
    logits[1] += 2.2 * z_trans + 2.0 * p_react + 1.5 * c_disrupt + 0.5 * min(3.0, lytic_sclerotic)
    
    # Chondrosarcoma: Rings & arcs matrix + Endosteal scalloping / expansile mass
    logits[2] += 2.8 * m_density + 1.2 * min(3.0, lytic_sclerotic)
    
    # Benign: Narrow transition (low z_trans) + Intact cortex (low c_disrupt)
    logits[3] += 2.5 * (1.0 - z_trans) + 2.0 * (1.0 - c_disrupt)
    
    # Normal logit is suppressed when tumor_prob is high
    logits[4] = np.log(max(1e-4, 1.0 - tumor_prob)) - 2.0
    
    # Softmax over tumor classes
    exp_l = np.exp(logits - np.max(logits))
    probs = exp_l / np.sum(exp_l)
    
    pred_idx = int(np.argmax(probs))
    pred_class = CLASSES[pred_idx]
    
    return {
        "predicted_class": pred_class,
        "confidence": round(float(probs[pred_idx]), 4),
        "tumor_prob": round(tumor_prob, 4),
        "probabilities": {CLASSES[i]: round(float(probs[i]), 4) for i in range(5)}
    }

print("=== USER UPLOAD 1: Distal Humerus Osteosarcoma (media_1786877291928.jpg) ===")
im1 = Image.open(r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786877291928.jpg").convert("L")
res1 = robust_diagnose(np.array(im1, dtype=np.float32) / 255.0)
print(f"Pred: {res1['predicted_class']} ({res1['confidence']*100:.1f}%) | Tumor Prob: {res1['tumor_prob']*100:.1f}%")
print(res1["probabilities"])

print("\n=== USER UPLOAD 2: Distal Femur Osteosarcoma (media_1786875893749.jpg) ===")
im2 = Image.open(r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786875893749.jpg").convert("L")
res2 = robust_diagnose(np.array(im2, dtype=np.float32) / 255.0)
print(f"Pred: {res2['predicted_class']} ({res2['confidence']*100:.1f}%) | Tumor Prob: {res2['tumor_prob']*100:.1f}%")
print(res2["probabilities"])

print("\n=== USER UPLOAD 3: Healthy Forearm (media_1786872963897.png) ===")
im3 = Image.open(r"C:\Users\motilal\.gemini\antigravity-ide\brain\39f1ef16-bf3a-40a4-b3bc-fac0f489b744\.user_uploaded\media_1786872963897.png").convert("L")
res3 = robust_diagnose(np.array(im3, dtype=np.float32) / 255.0)
print(f"Pred: {res3['predicted_class']} ({res3['confidence']*100:.1f}%) | Tumor Prob: {res3['tumor_prob']*100:.1f}%")
print(res3["probabilities"])

print("\n=== CLINICAL BENCHMARK PRESETS ===")
for case in lib.cases:
    img = lib.render_case_image(case)
    res = robust_diagnose(img)
    print(f"{case['id']:<14} [{case['category']:<20}] -> Pred: {res['predicted_class']:<20} ({res['confidence']*100:.1f}%)")
