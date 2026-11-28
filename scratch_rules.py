import os, sys, numpy as np
from PIL import Image
sys.path.insert(0, 'backend')
from deep_backbone import DeepBackbone
from radiomics_engine import RadiomicsEngine
from hybrid_classifier import HybridClassifier
from preprocessing import letterbox_image

bb = DeepBackbone()
re = RadiomicsEngine()
hc = HybridClassifier()

print("Loading test samples from dataset...")
samples = {}
for cls in ['normal_bone', 'benign_bone_lesion', 'osteosarcoma']:
    folder = os.path.join('dataset', cls)
    if not os.path.exists(folder): continue
    files = [f for f in os.listdir(folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))][:30]
    samples[cls] = []
    for f in files:
        path = os.path.join(folder, f)
        with Image.open(path) as im:
            padded_np, _ = letterbox_image(im, target_size=224)
        fwd = bb.forward(padded_np)
        rad = re.extract_features(padded_np)
        vec = re.vector_from_features(rad)
        onc = vec[14:26] if len(vec) >= 26 else np.zeros(12, dtype=np.float32)
        d_probs = fwd['multi_probabilities']
        feat = np.concatenate([fwd['embedding'], d_probs * 2.0, onc])
        norm_feat = np.clip((feat - hc.fusion_means) / (hc.fusion_stds + 1e-6), -4.0, 4.0)
        l = np.dot(hc.classifier_weights, norm_feat) + hc.classifier_bias
        samples[cls].append((f, fwd, rad, l))

# Also add User Foot Image
user_img_path = r'C:\Users\motilal\.gemini\antigravity-ide\brain\5b570eda-bfd8-42ab-aaf8-5ad30c96438f\.user_uploaded\media_1786970372413.png'
im = Image.open(user_img_path).convert('L')
img_np = np.array(im, dtype=np.float32) / 255.0
fwd_u = bb.forward(img_np)
rad_u = re.extract_features(img_np)
vec_u = re.vector_from_features(rad_u)
onc_u = vec_u[14:26]
d_probs_u = fwd_u['multi_probabilities']
feat_u = np.concatenate([fwd_u['embedding'], d_probs_u * 2.0, onc_u])
norm_u = np.clip((feat_u - hc.fusion_means) / (hc.fusion_stds + 1e-6), -4.0, 4.0)
l_u = np.dot(hc.classifier_weights, norm_u) + hc.classifier_bias
samples['user_foot'] = [('user_foot.png', fwd_u, rad_u, l_u)]

print("\n--- EVALUATING DECISION RULES ---")

# Let's test calibrated decision functions
def evaluate_rule(rule_fn, name):
    print(f"\nTesting: {name}")
    for cat in ['normal_bone', 'benign_bone_lesion', 'osteosarcoma', 'user_foot']:
        correct = 0
        total = len(samples[cat])
        for f, fwd, rad, l in samples[cat]:
            pred_idx, conf, probs = rule_fn(fwd, rad, l)
            pred_class = hc.CLASSES[pred_idx]
            if cat == 'normal_bone' and pred_class == 'Normal Bone': correct += 1
            elif cat == 'benign_bone_lesion' and pred_class == 'Benign Bone Lesion': correct += 1
            elif cat == 'osteosarcoma' and pred_class == 'Osteosarcoma': correct += 1
            elif cat == 'user_foot' and pred_class == 'Benign Bone Lesion': correct += 1
        print(f"  • {cat:<20}: {correct}/{total} ({correct/total*100:.1f}%)")

# Rule 1: Logit balancing + Deep Multi Prior
def rule_1(fwd, rad, l):
    # Adjust normal logit based on deep normal probability vs deep benign probability
    p_norm_deep = float(fwd['multi_probabilities'][4])
    p_ben_deep = float(fwd['multi_probabilities'][3])
    
    # Combined score
    l_adj = l.copy()
    # Normalize logits
    l_adj[4] += (p_norm_deep - 0.30) * 4.0
    l_adj[3] += (p_ben_deep - 0.30) * 4.0
    
    exp_l = np.exp(l_adj - np.max(l_adj))
    probs = exp_l / np.sum(exp_l)
    pred_idx = int(np.argmax(probs))
    return pred_idx, float(probs[pred_idx]), probs

evaluate_rule(rule_1, "Deep Prior Logit Tuning")

# Rule 2: Multi-Modal Gated Evidence
def rule_2(fwd, rad, l):
    d_multi = fwd['multi_probabilities']
    d_norm = float(d_multi[4])
    d_ben = float(d_multi[3])
    d_bin_norm = float(fwd['binary_probabilities'][0])
    
    # If the CNN has high confidence in normal bone (> 60%) AND normal probability is strictly higher than benign, bias toward normal
    l_adj = l.copy()
    if d_norm > d_ben and d_bin_norm > 0.55:
        l_adj[4] += 3.0
    elif d_ben > d_norm:
        l_adj[3] += 2.0
        
    exp_l = np.exp(l_adj - np.max(l_adj))
    probs = exp_l / np.sum(exp_l)
    pred_idx = int(np.argmax(probs))
    return pred_idx, float(probs[pred_idx]), probs

evaluate_rule(rule_2, "Multi-Modal Gated Evidence")

# Rule 3: Proportional Probability Fusion (Bayesian Product of CNN and Radiomics)
def rule_3(fwd, rad, l):
    exp_l = np.exp(l - np.max(l))
    p_fusion = exp_l / np.sum(exp_l)
    p_deep = fwd['multi_probabilities']
    
    # Weighted fusion: 60% deep CNN + 40% multi-modal radiomics
    combined_p = 0.55 * p_deep + 0.45 * p_fusion
    combined_p = combined_p / np.sum(combined_p)
    pred_idx = int(np.argmax(combined_p))
    return pred_idx, float(combined_p[pred_idx]), combined_p

evaluate_rule(rule_3, "Weighted Fusion (55% Deep CNN + 45% Multi-Modal Radiomics)")

# Rule 4: Softmax Product (Ensemble Log-Linear Pooling)
def rule_4(fwd, rad, l):
    exp_l = np.exp(l - np.max(l))
    p_fusion = exp_l / np.sum(exp_l)
    p_deep = fwd['multi_probabilities']
    
    log_p = 0.6 * np.log(p_deep + 1e-6) + 0.4 * np.log(p_fusion + 1e-6)
    exp_log = np.exp(log_p - np.max(log_p))
    p_final = exp_log / np.sum(exp_log)
    pred_idx = int(np.argmax(p_final))
    return pred_idx, float(p_final[pred_idx]), p_final

evaluate_rule(rule_4, "Log-Linear Geometric Ensemble")
